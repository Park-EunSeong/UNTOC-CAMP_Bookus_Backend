from pydantic import BaseModel

class NoticeCreate(BaseModel):
    noticeName: str
    noticeContent: str
