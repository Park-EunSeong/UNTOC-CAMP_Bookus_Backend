from sqlalchemy.orm import Session
from models import Hearts, GroupMembers, GroupPosts

def toggleHeart(db: Session, userName: str, groupId: int, postId: int):
    
    # 하트가 이미 존재하는지 확인
    existing_heart = db.query(Hearts).filter(
        Hearts.userName == userName,
        Hearts.groupId == groupId,
        Hearts.postId == postId
    ).first()

    # 하트가 존재하는 경우: 삭제 및 좋아요 수 감소
    if existing_heart:
        db.delete(existing_heart)  # 하트 삭제
        post = db.query(GroupPosts).filter(
            GroupPosts.id == postId,
            GroupPosts.groupId == groupId
        ).first()
        
        if post:
            post.likes -= 1  # 좋아요 수 감소
            db.add(post)
            db.commit()
            db.refresh(post)
        db.commit()
        return {"message": "좋아요가 취소되었습니다."}
    
    # 하트가 존재하지 않는 경우: 추가 및 좋아요 수 증가
    else:
        # 그룹원 여부 확인
        existing_member = db.query(GroupMembers).filter(
            GroupMembers.groupId == groupId,
            GroupMembers.userName == userName
        ).first()

        if not existing_member:
            raise ValueError("그룹원만 가능합니다.")
        
        # 게시물이 해당 그룹에 속하는지 확인
        post = db.query(GroupPosts).filter(
            GroupPosts.id == postId,
            GroupPosts.groupId == groupId
        ).first()

        if not post:
            raise ValueError("해당 게시물이 존재하지 않습니다.")
        
        # 좋아요 수 증가
        post.likes += 1
        db.add(post)
        
        # 하트 테이블에 좋아요 정보 저장
        heart = Hearts(
            userName=userName,
            groupId=groupId,
            postId=postId,
        )
        db.add(heart)
        db.commit()
        db.refresh(heart)

        return {"message": "좋아요가 추가되었습니다."}
