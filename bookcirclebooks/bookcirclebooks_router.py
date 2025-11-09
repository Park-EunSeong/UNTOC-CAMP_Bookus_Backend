from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from users.users_crud import get_current_user
from models import BookCircleBooks, Users, Books, GroupBooks
from .bookcirclebooks_schema import BookCircleBooksCreate

router = APIRouter(prefix="/bookcirclebooks")

@router.post("/post")
def post_bookcircle_book(
    payload:       BookCircleBooksCreate,
    db:            Session = Depends(get_db),
    current_user:  Users   = Depends(get_current_user)
):

    # 2) 그룹-책(GroupBooks) 존재 여부 확인 → 없으면 추가
    exist_group = (
        db.query(GroupBooks)
          .filter(
              GroupBooks.userName == current_user.userName,
              GroupBooks.groupId  == payload.groupId,
              GroupBooks.bookIsbn == payload.bookIsbn
          )
          .first()
    )
    if not exist_group:
        gb = GroupBooks(
            userName = current_user.userName,
            groupId  = payload.groupId,
            bookIsbn = payload.bookIsbn
        )
        db.add(gb)

    # 3) 북서클-책(BookCircleBooks) 추가
    bc = BookCircleBooks(
        userName     = current_user.userName,
        bookCircleId = payload.bookCircleId,
        bookIsbn     = payload.bookIsbn
    )
    db.add(bc)

    # 4) 커밋
    try:
        db.commit()
        db.refresh(bc)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="북서클 책 등록 중 오류가 발생했습니다.")

    return {
        "message": "북서클에 책이 성공적으로 등록되었습니다.",
        "bookCircleBookId": bc.id
    }

@router.get("/list")
def get_bookcircle_books(
    bookCircleId: int,
    db:           Session = Depends(get_db),
    current_user: Users   = Depends(get_current_user)
):
    # 1) 북서클에 등록된 ISBN 리스트 조회
    circle_books = (
        db.query(BookCircleBooks)
        .filter(BookCircleBooks.bookCircleId == bookCircleId)
        .all()
    )

    if not circle_books:
        raise HTTPException(status_code=404, detail="해당 북서클에 등록된 책이 없습니다.")

    # 2) 각 ISBN에 대해 책 정보 조회
    books_info = []
    for cb in circle_books:
        book = db.query(Books).filter(Books.isbn == cb.bookIsbn).first()
        if book:
            books_info.append({
                "isbn": book.isbn,
                "userName": cb.userName,
                "title": book.bookName,
                "author": book.bookAuthor,
                "pages": book.page,
                "image": book.bookImage
            })

    return {
        "bookCircleId": bookCircleId,
        "books": books_info
    }