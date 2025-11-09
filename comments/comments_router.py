from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_
from sqlalchemy.orm import Session
from database import get_db
from users.users_crud import get_current_user
from .comments_schema import CommentWrite
from comments.comments_crud import writeComment, updateComment, deleteComment
from models import Users, Comments, GroupMembers

router = APIRouter(
    prefix="/comments"
)

# 댓글 작성
@router.post("/writeComment/{groupId}/{id}")
async def wirte_comment(
    data: CommentWrite,
    groupId: int,
    postId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    comment = writeComment(
        db=db,
        groupId=groupId,
        postId=postId,
        userName=current_user.userName,
        profileImage=current_user.profileImage,
        comment=data.comment
    )

    return comment

# 댓글 수정
@router.put("/updateComment/{groupId}/{postId}/{id}")
async def update_comment(
    data: CommentWrite,
    groupId: int,
    postId: int,
    id: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    try:
        updateComment(
            db=db,
            groupId=groupId,
            postId=postId,
            commentId=id,
            userName=current_user.userName,
            comment=data.comment
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"update complety"}

#댓글 삭제
@router.delete("/deleteComment/{groupId}/{postId}/{id}")
async def delete_comment(   
    groupId: int,
    postId: int,
    id: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    try:
        deleteComment(
            db=db,
            groupId=groupId,
            postId=postId,
            commentId=id,
            userName=current_user.userName,
        )
    
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"delete complety"}

@router.get("/showComment/{groupId}/{postId}")
async def show_comment(
    groupId: int,
    postId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    comments = db.query(Comments).join(
        GroupMembers, and_ ( 
        GroupMembers.groupId == Comments.groupId,
        GroupMembers.userName == current_user.userName )
    ).filter(
        Comments.groupId == groupId,
        Comments.postId == postId
    ).all()

    result = []
    for c in comments:
        user = db.query(Users).filter(
            Users.userName == c.userName
        ).first()

        result.append({
            "id": c.id,
            "name": user.name,
            "userName": c.userName,
            "profileImage": c.profileImage,
            "comment": c.comment,
            "commentTime": c.commentTime
        })

    return result


    