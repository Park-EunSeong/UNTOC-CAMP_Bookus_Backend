from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from users.users_crud import get_current_user
from models import Users
from .favoritegroups_crud import toggle_favorite_group, get_favorite_groups_info
from .favoritegroups_schema import FavoriteGroupInfo, ToggleFavoriteResponse

router = APIRouter(prefix="/groups",)

@router.post("/favorite", response_model=ToggleFavoriteResponse)
def post_favorite(
    group_id: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    return toggle_favorite_group(db, current_user.userName, group_id)

@router.get("/favorites", response_model=list[FavoriteGroupInfo])
def get_favorites(
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    return get_favorite_groups_info(db, current_user.userName)
