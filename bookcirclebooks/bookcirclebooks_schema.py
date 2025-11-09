from pydantic import BaseModel, ConfigDict

class BookCircleBooksCreate(BaseModel):
    groupId:       int    # 그룹 ID (GroupBooks 테이블용)
    bookCircleId:  int    # 북서클 ID (BookCircleBooks 테이블용)
    bookIsbn:      str    # 책 ISBN

    model_config = ConfigDict(from_attributes=True)