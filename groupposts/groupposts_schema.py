from pydantic import BaseModel

class PostCreate(BaseModel):
    postName: str
    postContent: str






    