from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Body, Query
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from database import get_db
from typing import Optional
from users.users_crud import get_current_user
from models import Users, Books, GroupBooks, BookCircleBooks
from typing import Literal
from .books_crud import fetch_book_info_from_aladin, create_book_record, serialize_book
from .books_schema import EndReadPayload, EndRecordPayload
from sqlalchemy.orm import Session
from sqlalchemy import desc
import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote

router = APIRouter(
    prefix="/books"
)

ALADIN_TTB_KEY = "ttb0725rlxo1937001"

security = HTTPBearer()

@router.get("/search/{keyword}")
def search_books(keyword: str):
    encoded_keyword = quote(keyword)
    url = "https://www.aladin.co.kr/ttb/api/ItemSearch.aspx"
    params = {
        "ttbkey": ALADIN_TTB_KEY,
        "Query": keyword,
        "QueryType": "Keyword",
        "MaxResults": 10,
        "start": 1,
        "SearchTarget": "Book",
        "output": "xml",
        "Version": "20131101"
    }

    response = requests.get(url, params=params)
    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="알라딘 API 호출 실패")

    root = ET.fromstring(response.content)
    ns = {"ns": "http://www.aladin.co.kr/ttb/apiguide.aspx"}

    books = []
    for item in root.findall("ns:item", ns):
        isbn13 = item.findtext("ns:isbn13", default="", namespaces=ns)
        title  = item.findtext("ns:title",  default="", namespaces=ns)

        # ISBN이 없거나, 제목에 '세트'가 들어가 있으면 건너뛰기
        if not isbn13 or "세트" in title:
            continue
        
        # 책 정보 추가
        book_data = {
            "isbn13":      isbn13,
            "title":       title,
            "author":      item.findtext("ns:author",      default="", namespaces=ns),
            "description": item.findtext("ns:description", default="", namespaces=ns),
            "cover":       item.findtext("ns:cover",       default="", namespaces=ns)
                                   .replace("/coversum/", "/cover500/"),
        }

        # Aladin에서 페이지 정보도 가져오기
        book_info = fetch_book_info_from_aladin(isbn13)
        if book_info:
            book_data["page"] = book_info["page"]  # 페이지 정보 추가

        if book_data["page"] == 0:
            continue

        books.append(book_data)

    if not books:
        raise HTTPException(
            status_code=404,
            detail=f"'{keyword}'에 대한 검색 결과가 없습니다."
        )

    return JSONResponse(content={"results": books})


@router.post("/add/{isbn13}")
def add_book(
    isbn13: str,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    # 이미 추가된 책인지 확인
    existing = db.query(Books).filter(
        Books.userName == current_user.userName,
        Books.isbn     == isbn13
    ).first()
    if existing:
        # 이미 읽고 있는 책 예외 처리
        raise HTTPException(status_code=400, detail="이미 읽고 있는 책입니다.")

    # 알라딘 API에서 책 정보 가져오기
    book_data = fetch_book_info_from_aladin(isbn13)
    if not book_data:
        raise HTTPException(status_code=404, detail="책 정보를 찾을 수 없습니다.")

    try:
        book = create_book_record(db, current_user.userName, book_data)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="책 추가 중 오류가 발생했습니다.")

    return {
        "message": "책이 성공적으로 추가되었습니다.",
        "bookId": book.id,
        "page": book.page
    }

@router.delete("/delete/{isbn13}")
def delete_book(
    isbn13: str,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    # 1) 해당 사용자가 이 ISBN으로 책바퀴에 가입 중인지 확인
    circle_entry = (
        db.query(BookCircleBooks)
          .filter(
              BookCircleBooks.userName == current_user.userName,
              BookCircleBooks.bookIsbn == isbn13
          )
          .first()
    )
    if circle_entry:
        raise HTTPException(
            status_code=400,
            detail="책바퀴에 참여 중인 도서는 삭제할 수 없습니다."
        )

    # 2) Books 테이블에서 조회
    book = (
        db.query(Books)
          .filter(
              Books.userName == current_user.userName,
              Books.isbn     == isbn13
          )
          .first()
    )
    if not book:
        raise HTTPException(
            status_code=404,
            detail="삭제할 책을 찾을 수 없습니다."
        )

    try:
        # 3) Books 레코드 삭제
        db.delete(book)

        # 4) GroupBooks 테이블에서도 연관 레코드 삭제
        group_links = (
            db.query(GroupBooks)
              .filter(
                  GroupBooks.userName == current_user.userName,
                  GroupBooks.bookIsbn == isbn13
              )
              .all()
        )
        for link in group_links:
            db.delete(link)

        # 5) 커밋
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="책 삭제 중 오류가 발생했습니다."
        )

    return {"message": "책이 성공적으로 삭제되었습니다."}

@router.get("/bookInfo/{isbn}")
async def get_book_info(isbn: str, db: Session = Depends(get_db)):
    # ISBN으로 책 정보를 찾기
    book = db.query(Books).filter(Books.isbn == isbn).first()

    if not book:
        raise HTTPException(status_code=404, detail="책을 찾을 수 없습니다.")

    return {
        "title": book.bookName,  # 책 제목
        "image": book.bookImage,
        "author": book.bookAuthor,  # 저자
        "pages": book.page,  # 페이지 수
    }

@router.get("/info/{isbn13}")
def get_book_info(
    isbn13: str,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    # 현재 사용자 + ISBN 조합으로 책 한 건 조회
    book = (
        db.query(Books)
          .filter(
              Books.userName == current_user.userName,
              Books.isbn     == isbn13
          )
          .first()
    )
    if not book:
        raise HTTPException(status_code=404, detail="해당 책을 찾을 수 없습니다.")

    # 모든 필드 반환
    return {
        "id":           book.id,
        "userName":     book.userName,
        "bookName":     book.bookName,
        "bookImage":    book.bookImage,
        "bookAuthor":   book.bookAuthor,
        "endFlag":      book.endFlag,
        "progress":     book.progress,
        "oneLine":      book.oneLine,
        "stars":        book.stars,
        "readingTime":  book.readingTime,
        "page":         book.page,
        "isbn":         book.isbn
    }

@router.get("/infolist/{option}")
def get_books_list(
    option:      int,
    userName:    Optional[str] = Query(
        None, description="조회할 사용자의 userName (없으면 본인)"
    ),
    db:           Session       = Depends(get_db),
    current_user: Users         = Depends(get_current_user)
):
    """
    option:
      0 → 읽는 중인 책만 (endFlag=0)
      1 → 완독한 책만   (endFlag=1)
      2 → 전체 책       (no endFlag filter)

    userName 쿼리 파라미터로 다른 사용자의 리스트를 볼 수 있습니다.
    없으면 current_user.userName 으로 조회합니다.
    """
    target_user = userName or current_user.userName

    q = db.query(Books).filter(Books.userName == target_user)
    if option in (0, 1):
        q = q.filter(Books.endFlag == option)
    # option == 2 → no additional filter

    books = q.order_by(desc(Books.accessDate)).all()
    if not books:
        raise HTTPException(status_code=404, detail="조회할 책이 없습니다.")

    return {"books": [serialize_book(b) for b in books]}

@router.patch("/startrecord/{isbn13}")
def endrecord(
    isbn13: str,
    db:      Session          = Depends(get_db),
    current_user: Users       = Depends(get_current_user)
):
    # 1) 사용자+ISBN 조합으로 책 레코드 조회
    book = (
        db.query(Books)
          .filter(
              Books.userName == current_user.userName,
              Books.isbn     == isbn13
          )
          .first()
    )
    if not book:
        raise HTTPException(status_code=404, detail="해당 사용자에 대한 책을 찾을 수 없습니다.")
    
    book.accessDate = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(book)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="읽기 기록 업데이트 중 오류가 발생했습니다.")
    
    return {
        "message": "독서 기록을 시작했습니다",
        "book": {
            "userName": current_user.userName,
            "isbn":        book.isbn,
            "accessDate":  book.accessDate.isoformat()
        }
    }

@router.patch("/endrecord")
def endrecord(
    payload: EndRecordPayload = Body(...),
    db:      Session          = Depends(get_db),
    current_user: Users       = Depends(get_current_user)
):
    # 1) 사용자+ISBN 조합으로 책 레코드 조회
    book = (
        db.query(Books)
          .filter(
              Books.userName == current_user.userName,
              Books.isbn     == payload.isbn13
          )
          .first()
    )
    if not book:
        raise HTTPException(status_code=404, detail="해당 사용자에 대한 책을 찾을 수 없습니다.")

    # 2) progress가 총 페이지 수(page)보다 크면 예외 처리
    if payload.progress > book.page:
        raise HTTPException(
            status_code=400,
            detail="진행(progress)이 총 페이지 수(page)를 초과할 수 없습니다."
        )

    # 3) progress, readingTime 업데이트 및 타임스탬프 갱신
    book.progress    = payload.progress
    book.readingTime = payload.readingTime
    book.accessDate  = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(book)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="읽기 기록 업데이트 중 오류가 발생했습니다.")

    return {
        "message": "읽기 기록이 성공적으로 업데이트되었습니다.",
        "book": {
            "isbn":        book.isbn,
            "progress":    book.progress,
            "readingTime": book.readingTime,
            "accessDate":  book.accessDate.isoformat()
        }
    }

@router.patch("/endread")
def endread(
    payload:       EndReadPayload = Body(...),
    db:            Session         = Depends(get_db),
    current_user:  Users           = Depends(get_current_user)
):
    # 1) 사용자+ISBN 조합으로 책 레코드 조회
    book = (
        db.query(Books)
          .filter(
              Books.userName == current_user.userName,
              Books.isbn     == payload.isbn13
          )
          .first()
    )
    if not book:
        raise HTTPException(status_code=404, detail="해당 사용자에 대한 책을 찾을 수 없습니다.")

    # 2) 완료 처리: 별점·한줄평·플래그·진행률·접근시간 업데이트
    book.stars      = payload.stars
    book.oneLine    = payload.oneLine
    book.endFlag    = 1
    book.progress   = book.page
    book.accessDate = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(book)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="완독 기록 업데이트 중 오류가 발생했습니다.")

    return {
        "message": "완독 기록이 성공적으로 업데이트되었습니다.",
        "book": {
            "isbn":       book.isbn,
            "stars":      book.stars,
            "oneLine":    book.oneLine,
            "endFlag":    book.endFlag,
            "progress":   book.progress,
            "accessDate": book.accessDate.isoformat()
        }
    }