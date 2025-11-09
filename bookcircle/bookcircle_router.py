from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from users.users_crud import get_current_user
from .bookcircle_schema import BookCircleCreate
from .bookcircle_crud import createBookCircle, joinBookCircle, deleteBookCircle
from models import Users, GroupMembers, BookCircle

router = APIRouter(
    prefix="/bookcircle"
)

# 책바퀴 생성
@router.post("/createBookCircle/{groupId}")
async def create_bookcircle(
    data: BookCircleCreate,
    groupId: int,
    db: Session = Depends(get_db),
    bookCircleLeader: Users = Depends(get_current_user)
):
    try:
        newBookCircle = createBookCircle(
            db=db,
            groupId=groupId,
            bookCircleLeader=bookCircleLeader.userName,
            circleName=data.circleName,
            circleIntro=data.circleIntro,
            memberCounts=data.memberCounts,
            starting=data.starting
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"id": newBookCircle.id}

# 책바퀴 참가
@router.post("/joinBookCircle/{groupId}/{bookCircleId}")
async def join_bookcircle(
    groupId: int,
    bookCircleId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    try:
        joinBookCircle(
            db=db,
            bookCircleId=bookCircleId,
            groupId=groupId,
            userName=current_user.userName
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"join completely"}

# 책바퀴 삭제
@router.delete("/deleteBookCircle/{groupId}/{bookCircleId}")
async def delete_bookcircle(
    bookCircleId: int,
    groupId: int,
    db: Session = Depends(get_db),
    bookCircleLeader: Users = Depends(get_current_user)
):
    try:
        deleteBookCircle(
            db=db,
            bookCircleId=bookCircleId,
            groupId=groupId,
            bookCircleLeader=bookCircleLeader.userName
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"delete completely"}

# 책바퀴 보여주기
@router.get("/showBookCircle/{groupId}")
async def show_bookcircle(
    groupId: int,
    db: Session = Depends(get_db),
    bookCircleLeader: Users = Depends(get_current_user)
):
    # 해당 그룹에 멤버로 가입되어 있는지 확인
    membership = db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
        GroupMembers.userName == bookCircleLeader.userName
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="그룹 멤버가 아닙니다.")
    
    # 해당 그룹에 속한 모든 책바퀴 조회
    book_circles = db.query(BookCircle).filter(
        BookCircle.groupId == groupId
    ).all()

    result = []
    for book_circle in book_circles:
        result.append({
            "id": book_circle.id,
            "groupId": book_circle.groupId,
            "circleName": book_circle.circleName,
            "circleIntro": book_circle.circleIntro,
            "memberCounts": book_circle.memberCounts,
            "starting": book_circle.starting
        })

    return result

    