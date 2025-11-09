from sqlalchemy.orm import Session
from models import Notifications, Groups

# 공지 생성
def createNotice(db: Session, groupLeaderName: str, groupId: int, noticeName: str, noticeContent: str):
    newNotice = Notifications(
        groupLeaderName = groupLeaderName,
        groupId = groupId,
        noticeName = noticeName,
        noticeContent = noticeContent
    )

    exsiting = db.query(Groups).filter(
        Groups.groupLeaderName == groupLeaderName,
        Groups.id == groupId
    ).first()

    if not exsiting:
        raise ValueError("공지를 생성할 수 없습니다.")
    
    db.add(newNotice)
    db.commit()
    db.refresh(newNotice)

    return newNotice

# 공지 수정
def updateNotice(db: Session, groupLeaderName: str, groupId: int, noticeId: int ,noticeName: str, noticeContent: str):

    exsiting = db.query(Groups).filter(
        Groups.groupLeaderName == groupLeaderName,
        Groups.id == groupId
    ).first()

    if not exsiting:
        return ValueError("공지를 수정할 수 없습니다.")
    
    notice = db.query(Notifications).filter(
        Notifications.groupLeaderName == groupLeaderName,
        Notifications.groupId == groupId,
        Notifications.id == noticeId
    ).first()

    notice.noticeName = noticeName
    notice.noticeContent = noticeContent

    db.commit()
    db.refresh(notice)

    return notice

# 공지 삭제
def deleteNotice(db: Session, groupLeaderName: str, groupId: int, noticeId: int):

    exsiting = db.query(Groups).filter(
        Groups.groupLeaderName == groupLeaderName,
        Groups.id == groupId
    ).first()

    if not exsiting:
        return ValueError("공지를 삭제할 수 없습니다.")
    
    notice = db.query(Notifications).filter(
        Notifications.groupLeaderName == groupLeaderName,
        Notifications.groupId == groupId,
        Notifications.id == noticeId
    ).first()

    db.delete(notice)
    db.commit()

    




