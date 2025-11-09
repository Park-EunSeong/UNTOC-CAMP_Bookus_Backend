from pydantic import BaseModel

class CommentWrite(BaseModel):
    comment: str
