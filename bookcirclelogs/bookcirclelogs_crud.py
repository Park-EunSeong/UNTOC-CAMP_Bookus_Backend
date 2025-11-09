from sqlalchemy.orm import Session
from sqlalchemy import func
from models import BookCircleLogs, BookCircleMember, BookCircleBooks, BookCircle
from datetime import datetime
from zoneinfo import ZoneInfo
import random

# 책바퀴 시작 (참여자 순서 랜덤)
def start_book_circle(db: Session, circle_id: int, participants: list[str], group_id: int):
    # 참여자 순서 랜덤
    random.shuffle(participants)
    db.query(BookCircleMember).filter_by(bookCircleId=circle_id).delete()

    for idx, user in enumerate(participants):
        db.add(BookCircleMember(bookCircleId=circle_id, userName=user, orderIndex=idx, groupId=group_id))
        
    circle = db.query(BookCircle).filter_by(id=circle_id).first()
    if circle:
        circle.starting = 1

    db.commit()

    # 첫 턴: 각 사용자 → 자기 책 읽기
    for user in participants:
        user_book = db.query(BookCircleBooks)\
            .filter_by(bookCircleId=circle_id, userName=user)\
            .first()
        if user_book:
            db.add(BookCircleLogs(
                bookCircleId=circle_id,
                turn=0,
                userName=user,
                bookIsbn=user_book.bookIsbn,
                timestamp=datetime.now(ZoneInfo("Asia/Seoul"))
            ))

    db.commit()

# 교환 실행
def exchange_books(db: Session, circle_id: int):
    # 현재 턴 확인
    latest_turn = db.query(func.max(BookCircleLogs.turn)).filter_by(bookCircleId=circle_id).scalar()
    next_turn = 1 if latest_turn is None else latest_turn + 1

    users = db.query(BookCircleMember)\
        .filter_by(bookCircleId=circle_id)\
        .order_by(BookCircleMember.orderIndex)\
        .all()
        
    books = []
    for user in users:
        user_book = db.query(BookCircleBooks)\
            .filter_by(bookCircleId=circle_id, userName=user.userName)\
            .first()
        if user_book:
            books.append(user_book)

    n = len(users)
    logs = []
    for i in range(n):
        user = users[i].userName
        book = books[(i + next_turn) % n].bookIsbn
        log = BookCircleLogs(
            bookCircleId=circle_id,
            turn=next_turn,
            userName=user,
            bookIsbn=book,
            timestamp=datetime.now(ZoneInfo("Asia/Seoul"))
        )
        db.add(log)
        logs.append(log)

    db.commit()
    is_last_turn = (next_turn == len(users) - 1)

    return {
        "logs": logs,
        "isLastTurn": is_last_turn  # 프론트에 전달
    }

# 현재 상태 조회 (마지막 교환 턴 정보)
def get_latest_logs(db: Session, circle_id: int):
    turn = db.query(func.max(BookCircleLogs.turn)).filter_by(bookCircleId=circle_id).scalar()
    if turn is None:
        return []
    return db.query(BookCircleLogs)\
        .filter_by(bookCircleId=circle_id, turn=turn)\
        .order_by(BookCircleLogs.bookIsbn)\
        .all()

# 북서클 리더인지 판단
def check_is_leader(db: Session, circle_id: int, user_name: str) -> bool:
    circle = db.query(BookCircle).filter_by(id=circle_id).first()
    if not circle:
        return False
    return circle.bookCircleLeader == user_name

# 로그 get
def get_all_logs_by_circle(db: Session, circle_id: int):
    return db.query(BookCircleLogs)\
        .filter_by(bookCircleId=circle_id)\
        .order_by(BookCircleLogs.turn, BookCircleLogs.userName)\
        .all()
