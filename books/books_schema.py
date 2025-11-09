from pydantic import BaseModel

class EndReadPayload(BaseModel):
    isbn13:      str
    stars:   int
    oneLine: str

class EndRecordPayload(BaseModel):
    isbn13:      str
    readingTime: int
    progress:    int