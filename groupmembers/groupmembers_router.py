from fastapi import APIRouter, Depends, Body, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import Groups, GroupMembers, Users
from users.users_crud import get_current_user


router = APIRouter(
    prefix="/groupmembers"
)

# 그룹 멤버 
@router.get("/showGroupMembers/{groupId}")
async def show_group_members(
    groupId: int, 
    current_user: Users = Depends(get_current_user), 
    db: Session = Depends(get_db)
    ):

    membership = db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
        GroupMembers.userName == current_user.userName
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="그룹 멤버가 아닙니다.")
    
    members = db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
    ).all()

    result = []

    for m in members:
        user = db.query(Users).filter(
            Users.userName == m.userName
        ).first()
        result.append({
            "userName": m.userName,
            "name": user.name,
            "profileImage":m.profileImage
        })
    return result
    


    
