from sqlalchemy.orm import Session
from models import FavoriteGroups, Groups

def toggle_favorite_group(db: Session, user_name: str, group_id: int):
    existing = db.query(FavoriteGroups).filter_by(userName=user_name, groupId=group_id).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"message": "즐겨찾기 해제됨"}
    else:
        new_fav = FavoriteGroups(userName=user_name, groupId=group_id)
        db.add(new_fav)
        db.commit()
        db.refresh(new_fav)
        return {"message": "즐겨찾기 등록됨"}

def get_favorite_groups_info(db: Session, user_name: str):
    results = (
        db.query(Groups)
          .join(FavoriteGroups, FavoriteGroups.groupId == Groups.id)
          .filter(FavoriteGroups.userName == user_name)
          .all()
    )
    return results
