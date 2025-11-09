from sqlalchemy.orm import Session
from models import ReadingPages
from datetime import datetime
from zoneinfo import ZoneInfo

def update_reading_log(db: Session, user_name: str, pages: int):
    today = datetime.now(ZoneInfo("Asia/Seoul")).date()
    log = db.query(ReadingPages).filter_by(userName=user_name, date=today).first()
    
    if log:
        log.pages += pages
    else:
        log = ReadingPages(userName=user_name, date=today, pages=pages)
        db.add(log)
        
    db.commit()
    db.refresh(log)
    return log

def get_reading_logs(db: Session, user_name: str):
    logs = db.query(ReadingPages)\
             .filter(ReadingPages.userName == user_name)\
             .order_by(ReadingPages.date)\
             .all()
    return logs