import requests
import xml.etree.ElementTree as ET
from models import Books, Users
from jose import jwt
from sqlalchemy.orm import Session
from fastapi import HTTPException
import secrets
from datetime import datetime, timezone, timedelta

ALADIN_TTB_KEY = "ttb0725rlxo1937001"
SECRET_KEY = secrets.token_hex(32)
ALGORITHM = "HS256"

def fetch_book_info_from_aladin(isbn13: str):
    url = "https://www.aladin.co.kr/ttb/api/ItemLookUp.aspx"
    params = {
        "ttbkey": ALADIN_TTB_KEY,
        "itemIdType": "ISBN13",
        "ItemId": isbn13,
        "output": "xml",
        "Version": "20131101"
    }

    resp = requests.get(url, params=params)
    if resp.status_code != 200:
        raise HTTPException(status_code=500, detail="알라딘 API 요청 실패")

    root = ET.fromstring(resp.content)
    ns = {"ns": "http://www.aladin.co.kr/ttb/apiguide.aspx"}

    # <item> 요소를 찾고
    item = root.find(".//ns:item", namespaces=ns)
    if item is None:
        return None

    # subInfo 안의 itemPage를 우선 파싱
    page_text = item.findtext("ns:subInfo/ns:itemPage", namespaces=ns)
    if page_text and page_text.isdigit():
        page = int(page_text)
    else:
        # 폴백: 기존 <page> 태그가 있으면 그걸 쓰고, 없으면 0
        raw = item.findtext("ns:page", namespaces=ns, default="0")
        page = int(raw) if raw.isdigit() else 0

    return {
        "bookName":   item.findtext("ns:title",      namespaces=ns, default=""),
        "bookAuthor": item.findtext("ns:author",     namespaces=ns, default=""),
        "bookImage":  item.findtext("ns:cover",      namespaces=ns, default="")\
                           .replace("/coversum/", "/cover500/"),
        "page":       page,
        "isbn":       item.findtext("ns:isbn13",     namespaces=ns, default="")
    }



def create_book_record(db: Session, user_name: str, book_data: dict):
    book = Books(
        userName=user_name,
        bookName=book_data["bookName"],
        bookAuthor=book_data["bookAuthor"],
        bookImage=book_data["bookImage"],
        accessDate = datetime.now(timezone.utc),
        endFlag=0,
        progress=0,
        oneLine="",
        stars=0,
        readingTime=0,
        page=book_data["page"],
        isbn=book_data["isbn"]
    )

    db.add(book)
    db.commit()
    db.refresh(book)

    return book


def serialize_book(b: Books):
    return {
        "id":           b.id,
        "userName":     b.userName,
        "bookName":     b.bookName,
        "bookImage":    b.bookImage,
        "bookAuthor":   b.bookAuthor,
        "accessDate":   b.accessDate.isoformat(),
        "endFlag":      b.endFlag,
        "progress":     b.progress,
        "oneLine":      b.oneLine,
        "stars":        b.stars,
        "readingTime":  b.readingTime,
        "page":         b.page,
        "isbn":         b.isbn
    }