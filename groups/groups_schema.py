from pydantic import BaseModel

class GroupCreate(BaseModel):
    groupImage: str
    groupBackground: str
    groupName: str
    groupExpl: str
    groupGenre: str
    openOrClose: int
    password: int
    memberLimits: int
    memberCounts: int


class GroupResponse(BaseModel):
    id: int
    groupName: str
    groupExpl: str
    groupGenre: str
    openOrClose: int
    password: int
    memberLimits: int
    genderAverage: float
    ageAverage: float


class GroupUpdate(BaseModel):
    groupImage: str
    groupBackground: str
    groupName: str
    groupExpl: str
    groupGenre: str
    openOrClose: int
    password: int
    memberLimits: int

class GroupJoin(BaseModel):
    password: int
