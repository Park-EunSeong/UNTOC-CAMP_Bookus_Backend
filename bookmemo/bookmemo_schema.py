from pydantic import BaseModel, ConfigDict


class BookMemoCreate(BaseModel):
    bookIsbn: str
    textType: int
    content: str
    openRange: int
    contentPage: int

    model_config = ConfigDict(
        from_attributes=True
    )

class BookMemoUpdate(BaseModel):
    memoid: int
    textType: int
    content: str
    openRange: int
    contentPage: int

    model_config = ConfigDict(
        from_attributes=True
    )

class BookMemoMark(BaseModel):
    memoid:    int      # 수정할 메모의 ID
    bookIsbn:  str      # 메모가 속한 책의 ISBN
    favorite:  int      # 0 또는 1

    model_config = ConfigDict(
        from_attributes=True
    )