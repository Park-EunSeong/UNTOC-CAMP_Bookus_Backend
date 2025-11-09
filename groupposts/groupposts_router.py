from fastapi import APIRouter, Depends, Body, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from users.users_crud import get_current_user
from .groupposts_crud import createPost, updatePost, deletePost
from .groupposts_schema import PostCreate 
from models import GroupPosts, Users, GroupMembers

router = APIRouter(
    prefix="/groupposts"
)

# 게시글 생성
@router.post("/postCreate/{groupId}")
async def post_create(
    data: PostCreate,
    groupId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    try:
        createPost(
            db=db,
            userName=current_user.userName,
            profileImage=current_user.profileImage,
            groupId=groupId,
            postName=data.postName,
            postContent=data.postContent
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"post completly"}

# 게시글 수정
@router.put("/updatePost/{groupId}/{id}")
async def update_post(
    data: PostCreate,
    groupId: int,
    id: int,
    db: Session = Depends(get_db),
    current_uesr : Users = Depends(get_current_user)
):
    try:
        updatePost(
            db=db,
            userName=current_uesr.userName,
            groupId=groupId,
            postId=id,
            postName=data.postName,
            postContent=data.postContent
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"update complety"}

# 게시글 삭제
@router.delete("/deletePost/{groupId}/{id}")
async def delete_post(
    groupId: int,
    id: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    try:
        deletePost(
            db=db,
            userName=current_user.userName,
            groupId=groupId,
            postId=id
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"delete complety"}

# 게시글 보기
@router.get("/showPost/{groupId}")
async def show_post(
    groupId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    posts = db.query(GroupPosts).join(
        GroupMembers, GroupMembers.groupId == GroupPosts.groupId
    ).filter(
        GroupPosts.groupId == groupId,
        GroupMembers.userName == current_user.userName
    ).all()


    result = []

    for p in posts:
        user = db.query(Users).filter(
            Users.userName == p.userName
        ).first()
        result.append({
            "id": p.id,
            "name": user.name,
            "userName": p.userName,
            "profileImage": p.profileImage,
            "postName": p.postName,
            "postContent": p.postContent,
            "likes": p.likes,
            "commentCnt": p.commentCnt,
            "createAt": p.createAt
        })
    return result