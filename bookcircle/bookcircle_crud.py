from sqlalchemy.orm import Session
from models import BookCircle, BookCircleMember, GroupMembers, Users

# 책바퀴 생성
def createBookCircle(db: Session, bookCircleLeader: str, groupId: int, circleName: str, circleIntro: str, memberCounts: int, starting: int):

    bookcircle = BookCircle(
        bookCircleLeader = bookCircleLeader,
        groupId = groupId,
        circleName = circleName,
        circleIntro = circleIntro,
        memberCounts = memberCounts,
        starting = starting
    )

    existing = db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
        GroupMembers.userName == bookCircleLeader
    ).first()

    if not existing:
        raise ValueError("책바퀴를 생성할 수 없습니다.")
    
    bookcircle.memberCounts+=1
    db.add(bookcircle)
    db.commit()
    db.refresh(bookcircle)

    user = db.query(Users).filter(
        Users.userName == bookCircleLeader
    ).first()

    circlemember = BookCircleMember(
        bookCircleId = bookcircle.id,
        userName = bookCircleLeader,
        profileImage = user.profileImage,
        orderIndex = 0,
        groupId=groupId
    )

    db.add(circlemember)
    db.commit()
    db.refresh(circlemember)

    return bookcircle

# 책바퀴 참가
def joinBookCircle(db: Session, userName: str, groupId: int, bookCircleId: int):

    existing = db.query(BookCircleMember).filter(
        BookCircleMember.bookCircleId == bookCircleId,
        BookCircleMember.userName == userName
    ).first()

    if existing:
        raise ValueError("이미 가입된 책바퀴입니다.")
    
    user = db.query(Users).filter(
        Users.userName == userName
    ).first()

    member = BookCircleMember(
        bookCircleId = bookCircleId,
        userName = userName,
        profileImage = user.profileImage,
        orderIndex = 0,
        groupId = groupId
    )
    
    bookcircle = db.query(BookCircle).filter(
        BookCircle.groupId == groupId,
        BookCircle.id == bookCircleId  
    ).first()


    bookcircle.memberCounts+=1
    db.add(member)
    db.commit()
    db.refresh(member)

    return member

# 책바퀴 삭제
def deleteBookCircle(db: Session, bookCircleLeader: str, groupId: int, bookCircleId: int):
    
    bookcircle = db.query(BookCircle).filter(
        BookCircle.id == bookCircleId,
        BookCircle.groupId == groupId,
        BookCircle.bookCircleLeader == bookCircleLeader
    ).first()

    if not bookcircle:
        raise ValueError("삭제할 수 없습니다.")

    db.delete(bookcircle)
    db.commit()       

