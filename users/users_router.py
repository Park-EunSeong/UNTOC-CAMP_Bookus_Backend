from fastapi import APIRouter, HTTPException, status, Depends, Security, UploadFile, File
from sqlalchemy.orm import Session
from fastapi.security import HTTPBearer, OAuth2PasswordRequestForm
from jose import jwt
from database import get_db
from .users_schema import UserCreate, EmailRequest, EmailVerify, Token, UserUpdate, PasswordResetRequest, PasswordResetComplete, FindIdRequest, FindIdVerify
from .users_crud import createUser, emailSend, pwd_context, get_current_user, update_user, hashPassword
from models import Users, EmailVerifyCode, GroupMembers, Groups, GroupPosts, Comments, BookCircleMember
from datetime import timedelta, datetime
import redis
import random
import secrets
import os
import uuid
import shutil


security = HTTPBearer()

router = APIRouter(
    prefix="/users",
)

ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24
SECRET_KEY = "BOOGIEONANDON"
ALGORITHM = "HS256"


#로그인
@router.post("/login", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):

    user =  db.query(Users).filter(Users.userName == form_data.username).first() #사용자 확인
    if not user or not pwd_context.verify(form_data.password, user.password):
        raise HTTPException(status_code=401, detail="로그인 정보 불일치.")

    data = {
        "sub": user.userName,
        "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    }
    accessToken = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

    return {
        "accessToken": accessToken,
        "tokenType": "bearer",
        "userName": user.userName
    }



#회원가입 
@router.post("/signup")
async def signup(user: UserCreate, db: Session = Depends(get_db)):
    if user.userName == None or user.password == None or user.name == None or user.email == None or user.name == None or user.age == None or user.gender == None:
        raise HTTPException(status_code=400, detail="로그인 정보의 공란을 채워주세요.")
    
    existing_user = db.query(Users).filter(Users.userName == user.userName).first() #아이디 중복확인
    if existing_user:
        raise HTTPException(status_code=400, detail="아이디가 이미 존재합니다.")
    
    if db.query(Users).filter(Users.email == user.email).first():
        raise HTTPException(400, detail="이미 가입된 이메일입니다.")

    
    verify = db.query(EmailVerifyCode).filter_by(email=user.email).first() #인증번호 확인
    if not verify:
        raise HTTPException(400, detail="이메일 인증이 필요합니다.")
    
    if verify.code != user.verify:
        raise HTTPException(400, detail="이메일 인증이 필요합니다.")
    
    
    elapsed = (datetime.utcnow() - verify.created_at).total_seconds() #인증번호 만료시간
    if elapsed > 300:
        raise HTTPException(400, detail="이메일 인증이 필요합니다.")
    
    new_user = createUser(db, user.userName, user.name, user.profileImage, user.age, user.gender, user.password, user.email)
    
    db.delete(verify)
    db.commit()
    
    return new_user



#이메일 전송
@router.post("/email/send")
async def sendVerifyEmail(data: EmailRequest, db: Session = Depends(get_db)):
    if db.query(Users).filter(Users.email == data.email).first(): #이메일 중복확인
        raise HTTPException(status_code=400, detail="이미 가입된 이메일입니다.")
    
    code = str(random.randint(10000, 99999))
    
    existing = db.query(EmailVerifyCode).filter_by(email=data.email).first()
    if existing:
        existing.code = code
        existing.created_at = datetime.utcnow()
    else:
        new_code = EmailVerifyCode(email=data.email, code=code)
        db.add(new_code)
        
    db.commit()
    emailSend(data.email, code)
    
    if existing:
        return {"여부": "인증메일이 재발송되었습니다."}
    else:
        return {"여부": "인증메일이 발송되었습니다."}
    
    
    
#이메일 인증
@router.post("/email/verify")
async def verify_code(data: EmailVerify, db: Session = Depends(get_db)):
    entry = db.query(EmailVerifyCode).filter_by(email=data.email).first()
    if not entry:
        raise HTTPException(status_code=400, detail="인증 요청이 없습니다.")
    
    elapsed = datetime.utcnow() - entry.created_at #인증번호 만료
    if elapsed.total_seconds() > 300:
        raise HTTPException(status_code=400, detail="인증번호가 만료되었습니다.")

    if entry.code != data.code:
        raise HTTPException(status_code=400, detail="인증번호가 일치하지 않습니다.")

    return {"여부": "이메일 인증에 성공했습니다."}

# 내 정보 수정
@router.put("/me")
def update_me(
    user_update: UserUpdate,
    current_user: Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    updated_user = update_user(db, current_user, user_update.dict(exclude_unset=True))
    groups = db.query(GroupMembers).filter(
        GroupMembers.userName == current_user.userName
    ).all()
    for g in groups:
        group = db.query(Groups).filter(
            Groups.id == g.groupId
        ).first()

    for g in groups:
        group = db.query(Groups).filter(
            Groups.id == g.groupId
        ).first()

        if group:
            # 그룹에 속한 모든 멤버를 가져옵니다
            members = db.query(GroupMembers).filter(
                GroupMembers.groupId == group.id
            ).all()

            # 나이와 성별 정보를 초기화
            total_age = 0
            male_count = 0
            female_count = 0
            member_count = len(members)

            # 모든 멤버에 대해 나이와 성별을 합산
            for member in members:
                user = db.query(Users).filter(Users.userName == member.userName).first()

                if user:
                    total_age += user.age
                    if user.gender == "male":
                        male_count += 1
                    elif user.gender == "female":
                        female_count += 1

            # 평균 나이 계산
            if member_count > 0:
                age_average = total_age / member_count
            else:
                age_average = 0

            # 성비 계산
            if member_count > 0:
                gender_average = male_count / member_count
            else:
                gender_average = 0

            # 그룹의 평균 나이와 성비 갱신
            group.ageAverage = age_average
            group.genderAverage = gender_average
            
            db.query(GroupPosts).filter(
                GroupPosts.userName == current_user.userName
            ).update({
                GroupPosts.profileImage: updated_user.profileImage
            }, synchronize_session=False)

            db.query(Comments).filter(
                Comments.userName == current_user.userName
            ).update({
                Comments.profileImage: updated_user.profileImage
            }, synchronize_session=False)

            db.query(BookCircleMember).filter(
                BookCircleMember.userName == current_user.userName
            ).update({
                BookCircleMember.profileImage: updated_user.profileImage
            }, synchronize_session=False)

            # 그룹의 정보 저장
            db.commit()

            return {
                "message": "회원정보가 성공적으로 수정되었습니다.",
                "user": {
                    "userName": updated_user.userName,
                    "name": updated_user.name,
                    "profileImage": updated_user.profileImage,
                    "age": updated_user.age,
                    "gender": updated_user.gender,
                    "email": updated_user.email,
                    "isPublic": updated_user.isPublic
                }
    }


# 다른사람 프로필 보기
@router.get("/profile/{userName}")
def get_user_profile(userName: str, db: Session = Depends(get_db)):
    user = db.query(Users).filter(Users.userName == userName).first()

    if not user:
        raise HTTPException(status_code=404, detail="존재하지 않는 사용자입니다.")

    return {
        "name": user.name,
        "profileImage": user.profileImage,
        "isPublic": user.isPublic  # 프론트에서 참고할 수 있도록 포함 (선택)
    }

# 비밀번호 변경 인증코드 전송
@router.post("/password-reset/request")
def request_password_reset(data: PasswordResetRequest, db: Session = Depends(get_db)):
    user = db.query(Users).filter(Users.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="해당 이메일로 가입된 계정이 없습니다.")
    
    import random
    code = str(random.randint(10000, 99999))

    existing = db.query(EmailVerifyCode).filter_by(email=data.email).first()
    if existing:
        existing.code = code
        existing.created_at = datetime.utcnow()
    else:
        db.add(EmailVerifyCode(email=data.email, code=code))
    
    db.commit()
    from .users_crud import emailSend
    emailSend(data.email, code)

    return {"message": "비밀번호 재설정 인증코드가 전송되었습니다."}


# 비밀번호 변경
@router.post("/password-reset/complete")
def reset_password(data: PasswordResetComplete, db: Session = Depends(get_db)):
    entry = db.query(EmailVerifyCode).filter_by(email=data.email).first()
    if not entry or entry.code != data.code:
        raise HTTPException(status_code=400, detail="유효하지 않은 인증정보입니다.")
    
    if (datetime.utcnow() - entry.created_at).total_seconds() > 300:
        raise HTTPException(status_code=400, detail="인증번호가 만료되었습니다.")
    
    user = db.query(Users).filter_by(email=data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")
    
    user.password = hashPassword(data.newPassword)
    db.delete(entry)
    db.commit()

    return {"message": "비밀번호가 성공적으로 변경되었습니다."}

# 아이디 찾기 요청 (이메일로 인증코드 발송)
@router.post("/find-id/request")
def request_find_id(data: FindIdRequest, db: Session = Depends(get_db)):
    user = db.query(Users).filter(Users.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="해당 이메일로 가입된 계정이 없습니다.")
    
    code = str(random.randint(10000, 99999))

    existing = db.query(EmailVerifyCode).filter_by(email=data.email).first()
    if existing:
        existing.code = code
        existing.created_at = datetime.utcnow()
    else:
        db.add(EmailVerifyCode(email=data.email, code=code))
    
    db.commit()
    emailSend(data.email, code)

    return {"message": "아이디 찾기 인증코드가 이메일로 전송되었습니다."}

# 아이디 찾기 확인 및 반환
@router.post("/find-id/verify")
def verify_find_id(data: FindIdVerify, db: Session = Depends(get_db)):
    entry = db.query(EmailVerifyCode).filter_by(email=data.email).first()
    if not entry or entry.code != data.code:
        raise HTTPException(status_code=400, detail="유효하지 않은 인증정보입니다.")
    
    if (datetime.utcnow() - entry.created_at).total_seconds() > 300:
        raise HTTPException(status_code=400, detail="인증번호가 만료되었습니다.")
    
    user = db.query(Users).filter_by(email=data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="해당 이메일로 가입된 계정이 없습니다.")

    return {"userName": user.userName}

@router.get("/myprofile")
def get_my_profile(current_user: Users = Depends(get_current_user)):
    return {
        "userName": current_user.userName,
        "name": current_user.name,
        "profileImage": current_user.profileImage,
        "age": current_user.age,
        "gender": current_user.gender,
        "email": current_user.email,
        "isPublic": current_user.isPublic
    }

@router.post("/usrImage")
async def usr_image(
    file: UploadFile = File(...)
):
    try:
        print(">> 파일 이름:", file.filename)

        # 업로드 폴더 생성
        os.makedirs("static/uploads", exist_ok=True)

        # 파일 이름 안전하게 정리
        original_filename = os.path.basename(file.filename).replace(" ", "_")
        filename = f"{uuid.uuid4().hex}_{original_filename}"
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

@router.put("/updateImg")
async def update_img(
    file: UploadFile = File(...),
    current_user: Users = Depends(get_current_user),
    db: Session = Depends(get_db)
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
        
        db.query(Users).filter(Users.userName == current_user.userName).update({
            "profileImage": save_path
        }, synchronize_session=False)

        db.query(GroupPosts).filter(GroupPosts.userName == current_user.userName).update({
            "profileImage": save_path
        }, synchronize_session=False)

        db.query(Comments).filter(Comments.userName == current_user.userName).update({
            "profileImage": save_path
        }, synchronize_session=False)
        
        db.query(GroupMembers).filter(GroupMembers.userName == current_user.userName).update({
            "profileImage": save_path
        }, synchronize_session=False)

        db.query(BookCircleMember).filter(BookCircleMember.userName == current_user.userName).update({
            "profileImage": save_path
        }, synchronize_session=False)
        
        db.commit()

        return {"path": save_path}

    except Exception as e:
        import traceback
        traceback.print_exc()  # 콘솔에 에러 로그 전체 출력
        raise HTTPException(status_code=500, detail=f"이미지 저장 중 오류: {str(e)}")

