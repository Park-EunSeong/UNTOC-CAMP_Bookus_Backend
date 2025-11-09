from sqlalchemy.orm import Session
from models import Users
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from database import get_db
from jose import jwt, JWTError
from typing import Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
import os
from PIL import Image, ImageDraw, ImageFont
import uuid

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24
SECRET_KEY = "BOOGIEONANDON"
ALGORITHM = "HS256"

#비밀번호 해싱
def hashPassword(password):
    return pwd_context.hash(password)



#사용자생성
def createUser(db: Session, userName: str, name: str, profileImage: str, age: int, gender: str, password: str, email: str, isPublic: bool = True): 
  
    hashed_password = hashPassword(password)
    
    new_user = Users(
        userName = userName,
        name = name,
        profileImage = profileImage,
        age = age,
        gender = gender,
        password = hashed_password,
        email = email,
        isPublic = isPublic
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user




#사진생성
def generate_image_with_code(code): 
    # 원본 이미지 로드
    img = Image.open("users/verifycode.png").convert("RGBA")

    # 이미지에 글씨 추가
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype("users/arialbd.ttf", 80)

    # 좌표: 흰 박스 중앙 (실험으로 값 조정 가능)
    draw.text((1760, 719), code, fill="black", font=font)

    # 저장
    output_path = f"users/verifycode_{uuid.uuid4().hex}.png"
    img.save(output_path)
    return output_path



#이메일 전송
def emailSend(email, code):
    content = f"""
    <html>
    <body>
        <p>안녕하세요, BookUs 인증코드 메일입니다.</p>
        <p>아래 이미지를 확인하여 인증번호를 입력해주세요.</p>
        <img src="cid:auth_image" style="width:100%;" />
        <p>BookUs 팀 드림</p>
    </body>
    </html>
    """

    #이메일 기본 설정
    msg = MIMEMultipart("related")  # multipart로 변경
    msg["Subject"] = "[BookUs] 이메일 인증번호"
    msg["From"] = "2025bookus@gmail.com"
    msg["To"] = email

    #HTML 본문 추가
    msg.attach(MIMEText(content, "html"))

    #이미지 첨부
    image_path = generate_image_with_code(code)
    
    try:
        with open(image_path, "rb") as img:
            mime_img = MIMEImage(img.read())
            mime_img.add_header("Content-ID", "<auth_image>")  # cid 이름 지정
            msg.attach(mime_img)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="이미지 파일이 존재하지 않습니다.")

    #이메일 전송
    try:
        with smtplib.SMTP('smtp.gmail.com', 587) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.login("2025bookus@gmail.com", "xnss twpk vlvf htcj")  # 앱 비밀번호
            smtp.sendmail(msg["From"], [msg["To"]], msg.as_string())
    except Exception as e:
        print(f"[EMAIL ERROR] {e}")
        raise HTTPException(status_code=400, detail="이메일 전송에 실패하였습니다. 정상적인 이메일인지 확인해주세요.")
    
    finally:
        if os.path.exists(image_path):
            os.remove(image_path)
    



#사용자 객체 가져오기
def get_user(db: Session, userName: str): 
    return db.query(Users).filter(Users.userName == userName).first()


#현재사용자 불러오기
def get_current_user(token: str, db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        user = db.query(Users).filter(Users.userName == username).first()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

def update_user(db: Session, user: Users, update_data: dict):
    # 비밀번호 변경 요청이 있을 경우
    if update_data.get("password"):
        current_password = update_data.get("currentPassword")

        if not current_password or not pwd_context.verify(current_password, user.password):
            raise HTTPException(status_code=400, detail="현재 비밀번호가 일치하지 않습니다.")

        # 새로운 비밀번호로 변경
        update_data["password"] = hashPassword(update_data["password"])
    
    # currentPassword는 DB에 저장할 필요 없으니 제거
    update_data.pop("currentPassword", None)

    # 나머지 정보 업데이트
    for key, value in update_data.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)
    return user
