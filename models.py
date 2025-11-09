from sqlalchemy import Column, Integer, String, ForeignKey, Text, Double, TIMESTAMP, DateTime, Date, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, date
from database import Base   # 각각의 테이블들은 Base DB를 상속받음 
import pytz

KST = pytz.timezone('Asia/Seoul')

class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    userName = Column(String(256), unique=True, nullable=False)   # 아이디
    name = Column(String(256), unique=True)  # 닉네임
    profileImage = Column(String(1024), nullable=False, default="") # 기본값 = 기본프로필
    age = Column(Integer, nullable=False)
    gender = Column(String(256), nullable=False)
    password = Column(String(256), nullable=False)
    email = Column(String(256), unique=True, nullable=False)

    memberships = relationship("GroupMembers", back_populates="user")
    isPublic = Column(Boolean, default=True)

class EmailVerifyCode(Base):
    __tablename__ = "email_verify_codes"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False)
    code = Column(String(10), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Groups(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, index=True)
    groupLeaderName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    groupImage = Column(String(1024), nullable=False, default="")
    groupBackground = Column(String(1024), nullable=False, default="")
    groupName = Column(String(256), nullable=False)
    groupExpl = Column(Text, nullable=False)
    groupGenre = Column(String(256), nullable=False)
    openOrClose = Column(Integer, nullable=False)  # 공개 0 / 비공개 1
    password = Column(Integer, nullable=False)  
    memberLimits = Column(Integer, nullable=False)
    memberCounts = Column(Integer, nullable=False)
    genderAverage = Column(Double, nullable=False)
    ageAverage = Column(Double, nullable=False)

    members = relationship("GroupMembers", back_populates="group", cascade="all, delete-orphan") # 부모 그룹과 연결된 자식그룹 삭제
    favoritegroups = relationship("FavoriteGroups", back_populates="group", cascade="all, delete-orphan")
    groupbooks = relationship("GroupBooks", back_populates="group", cascade="all, delete-orphan")
    groupposts = relationship("GroupPosts", back_populates="group", cascade="all, delete-orphan")
    bookcircle = relationship("BookCircle", back_populates="group", cascade="all, delete-orphan")
    notifications = relationship("Notifications", back_populates="group", cascade="all, delete-orphan")

class Books(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    userName = Column(String(256), ForeignKey("users.userName"))
    bookName = Column(String(256), nullable=False)
    bookImage = Column(String(1024), nullable=False)
    bookAuthor = Column(String(256), nullable=False)
    accessDate   = Column(DateTime(timezone=True), nullable=False)
    endFlag = Column(Integer, nullable=False, default=0)
    progress = Column(Integer, nullable=False, default=0)
    oneLine = Column(Text, nullable=False, default="")  # 기본값 = 빈칸
    stars = Column(Integer, nullable=False, default=0)
    readingTime = Column(Integer, nullable=False, default=0)
    page = Column(Integer, nullable=False) # 책 페이지 수
    isbn = Column(String(256), nullable=False) # 책의 고유 id(isbn13자리리)


class FavoriteGroups(Base):
    __tablename__ = "favoritegroups"

    id = Column(Integer, primary_key=True, index=True)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    groupId = Column(Integer, ForeignKey("groups.id"), nullable=False)

    group = relationship("Groups", back_populates="favoritegroups")
    # members = relationship("GroupMembers", back_populates="favoritegroups")


class BookMemo(Base):
    __tablename__ = "bookmemo"

    id = Column(Integer, primary_key=True, index=True)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    bookIsbn = Column(String(256), nullable=False)
    textType = Column(Integer, nullable=False) # 0 -> memo, 1 -> interest
    content = Column(Text, nullable=False, default="") # text 내용
    openRange = Column(Integer, nullable=False) # 0 -> 비공개, 1 -> 친한그룹공개, 2 -> 전체공개
    favorites = Column(Integer, nullable=False) # 0 -> no favorite, 1 -> favorite
    contentPage = Column(Integer, nullable=False) # 메모 또는 인상깊은구절을 남길 페이지


class GroupMembers(Base):
    __tablename__ = "groupmembers"

    id = Column(Integer, primary_key=True, index=True)
    groupId = Column(Integer, ForeignKey("groups.id"), nullable=False)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    profileImage = Column(String(1024), nullable=False, default="")


    user = relationship("Users", back_populates="memberships")
    group = relationship("Groups", back_populates="members")

    # favoritegroups = relationship("FavoriteGroups", back_populates="members", cascade="all, delete-orphan")
    # bookcirclemember = relationship("BookCircleMember", back_populates="members", cascade="all, delete-orphan")



class GroupBooks(Base):
    __tablename__ = "groupbooks"

    id = Column(Integer, primary_key=True, nullable=False)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    groupId = Column(Integer, ForeignKey("groups.id"), nullable=False)
    bookIsbn = Column(String(256), nullable=False)

    group = relationship("Groups", back_populates="groupbooks")


class GroupPosts(Base):
    __tablename__ = "groupposts"

    id = Column(Integer, primary_key=True, index=True)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    profileImage = Column(String(1024), nullable=False, default="")
    groupId = Column(Integer, ForeignKey("groups.id"), nullable=False)
    postName = Column(String(256), nullable=False)
    postContent = Column(Text, nullable=False)
    likes = Column(Integer, nullable=False, default=0)
    commentCnt = Column(Integer, nullable=False, default=0)
    createAt = Column(DateTime(timezone=True), default=lambda: datetime.now(KST))

    group = relationship("Groups", back_populates="groupposts")
    comments = relationship("Comments", back_populates="posts", cascade="all, delete-orphan")
    hearts = relationship("Hearts", back_populates="posts", cascade="all, delete-orphan")



class ReadingPages(Base):
    __tablename__ = "readingpages"

    id = Column(Integer, primary_key=True, index=True)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    pages = Column(Integer, nullable=False)
    date = Column(Date, nullable=False)
  

class BookCircle(Base):
    __tablename__ = "bookcircle"

    id = Column(Integer, primary_key=True, index=True)
    bookCircleLeader = Column(String(256), ForeignKey("users.userName"), nullable=False)
    groupId = Column(Integer, ForeignKey("groups.id"), nullable=False)
    circleName = Column(String(256), nullable=False, default="")
    circleIntro = Column(Text, nullable=False, default="")
    memberCounts = Column(Integer, nullable=False)
    starting = Column(Integer, nullable=False, default=0) # 진행 전 0 / 진행 중 1 / 완료 2

    group = relationship("Groups", back_populates="bookcircle")

    bookcirclemember = relationship("BookCircleMember", back_populates="circle", cascade="all, delete-orphan")
    bookcirclebooks = relationship("BookCircleBooks", back_populates="circle", cascade="all, delete-orphan")
    bookcirclelogs = relationship("BookCircleLogs", back_populates="circle", cascade="all, delete-orphan" )




class BookCircleMember(Base):
    __tablename__ = "bookcirclemember"
    
    id = Column(Integer, primary_key=True, index=True)
    groupId = Column(Integer, ForeignKey("groups.id"), nullable=False)
    bookCircleId = Column(Integer, ForeignKey("bookcircle.id"), nullable=False)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    profileImage = Column(String(1024), nullable=False, default="")
    orderIndex = Column(Integer, nullable=False, default=0)  # 사용자 랜덤 순서

    circle = relationship("BookCircle", back_populates="bookcirclemember")
    # members = relationship("GroupMembers", back_populates="bookcirclemember")

    

class BookCircleBooks(Base):
    __tablename__ = "bookcirclebooks"

    id = Column(Integer, primary_key=True, index=True)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    bookCircleId = Column(Integer, ForeignKey("bookcircle.id"), nullable=False)
    bookIsbn = Column(String(256), nullable=False)

    circle = relationship("BookCircle", back_populates="bookcirclebooks")

    
class BookCircleLogs(Base):
    __tablename__ = "bookcirclelogs"

    id = Column(Integer, primary_key=True)
    bookCircleId = Column(Integer, ForeignKey("bookcircle.id"), nullable=False)
    turn = Column(Integer, nullable=False)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    bookIsbn = Column(String(256), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    circle = relationship("BookCircle", back_populates="bookcirclelogs")


class Comments(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    profileImage = Column(String(1024), nullable=False, default="")
    groupId = Column(Integer, ForeignKey("groups.id"), nullable=False)
    postId = Column(Integer, ForeignKey("groupposts.id"), nullable=False)
    comment = Column(Text, nullable=False)
    commentTime = Column(DateTime(timezone=True), default=lambda: datetime.now(KST))

    posts = relationship("GroupPosts", back_populates="comments")

class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    groupLeaderName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    groupId = Column(Integer, ForeignKey("groups.id"), nullable=False)
    noticeName = Column(String(256), nullable=False)
    noticeContent = Column(Text, nullable=False)
    createAt = Column(DateTime(timezone=True), default=lambda: datetime.now(KST))


    group = relationship("Groups", back_populates="notifications")

class Hearts(Base):
    __tablename__ = "heart"

    id = Column(Integer, primary_key=True)
    userName = Column(String(256), ForeignKey("users.userName"), nullable=False)
    groupId = Column(Integer, ForeignKey("groups.id"), nullable=False)
    postId = Column(Integer, ForeignKey("groupposts.id"), nullable=False)

    posts = relationship("GroupPosts", back_populates="hearts")


