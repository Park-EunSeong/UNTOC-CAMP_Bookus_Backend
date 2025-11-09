from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from users.users_crud import get_current_user
from models import Users, GroupBooks, GroupMembers, Books
from .groupbooks_schema import GroupBookCreate, GroupBookDelete
from sqlalchemy import desc

router = APIRouter(
    prefix="/groupbooks"
)

@router.post("/post")
def add_group_book(
    payload:       GroupBookCreate,
    db:            Session = Depends(get_db),
    current_user:  Users   = Depends(get_current_user)
):
    # 이미 같은 그룹에 같은 ISBN이 등록되어 있는지 확인
    exists = (
        db.query(GroupBooks)
          .filter(
              GroupBooks.userName  == current_user.userName,
              GroupBooks.groupId  == payload.groupId,
              GroupBooks.bookIsbn == payload.bookIsbn
          )
          .first()
    )
    if exists:
        raise HTTPException(
            status_code=400,
            detail="해당 책은 이미 그룹에 연동되어 있습니다."
        )

    # 새 레코드 생성
    gb = GroupBooks(
        userName = current_user.userName,
        groupId  = payload.groupId,
        bookIsbn = payload.bookIsbn
    )
    try:
        db.add(gb)
        db.commit()
        db.refresh(gb)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="그룹 도서 연결 중 오류가 발생했습니다."
        )

    return {
        "message": "그룹에 책을 성공적으로 연결했습니다.",
        "groupBookId": gb.id
    }


@router.delete("/delete")
def delete_group_book(
    payload:       GroupBookDelete,
    db:            Session = Depends(get_db),
    current_user:  Users   = Depends(get_current_user)
):
    # 1) 현재 사용자 소유 + groupId, ISBN 일치 레코드 조회
    gb = (
        db.query(GroupBooks)
          .filter(
              GroupBooks.userName == current_user.userName,
              GroupBooks.groupId  == payload.groupId,
              GroupBooks.bookIsbn == payload.bookIsbn
          )
          .first()
    )
    if not gb:
        raise HTTPException(
            status_code=404,
            detail="해당 책은 그룹에 연동되어 있지 않습니다."
        )

    # 2) 삭제
    try:
        db.delete(gb)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="그룹 연동 삭제 중 오류가 발생했습니다."
        )

    return {"message": "그룹 연동이 성공적으로 삭제되었습니다."}

@router.get("/list/{groupId}")
def get_group_books_list(
    groupId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    # 1) 그룹ID에 해당하는 모든 연동 레코드를 id 내림차순으로 조회
    records = (
        db.query(GroupBooks)
          .filter(GroupBooks.groupId == groupId)
          .order_by(desc(GroupBooks.id))   # ← 내림차순
          .all()
    )

    if not records:
        raise HTTPException(status_code=404, detail="해당 그룹에 연결된 도서가 없습니다.")

    seen_isbns = set()
    books_info = []

    for record in records:
        # 중복된 ISBN이면 건너뛰기
        if record.bookIsbn in seen_isbns:
            continue
        seen_isbns.add(record.bookIsbn)

        # 실제 도서 정보 조회
        book = db.query(Books).filter(Books.isbn == record.bookIsbn).first()
        if not book:
            continue

        books_info.append({
            "id": record.id,          # 최신 등록 레코드의 ID
            "bookIsbn": record.bookIsbn,
            "addedBy": record.userName,
            "title": book.bookName,
            "author": book.bookAuthor,
            "image": book.bookImage
        })

    return {
        "groupId": groupId,
        "books": books_info
    }



@router.get("/readers")
def get_book_readers(
    groupId: int    = Query(..., description="그룹 ID"),
    isbn:    str    = Query(..., description="조회할 책의 ISBN"),
    db:      Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    """
    groupId 그룹에 속한 멤버 중에서
    GroupBooks 테이블에 isbn으로 등록된(읽고 있거나 다 읽은) 사용자 정보를 반환합니다.
    """
    # 1) 그룹 멤버이면서 해당 책을 읽고(Books.endFlag in (0,1)) 있는 레코드 조회
    users = (
        db.query(Users)
          .join(GroupMembers, GroupMembers.userName == Users.userName)
          .join(GroupBooks,        GroupBooks.userName       == Users.userName)
          .filter(
              GroupMembers.groupId == groupId,
              GroupBooks.groupId   == groupId,
              GroupBooks.bookIsbn  == isbn
          )
          .all()
    )

    if not users:
        raise HTTPException(
            status_code=404,
            detail="해당 그룹에서 이 책을 읽고 있는 멤버가 없습니다."
        )

    # 2) Users 객체 전체 컬럼을 dict로 직렬화
    member_list = [
        { col.name: getattr(u, col.name) for col in Users.__table__.columns }
        for u in users
    ]

    return {
        "groupId": groupId,
        "isbn":     isbn,
        "members":  member_list
    }