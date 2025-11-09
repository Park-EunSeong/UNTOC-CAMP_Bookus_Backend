from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from users.users_crud import get_current_user
from models import GroupMembers, Users, BookCircleMember, BookCircle

router = APIRouter(
    prefix="/bookcirclemember"
)

# 책바퀴 멤버 보여주기
@router.get("/showBookCircleMember/{groupId}/{bookCircleId}")
async def show_bookcirclemember(
    groupId: int,
    bookCircleId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    membership = db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
        GroupMembers.userName == current_user.userName
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="그룹 멤버가 아닙니다.")
     
    members = (
    db.query(BookCircleMember).join(
          BookCircle,
          BookCircle.id == bookCircleId
      )
      .filter(
          BookCircle.groupId == groupId,
          BookCircleMember.bookCircleId == bookCircleId
      ) 
      .all()
)

    result = []
    for m in members:
        user = db.query(Users).filter(Users.userName == m.userName).first()
        result.append({
            "userName": m.userName,
            "name": user.name,
            "profileImage": user.profileImage,
        })

    return result
    
    