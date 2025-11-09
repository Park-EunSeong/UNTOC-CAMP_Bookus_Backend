from pydantic import BaseModel, EmailStr
from typing import Literal, Optional

class UserCreate(BaseModel):
    userName: str
    name: str
    profileImage: str
    age: int
    gender: Literal["male", "female", "other"]
    password: str
    email: EmailStr
    verify: str

class EmailRequest(BaseModel):
    email: EmailStr

class EmailVerify(BaseModel):
    email: EmailStr
    code: str
    
class Token(BaseModel):
    accessToken: str
    tokenType: str
    userName: str
    
class UserUpdate(BaseModel):
    name: str
    profileImage: str
    age: int
    gender: Literal["male", "female", "other"]
    password: Optional[str] = None
    currentPassword: Optional[str] = None  # 기존 비밀번호 확인용
    isPublic: Optional[bool] = None
    
class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetComplete(BaseModel):
    email: EmailStr
    code: str
    newPassword: str
    
class FindIdRequest(BaseModel):
    email: EmailStr

class FindIdVerify(BaseModel):
    email: EmailStr
    code: str