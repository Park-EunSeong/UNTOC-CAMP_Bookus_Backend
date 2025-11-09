from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy import desc
from sqlalchemy.orm import Session
from database import get_db
from .groups_crud import createGroup, updateGroup, deleteGroup, joinGroup, leaveGroup
from users.users_crud import get_current_user
from .groups_schema import GroupCreate, GroupUpdate, GroupJoin
from models import Users, Groups, GroupMembers, GroupBooks, GroupPosts, Books
import shutil
import uuid
import os



router = APIRouter(
    prefix="/groups"
)

# 그룹 생성 
@router.post("/createGroup")
async def create_group(
    data: GroupCreate,
    groupLeaderName: Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    genderAverage=1.0
    if (groupLeaderName.gender=="female"):
        genderAverage=0.0
    ageAverage=groupLeaderName.age

    newGroup = createGroup(
        db,
        groupLeaderName.userName,
        groupImage= data.groupImage,
        groupBackground=data.groupBackground,
        groupName = data.groupName,
        groupExpl = data.groupExpl,
        groupGenre = data.groupGenre,
        openOrClose = data.openOrClose,
        password = data.password,
        memberLimits = data.memberLimits,
        memberCounts = data.memberCounts,
        genderAverage = genderAverage,
        ageAverage = ageAverage
    )

    return newGroup

# 모든 그룹 
@router.get("/allGroup")
async def show_all_group(db: Session = Depends(get_db)):
    groups = db.query(Groups).all()

    result = []

    for g in groups:
        if g.openOrClose == 1:
            result.append({
                "id": g.id,
                "groupName": g.groupName,
                "groupImage": g.groupImage,
                "openOrClose": g.openOrClose
            })
        else:
            result.append({
            "id": g.id,
            "groupName": g.groupName,
            "groupImage": g.groupImage,
            "groupExpl": g.groupExpl,
            "groupGenre": g.groupGenre,
            "memberCounts": g.memberCounts,
            "openOrClose": g.openOrClose
            })
    
    return result

# 내가 참여한 그룹
@router.get("/myGroup")
async def show_my_group(db: Session = Depends(get_db), currentUser: Users = Depends(get_current_user)):
    myGroups = db.query(Groups).join(
        GroupMembers, GroupMembers.groupId == Groups.id
    ).filter(
        GroupMembers.userName == currentUser.userName
    ).all()

    return [
        {   "id": data.id,
            "groupName": data.groupName,
            "groupImage": data.groupImage,
            "groupExpl": data.groupExpl,
            "groupGenre": data.groupGenre,
            "memberCounts": data.memberCounts
        }
        for data in myGroups
    ]

# 그룹 수정 및 업데이트
@router.put("/updateGroup/{groupId}")
async def update_group(
    data: GroupUpdate,
    groupId: int,
    groupLeaderName: Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        updateGroup(
            db=db,
            groupId=groupId,
            groupLeaderName=groupLeaderName.userName,
            groupImage=data.groupImage,
            groupBackground=data.groupBackground,
            groupName=data.groupName,
            groupExpl=data.groupExpl,
            memberLimits=data.memberLimits,
            groupGenre=data.groupGenre,
            openOrClose=data.openOrClose,
            password=data.password
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"update completely"}



# 그룹 삭제
@router.delete("/deleteGroup/{groupId}")
async def delete_group(
    groupId: int,
    db: Session = Depends(get_db),
    groupLeaderName: Users = Depends(get_current_user),
):
    try:
        deleteGroup(
            db=db,
            groupId=groupId,
            groupLeaderName=groupLeaderName.userName
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"delete completely"}



# 그룹 가입
@router.post("/joinGroup/{groupId}")
async def join_group(
    data: GroupJoin,
    groupId: int,
    db: Session = Depends(get_db),
    currentUser: Users = Depends(get_current_user),
):
    try:
        joinGroup(
            db=db,
            groupId=groupId,
            userName=currentUser.userName,
            password=data.password
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"join completely"}

# 그룹 떠나기
@router.delete("/leaveGroup/{groupId}")
async def leave_group(
    groupId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    try:
        leaveGroup(
            db=db,
            groupId=groupId,
            userName=current_user.userName
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    return {"delete completely"}

    

# 책을 등록한 그룹
@router.get("/sameBookGroup/{isbn}")
async def same_book_group(
    isbn: str,
    current_user: Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    groups = db.query(Groups).join(
        GroupBooks, GroupBooks.groupId == Groups.id
    ).join(
        GroupMembers, GroupMembers.groupId == Groups.id
    ).filter(
        GroupBooks.bookIsbn == isbn,
        GroupMembers.userName == current_user.userName
    ).all()

    return [
        {   "id": data.id,
            "groupImage": data.groupImage,
            "groupName": data.groupName,
            "groupGenre": data.groupGenre,
            "memberCounts": data.memberCounts
        }
        for data in groups
    ]

# 그룹 정보
@router.get("/groupInfo/{groupId}")
async def group_info(
    groupId: int,
    db: Session = Depends(get_db)
):
    groups = db.query(Groups, GroupBooks.bookIsbn).outerjoin(
        GroupBooks, GroupBooks.groupId == Groups.id
    ).join(
        GroupMembers, GroupMembers.groupId == Groups.id
    ).filter(
        Groups.id == groupId,
    ).all()

    group_obj, _ = groups[0]

    book_isbns = [isbn for _, isbn in groups if isbn]

    book_images = []
    for isbn in book_isbns:
        book_info = db.query(Books).filter(Books.isbn == isbn).first()
        if book_info and book_info.bookImage:
            book_images.append(book_info.bookImage)

    user = db.query(Users).filter(
        Users.userName == group_obj.groupLeaderName
    ).first()

    if group_obj.openOrClose == 1:
        return [
            {   "id": group_obj.id,
                "LeaderName": user.name,
                "groupImage": group_obj.groupImage,
                "groupName": group_obj.groupName,
                "groupBackground": group_obj.groupBackground,
                "groupExpl": group_obj.groupExpl,
                "groupGenre": group_obj.groupGenre,
                "memberLimits": group_obj.memberLimits,
                "memberCounts": group_obj.memberCounts,
                "genderAverage": group_obj.genderAverage,
                "ageAverage": group_obj.ageAverage,
                "bookIsbn": book_isbns,
                "bookImage": book_images
            }
        ]
    else:    
        return [
            {   "id": group_obj.id,
                "LeaderName": user.name,
                "groupImage": group_obj.groupImage,
                "groupBackground": group_obj.groupBackground,
                "groupName": group_obj.groupName,
                "groupExpl": group_obj.groupExpl,
                "groupGenre": group_obj.groupGenre,
                "memberLimits": group_obj.memberLimits,
                "memberCounts": group_obj.memberCounts,
                "genderAverage": group_obj.genderAverage,
                "ageAverage": group_obj.ageAverage,
                "bookIsbn": book_isbns,
                "bookImage": book_images
            }
        ]

# 내 그룹 정보
@router.get("/myGroupInfo/{groupId}")
async def mygroup_info(
    groupId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    groups = db.query(Groups, GroupBooks.bookIsbn).outerjoin(
        GroupBooks, GroupBooks.groupId == Groups.id
    ).join(
        GroupMembers, GroupMembers.groupId == Groups.id
    ).filter(
        Groups.id == groupId,
        GroupMembers.userName == current_user.userName
    ).all()

    if not groups:
        raise HTTPException(403, "가입되지 않은 그룹입니다.")

    group_obj, _ = groups[0]

    book_isbns = [isbn for _, isbn in groups if isbn]

    book_images = []
    for isbn in book_isbns:
        book_info = db.query(Books).filter(Books.isbn == isbn).first()
        if book_info and book_info.bookImage:
            book_images.append(book_info.bookImage)

    recent = db.query(GroupPosts).filter(
        GroupPosts.groupId == groupId,
    ).order_by(desc(GroupPosts.createAt)).first()

    user = db.query(Users).filter(
        Users.userName == current_user.userName
    ).first()

    resp = {
        "id": group_obj.id,
        "groupImage":   group_obj.groupImage,
        "groupBackground": group_obj.groupBackground,
        "groupName":    group_obj.groupName,
        "groupGenre":   group_obj.groupGenre,
        "memberCounts": group_obj.memberCounts,
        "bookIsbns":    book_isbns,
        "bookImage": book_images
    }

    if recent:
        resp.update({
            "name":     user.name,
            "profileImage": recent.profileImage,
            "postName":     recent.postName,
            "postContent":  recent.postContent,
        })

    return resp


# 그룹 리더
@router.get("/isLeader/{groupId}")
async def is_leader(
    groupId: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    leader = db.query(Groups).filter(
        Groups.id == groupId,
        Groups.groupLeaderName == current_user.userName
    ).first()

    result = False

    if leader:
        result = True
    
    return result

# 그룹 프로필 사진
@router.post("/image")
async def image(
    file: UploadFile = File(...),
    current_user: Users = Depends(get_current_user)
):
    try:
        print(">> 사용자:", current_user.userName)
        print(">> 파일 이름:", file.filename)

        # 업로드 폴더 생성
        os.makedirs("static/uploads", exist_ok=True)

        # 파일 이름 안전하게 정리
        original_filename = os.path.basename(file.filename).replace(" ", "_")
        filename = f"{current_user.userName}_{uuid.uuid4().hex}_{original_filename}"
        save_path = os.path.join("static/uploads", filename)

        print(">> 저장 경로:", save_path)

        # 파일 저장
        with open(save_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        print(">> 저장 완료!")
        return {"path": save_path}

    except Exception as e:
        import traceback
        traceback.print_exc()  # 콘솔에 에러 로그 전체 출력
        raise HTTPException(status_code=500, detail=f"이미지 저장 중 오류: {str(e)}")