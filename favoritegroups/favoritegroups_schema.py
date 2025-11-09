from pydantic import BaseModel

class FavoriteGroupInfo(BaseModel):
    id: int
    groupName: str
    groupExpl: str
    groupImage: str | None = None
    groupGenre: str
    memberCounts: int
    
    model_config = {
        "from_attributes": True
    }

class ToggleFavoriteResponse(BaseModel):
    message: str
