from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Users, BookCircle
from users.users_crud import get_current_user
from .bookcirclelogs_schema import StartBookCircleRequest, BookCircleLogOut, LeaderCheckResponse, ExchangeResponse
from .bookcirclelogs_crud import start_book_circle, exchange_books, check_is_leader, get_all_logs_by_circle
from typing import List

router = APIRouter(prefix="/bookcircle")

@router.post("/start")
def start_circle(data: StartBookCircleRequest, db: Session = Depends(get_db)):
    start_book_circle(db, data.bookCircleId, data.participants, data.groupId)
    return {"message": "책바퀴가 시작되었습니다."}

@router.post("/exchange", response_model=ExchangeResponse)
def exchange_circle(bookCircleId: int, db: Session = Depends(get_db)):
    logs = exchange_books(db, bookCircleId)
    return logs

@router.get("/is-leader", response_model=LeaderCheckResponse)
def is_circle_leader(
    bookCircleId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    result = check_is_leader(db, bookCircleId, current_user.userName)
    return {"isLeader": result}

# 책바퀴 종료
@router.post("/end/{circle_id}")
def end_book_circle(circle_id: int, db: Session = Depends(get_db)):
    circle = db.query(BookCircle).filter_by(id=circle_id).first()
    if not circle:
        raise HTTPException(status_code=404, detail="Book circle not found")

    # 상태를 2로 설정
    circle.starting = 2
    db.commit()

    return {"message": "책바퀴가 종료되었습니다.", "starting": circle.starting}

# 로그 불러오기
@router.get("/logs/{circle_id}", response_model=List[BookCircleLogOut])
def fetch_logs(circle_id: int, db: Session = Depends(get_db)):
    logs = get_all_logs_by_circle(db, circle_id)
    if not logs:
        raise HTTPException(status_code=404, detail="로그가 없습니다.")
    return logs