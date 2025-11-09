from sqlalchemy.orm import Session
from models import Comments, GroupMembers, Groups, GroupPosts

# 댓글 작성
def writeComment(db: Session, groupId: int, postId: int, userName: str, profileImage: str, comment: str):

    comment = Comments(
        userName = userName,
        profileImage = profileImage,
        groupId = groupId,
        postId = postId,
        comment = comment
    )

    membership = db.query(GroupMembers).filter(
        Groups.id == groupId,
        GroupMembers.userName == userName,
    ).first()

    post = db.query(GroupPosts).filter(
        GroupPosts.id == postId,
        GroupPosts.groupId == groupId
    ).first()

    if not membership:
        raise ValueError("댓글을 작성할 수 없습니다.")
    
    post.commentCnt+=1
    db.add(comment)
    db.commit()
    db.refresh(comment)

    return comment

# 댓글 수정
def updateComment(db: Session, groupId: int, postId: int, commentId: int, userName: str, comment: str):

    comments = db.query(Comments).filter(
        Comments.postId == postId,
        Comments.userName == userName,
        Comments.groupId == groupId,
        Comments.id == commentId
    ).first()

    if not comments:
        raise ValueError("댓글을 수정할 수 없습니다.")
    
    comments.comment = comment

    db.commit()
    db.refresh(comments)

    return comments

#댓글 삭제
def deleteComment(db: Session, groupId: int, postId: int, commentId: int, userName: str):
    comments = db.query(Comments).filter(
        Comments.postId == postId,
        Comments.userName == userName,
        Comments.groupId == groupId,
        Comments.id == commentId
    ).first()

    if not comments:
        raise ValueError("댓글을 삭제할 수 없습니다.")
    
    post = db.query(GroupPosts).filter(
        GroupPosts.id == postId,
        GroupPosts.groupId == groupId
    ).first()
    
    post.commentCnt-=1
    db.delete(comments)
    db.commit()

