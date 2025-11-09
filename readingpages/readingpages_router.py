from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from .readingpages_crud import update_reading_log, get_reading_logs
from .readingpages_schema import ReadingPageCreate, ReadingPageOut
from users.users_crud import get_current_user  # 사용자 인증
from models import Users
from datetime import date
from typing import List

router = APIRouter(prefix="/reading-log",)

@router.post("/", response_model=ReadingPageOut)
def post_reading_log(
    data: ReadingPageCreate,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    return update_reading_log(db, user_name=current_user.userName, pages=data.pages)

@router.get("/", response_model=List[ReadingPageOut])
def get_logs(
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    return get_reading_logs(db, user_name=current_user.userName)

# 다른사람거
@router.get("/{userName}", response_model=List[ReadingPageOut])
def get_logs_of_other_user(
    userName: str,
    db: Session = Depends(get_db)
):
    # 사용자 존재 여부 확인 (선택)
    from models import Users
    user = db.query(Users).filter(Users.userName == userName).first()
    if not user:
        raise HTTPException(status_code=404, detail="해당 사용자가 존재하지 않습니다.")

    return get_reading_logs(db, user_name=userName)
