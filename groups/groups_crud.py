from sqlalchemy.orm import Session
from sqlalchemy import and_
from models import Groups, GroupMembers, Users, BookCircle, BookCircleMember, FavoriteGroups



# 그룹 생성
def createGroup(db: Session, groupLeaderName: str, groupImage: str, groupBackground: str, groupName: str, groupExpl: str, groupGenre: str, openOrClose: int, password: int, memberLimits: int, memberCounts: int, genderAverage: float, ageAverage: float):
    newGroup = Groups(
        groupLeaderName = groupLeaderName,
        groupImage = groupImage,
        groupBackground = groupBackground,
        groupName = groupName,      
        groupExpl = groupExpl,
        groupGenre = groupGenre,
        openOrClose = openOrClose,
        password = password,
        memberLimits = memberLimits,
        memberCounts = memberCounts,
        genderAverage = genderAverage,
        ageAverage = ageAverage
    )

    if memberLimits <= 0:
        raise ValueError("인원 수를 늘려주세요.")
    
    if memberLimits > 15:
        raise ValueError("인원 수를 줄여주세요.")
    
    newGroup.memberCounts+=1
    db.add(newGroup)
    db.commit()
    db.refresh(newGroup)

    user = db.query(Users).filter(
        Users.userName == groupLeaderName
    ).first()


    membership = GroupMembers(
        groupId = newGroup.id,
        userName = groupLeaderName,
        profileImage = user.profileImage
    )

    db.add(membership)
    db.commit()
    db.refresh(membership)

    return newGroup


# 그룹 수정 및 업데이트
def updateGroup(db: Session, groupId: int, groupLeaderName: str, groupImage: str, groupBackground: str, groupName: str, groupExpl: str, memberLimits: int, groupGenre: str, openOrClose: int, password: int):
    
    # DB에서 그룹 정보 가져오기
    group = db.query(Groups).filter(
        Groups.id == groupId,
        Groups.groupLeaderName == groupLeaderName
    ).first()

    if not group:
        raise ValueError("수정할 수 없습니다.")

    # 기존 데이터 수정 및 업데이트
    group.groupImage = groupImage
    group.groupBackground = groupBackground
    group.groupName = groupName
    group.groupExpl = groupExpl
    group.memberLimits = memberLimits
    group.groupGenre = groupGenre
    group.openOrClose = openOrClose
    group.password = password

    if group.memberLimits < group.memberCounts:
        raise ValueError("인원을 늘려주세요.")

    db.commit()
    db.refresh(group)

    return group
    


# 그룹 삭제
def deleteGroup(db: Session, groupId: int, groupLeaderName: str):
    
    # DB에서 그룹 정보 가져오기
    group = db.query(Groups).filter(
        Groups.id == groupId,
        Groups.groupLeaderName == groupLeaderName
    ).first()

    if not group:
        raise ValueError("삭제할 수 없습니다.")

    # 삭제
    db.delete(group)
    db.commit()


# 그룹 가입
def joinGroup(db: Session, groupId: int, userName: str, password: int):

    # 비공개일 경우 비밀번호 확인
    group = db.query(Groups).filter(
        Groups.id == groupId
        ).first()
    
    if group.openOrClose == 1 and group.password != password:
        raise ValueError("비밀번호가 틀렸습니다.")
    
    # 기존 회원인지 확인
    existing = db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
        GroupMembers.userName == userName
    ).first()

    if existing:
        raise ValueError("이미 가입된 그룹입니다.")

    # 인원 확인
    if group.memberCounts >= group.memberLimits:
        raise ValueError("정원 초과입니다.")
    
    # 사용자 정보
    user = db.query(Users).filter(
        Users.userName == userName
    ).first()
    
    if not user:
        raise ValueError("존재하지 않는 사용자입니다.")
    
    # 그룹 가입
    membership = GroupMembers(
        groupId = groupId,
        userName = userName,
        profileImage = user.profileImage
    )
    
    # 사용자 나이 및 성별
    age = user.age
    if user.gender == "male":
        gender = 1
    else:
        gender = 0
    
    # 평균 나이 및 성별
    group.ageAverage = (group.ageAverage * group.memberCounts + age) / (group.memberCounts+1)
    group.genderAverage = (group.genderAverage * group.memberCounts + gender) / (group.memberCounts+1)
    group.memberCounts+=1 
    db.add(membership)
    db.commit()
    db.refresh(membership)
    db.refresh(group) 

    return membership


# 그룹 떠나기
def leaveGroup(db: Session, groupId: int, userName: str):

    membership = db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
        GroupMembers.userName == userName
    ).first()

    if not membership:
        raise ValueError("해당 그룹에 가입되어 있지 않습니다.")
    
    leader = db.query(Groups).filter(
        Groups.id == groupId,
        Groups.groupLeaderName == userName
    ).first()

    if leader:
        raise ValueError("그룹을 떠날 수 없습니다.")

    db.query(FavoriteGroups).filter(
        FavoriteGroups.groupId == groupId,
        FavoriteGroups.userName == userName
    ).delete(synchronize_session=False)

    db.query(GroupMembers).filter(
        GroupMembers.groupId == groupId,
        GroupMembers.userName == userName
    ).delete(synchronize_session=False)


    user = db.query(Users).filter(
        Users.userName == userName
    ).first()

    group = db.query(Groups).filter(
        Groups.id == groupId
        ).first()
    if not group:
        raise ValueError("그룹을 찾을 수 없습니다.")
        
    age = user.age
    gender = 1 if user.gender == "male" else 0

    cnt = group.memberCounts
    
    group.ageAverage = (group.ageAverage * cnt - age) / (cnt-1)
    group.genderAverage = (group.genderAverage * cnt - gender) / (cnt-1)
    group.memberCounts = cnt-1

    db.commit()