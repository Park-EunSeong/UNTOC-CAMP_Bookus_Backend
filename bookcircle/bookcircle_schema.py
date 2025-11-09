from pydantic import BaseModel

class BookCircleCreate(BaseModel):
    circleName: str
    circleIntro: str
    starting: int
    memberCounts: int