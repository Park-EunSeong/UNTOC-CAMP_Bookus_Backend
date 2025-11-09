from fastapi import APIRouter, Depends, Body, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from users.users_crud import get_current_user
from .hearts_crud import toggleHeart
from models import Users, Hearts

router = APIRouter(
    prefix="/hearts"
)

@router.post("/toggleHeart/{groupId}/{postId}")
async def toggle_heart(
    groupId: int,
    postId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    try:
        result = toggleHeart(
            db=db,
            groupId=groupId,
            postId=postId,
            userName=current_user.userName
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return result

@router.get("/showHeart/{groupId}/{postId}")
async def show_heart(
    groupId: int,
    postId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    heart = db.query(Hearts).filter(
        Hearts.groupId == groupId,
        Hearts.postId == postId,
        Hearts.userName == current_user.userName,
    ).first()

    result = False

    if heart:
        result = True

    return result