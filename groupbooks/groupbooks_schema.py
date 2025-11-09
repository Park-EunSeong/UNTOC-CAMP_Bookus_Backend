from pydantic import BaseModel, ConfigDict

class GroupBookCreate(BaseModel):
    groupId:   int
    bookIsbn:  str

    model_config = ConfigDict(
        from_attributes=True
    )


class GroupBookDelete(BaseModel):
    groupId:  int
    bookIsbn: str

    model_config = ConfigDict(
        from_attributes=True
    )