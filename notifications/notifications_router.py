from fastapi import APIRouter, Depends, Body, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from users.users_crud import get_current_user
from .notifications_schema import NoticeCreate
from .notifications_crud import createNotice, updateNotice, deleteNotice
from models import Users, Notifications, GroupMembers

router = APIRouter(
    prefix="/notifications"
)

# 공지 생성
@router.post("/createNotice/{groupId}")
async def create_notice(
    data: NoticeCreate,
    groupId: int,
    db: Session = Depends(get_db),
    groupLeaderName: Users = Depends(get_current_user)
):
    try:
        createNotice(
            db=db,
            groupLeaderName=groupLeaderName.userName,
            groupId=groupId,
            noticeName=data.noticeName,
            noticeContent=data.noticeContent
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"create completly"}

# 공지 수정
@router.put("/updateNotice/{groupId}/{id}")
async def update_notice(
    data: NoticeCreate,
    groupId: int,
    id: int,
    db: Session = Depends(get_db),
    groupLeaderName: Users = Depends(get_current_user)
):
    try:
        updateNotice(
            db=db,
            groupId=groupId,
            groupLeaderName=groupLeaderName.userName,
            noticeId=id,
            noticeName=data.noticeName,
            noticeContent=data.noticeContent
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"update completly"}

# 공지 삭제
@router.delete("/deleteNotice/{groupId}/{id}")
async def delete_notice(
    groupId: int,
    id: int,
    db: Session = Depends(get_db),
    groupLeaderName: Users = Depends(get_current_user)
):
    try:
        deleteNotice(
            db=db,
            groupId=groupId,
            noticeId=id,
            groupLeaderName=groupLeaderName.userName
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"delete completly"}

# 공지 보기
@router.get("/showNotice/{groupId}")
async def show_notice(
    groupId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    notice = db.query(Notifications).join(
        GroupMembers, GroupMembers.groupId == groupId
    ).filter(
        GroupMembers.userName == current_user.userName,
        Notifications.groupId == groupId
    ).all()

    return [
        {
            "id": n.id,
            "noticeName": n.noticeName,
            "noticeContent": n.noticeContent,
            "createAt": n.createAt
        }
        for n in notice
    ]