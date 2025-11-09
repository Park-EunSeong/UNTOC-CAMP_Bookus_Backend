from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from users.users_crud import get_current_user
from models import BookMemo, Users, Books, FavoriteGroups
from .bookmemo_schema import BookMemoCreate, BookMemoUpdate, BookMemoMark
from sqlalchemy import desc, asc

router = APIRouter(
    prefix="/bookmemo"
)

@router.post("/post")
def post_book_memo(
    payload: BookMemoCreate,
    db:      Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    # 0) 책 레코드 가져와서 page 검사
    book = (
        db.query(Books)
          .filter(
              Books.userName == current_user.userName,
              Books.isbn     == payload.bookIsbn
          )
          .first()
    )
    if not book:
        raise HTTPException(status_code=404, detail="해당 책을 찾을 수 없습니다.")
    if payload.contentPage > book.page:
        raise HTTPException(
            status_code=400,
            detail=f"{book.bookName}의 페이지를 넘어섰습니다."
        )

    # 1) DB에 새 BookMemo 생성
    memo = BookMemo(
        userName    = current_user.userName,
        bookIsbn    = payload.bookIsbn,
        textType    = payload.textType,
        content     = payload.content,
        openRange   = payload.openRange,
        favorites   = 0,
        contentPage = payload.contentPage
    )
    try:
        db.add(memo)
        db.commit()
        db.refresh(memo)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="메모 저장 중 오류가 발생했습니다.")

    return {
        "message": "책 메모가 성공적으로 등록되었습니다.",
        "memo": {
            "id":          memo.id,
            "bookIsbn":    memo.bookIsbn,
            "textType":    memo.textType,
            "content":     memo.content,
            "openRange":   memo.openRange,
            "favorites":   memo.favorites,
            "contentPage": memo.contentPage
        }
    }


@router.delete("/delete/{memo_id}")
def delete_book_memo(
    memo_id: int,
    db: Session      = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    # 1) ID로 메모 조회
    memo = db.query(BookMemo).filter(BookMemo.id == memo_id).first()
    if not memo:
        raise HTTPException(status_code=404, detail="삭제할 메모를 찾을 수 없습니다.")

    # 2) 소유자 확인
    if memo.userName != current_user.userName:
        kind = "메모가" if memo.textType == 0 else "인상깊은 구절이"
        raise HTTPException(
            status_code=403,
            detail=f"{current_user.name}님이 작성하신 {kind} 아닙니다."
        )


    # 3) 삭제
    try:
        db.delete(memo)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="메모 삭제 중 오류가 발생했습니다.")

    return {"message": "메모가 성공적으로 삭제되었습니다."}


@router.patch("/modify")
def modify_book_memo(
    payload: BookMemoUpdate,
    db:      Session      = Depends(get_db),
    current_user: Users   = Depends(get_current_user)
):
    # 1) ID로 메모 조회
    memo = db.query(BookMemo).filter(BookMemo.id == payload.memoid).first()
    if not memo:
        raise HTTPException(status_code=404, detail="수정할 메모를 찾을 수 없습니다.")

    # 2) 소유자 확인
    if memo.userName != current_user.userName:
        kind = "메모가" if memo.textType == 0 else "인상깊은 구절이"
        raise HTTPException(
            status_code=403,
            detail=f"{current_user.name}님이 작성하신 {kind} 아닙니다."
        )

    # 3) 책 레코드 가져와서 page 검사
    book = (
        db.query(Books)
          .filter(
              Books.userName == current_user.userName,
              Books.isbn     == memo.bookIsbn
          )
          .first()
    )
    if not book:
        raise HTTPException(status_code=404, detail="해당 책을 찾을 수 없습니다.")
    if payload.contentPage > book.page:
        raise HTTPException(
            status_code=400,
            detail=f"{book.bookName}의 페이지를 넘어섰습니다."
        )

    # 4) 전달된 필드만 업데이트
    data = payload.dict(exclude_unset=True)
    for field, value in data.items():
        if field == "memoid":
            continue
        setattr(memo, field, value)

    # 5) DB 저장
    try:
        db.commit()
        db.refresh(memo)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="메모 수정 중 오류가 발생했습니다.")

    return {
        "message": "메모가 성공적으로 수정되었습니다.",
        "memo": {
            "id":          memo.id,
            "bookIsbn":    memo.bookIsbn,
            "textType":    memo.textType,
            "content":     memo.content,
            "openRange":   memo.openRange,
            "favorites":   memo.favorites,
            "contentPage": memo.contentPage
        }
    }


@router.patch("/marking")
def marking(
    payload: BookMemoMark,
    db:      Session      = Depends(get_db),
    current_user: Users   = Depends(get_current_user)
):
    # 1) 메모 조회
    memo = db.query(BookMemo).filter(BookMemo.id == payload.memoid).first()
    if not memo:
        raise HTTPException(status_code=404, detail="수정할 메모를 찾을 수 없습니다.")

    # 2) 소유권 확인
    if memo.userName != current_user.userName:
        kind = "메모가" if memo.textType == 0 else "인상깊은 구절이"
        raise HTTPException(
            status_code=403,
            detail=f"{current_user.name}님이 작성하신 {kind} 아닙니다."
        )

    # 3) bookIsbn 불일치 체크 (선택)
    if payload.bookIsbn != memo.bookIsbn:
        raise HTTPException(status_code=400, detail="잘못된 책 ISBN입니다.")

    # 4) favorite 값 검증
    if payload.favorite not in (0, 1):
        raise HTTPException(status_code=400, detail="favorite 값은 0 또는 1이어야 합니다.")

    # 5) 즐겨찾기 설정 제한 (1로 설정할 때만)
    if payload.favorite == 1:
        cnt = (
            db.query(BookMemo)
              .filter(
                  BookMemo.userName  == current_user.userName,
                  BookMemo.bookIsbn  == memo.bookIsbn,
                  BookMemo.textType  == memo.textType,
                  BookMemo.favorites == 1
              )
              .count()
        )
        if cnt >= 3:
            kind = "메모를" if memo.textType == 0 else "인상깊은 구절을"
            raise HTTPException(
                status_code=400,
                detail=f"이미 3개의 {kind} 즐겨찾기했습니다."
            )

    # 6) favorite 업데이트 및 커밋
    memo.favorites = payload.favorite
    try:
        db.commit()
        db.refresh(memo)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="즐겨찾기 설정 중 오류가 발생했습니다.")

    return {
        "message": "즐겨찾기 설정이 성공적으로 업데이트되었습니다.",
        "memo": {
            "id":        memo.id,
            "favorites": memo.favorites
        }
    }

@router.get("/infolist/{textType}")
def list_book_memos(
    textType: int,
    db:       Session   = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    """
    - textType:
      0 → 일반 메모만
      1 → 인상깊은 구절만
    - favorites=1인 항목을 먼저, favorites=0인 항목은 뒤에
    - 같은 favorites 그룹 내에서 contentPage 오름차순 정렬
    """

    # 1) 로그인한 사용자 + textType 에 해당하는 메모만 필터
    q = (
        db.query(BookMemo)
          .filter(
              BookMemo.userName == current_user.userName,
              BookMemo.textType == textType
          )
    )

    # 2) favorites 내림차순 → contentPage 오름차순
    memos = (
        q.order_by(
            desc(BookMemo.favorites),
            asc(BookMemo.contentPage)
        )
        .all()
    )

    if not memos:
        kind = "메모" if textType == 0 else "인상깊은 구절"
        raise HTTPException(
            status_code=404,
            detail=f"등록된 '{kind}'이(가) 없습니다."
        )

    # 3) 직렬화 후 반환
    return {
        "memos": [
            {
                "id":          m.id,
                "bookIsbn":    m.bookIsbn,
                "content":     m.content,
                "openRange":   m.openRange,
                "favorites":   m.favorites,
                "contentPage": m.contentPage
            }
            for m in memos
        ]
    }


@router.get("/member/infolist")
def member_infolist(
    groupId:    int     = Query(..., description="그룹 ID"),
    bookIsbn:   str     = Query(..., description="조회할 책의 ISBN"),
    memberName: str     = Query(..., description="조회 대상 멤버 사용자이름"),
    textType:   int     = Query(..., ge=0, le=1, description="0: 메모, 1: 인상깊은 구절"),
    db:         Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    """
    • 내 요청   → openRange ≥ 0  
    • 타인 & 친한그룹 등록된 멤버 → openRange ≥ 1  
    • 그 외 → openRange ≥ 2  
    정렬: favorites DESC, contentPage ASC
    """
    # 1) 최소 openRange 계산
    if memberName == current_user.userName:
        min_open = 0
    else:
        fav = (
            db.query(FavoriteGroups)
              .filter(
                  FavoriteGroups.userName == memberName,
                  FavoriteGroups.groupId  == groupId
              )
              .first()
        )
        min_open = 1 if fav else 2

    # 2) 메모 조회
    memos = (
        db.query(BookMemo)
          .filter(
              BookMemo.userName  == memberName,
              BookMemo.bookIsbn  == bookIsbn,
              BookMemo.textType  == textType,
              BookMemo.openRange >= min_open
          )
          .order_by(desc(BookMemo.favorites), asc(BookMemo.contentPage))
          .all()
    )
    if not memos:
        raise HTTPException(status_code=404, detail="조회 가능한 메모가 없습니다.")

    # 3) 응답
    return {
        "member":      memberName,
        "groupId":     groupId,
        "bookIsbn":    bookIsbn,
        "textType":    textType,
        "openRangeMin": min_open,
        "memos": [
            {
                "id":          m.id,
                "content":     m.content,
                "openRange":   m.openRange,
                "favorites":   m.favorites,
                "contentPage": m.contentPage
            }
            for m in memos
        ]
    }