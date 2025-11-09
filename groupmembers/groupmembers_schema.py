from pydantic import BaseModel

class GroupJoin(BaseModel):
    groupId: int
    userName: str
    password: int
    