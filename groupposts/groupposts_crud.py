from sqlalchemy.orm import Session
from models import GroupPosts, GroupMembers, Users

# 게시글 생성
def createPost(db: Session, userName: str, profileImage: str, groupId: int, postName: str, postContent: str):

    existing = db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
        GroupMembers.userName == userName
    ).first()

    if not existing:
        raise ValueError("게시글을 작성할 수 없습니다.")
    

    newPost = GroupPosts(
        userName = userName,
        profileImage = profileImage,
        groupId = groupId,
        postName = postName,
        postContent = postContent
    )

    db.add(newPost)
    db.commit()
    db.refresh(newPost)
    
    return newPost

# 게시글 수정
def updatePost(db: Session, userName: str, groupId: int, postId: int, postName: str, postContent: str):
        
    existing = db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
        GroupMembers.userName == userName
    ).first()

    if not existing:
        raise ValueError("게시글을 수정할 수 없습니다.")
    
    posts = db.query(GroupPosts).filter(
        GroupPosts.groupId == groupId,
        GroupPosts.id == postId
    ).first()

    if not posts:
        raise ValueError("게시글이 없습니다.")
    
    if posts.userName != userName:
        raise ValueError("작성자만 수정할 수 있습니다.")
    
    posts.postName = postName
    posts.postContent = postContent

    db.commit()
    db.refresh(posts)

    return posts

#게시글 삭제
def deletePost(db: Session, userName: str, groupId: int, postId: int):
    existing = db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
        GroupMembers.userName == userName
    ).first()

    if not existing:
        raise ValueError("게시글을 삭제할 수 없습니다.")
    
    posts = db.query(GroupPosts).filter(
        GroupPosts.groupId == groupId,
        GroupPosts.id == postId
    ).first()

    if not posts:
        raise ValueError("게시글이 없습니다.")
    
    if posts.userName != userName:
        raise ValueError("작성자만 삭제할 수 있습니다.")
    
    db.delete(posts)
    db.commit()


    
