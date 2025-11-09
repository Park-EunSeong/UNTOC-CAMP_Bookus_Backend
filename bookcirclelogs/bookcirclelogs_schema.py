from pydantic import BaseModel
from datetime import datetime
from typing import List

class StartBookCircleRequest(BaseModel):
    bookCircleId: int
    participants: list[str]  # userName 리스트
    groupId: int

class BookCircleLogOut(BaseModel):
    turn: int
    userName: str
    bookIsbn: str
    timestamp: datetime

    class Config:
        orm_mode = True

class LeaderCheckResponse(BaseModel):
    isLeader: bool
    
class ExchangeResponse(BaseModel):
    logs: List[BookCircleLogOut]
    isLastTurn: bool