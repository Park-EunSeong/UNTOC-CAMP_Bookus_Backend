from pydantic import BaseModel
from datetime import date

class ReadingPageCreate(BaseModel):
    pages: int
    
class ReadingPageOut(BaseModel):
    date: date
    pages: int
    
    model_config = {
        "from_attributes": True
    }