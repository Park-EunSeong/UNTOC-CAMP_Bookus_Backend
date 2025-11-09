from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from users.users_router import router as users_router
from groups.groups_router import router as groups_router
from books.books_router import router as books_router
from favoritegroups.favoritegroups_router import router as favoritegroups_router
from bookmemo.bookmemo_router import router as bookmemo_router
from groupmembers.groupmembers_router import router as groupmembers_router
from groupbooks.groupbooks_router import router as groupbooks_router
from groupposts.groupposts_router import router as groupposts_router
from readingpages.readingpages_router import router as readingpages_router
from bookcircle.bookcircle_router import router as bookcircle_router
from bookcirclemember.bookcirclemember_router import router as bookcirclemember_router
from bookcirclebooks.bookcirclebooks_router import router as bookcirclebooks_router
from bookcirclelogs.bookcirclelogs_router import router as bookcirclelogs_router
from comments.comments_router import router as comments_router
from notifications.notifications_router import router as notifications_router
from hearts.hearts_router import router as hearts_router
from database import Base, engine
from fastapi.staticfiles import StaticFiles


ALGORITHM = "HS256"

app = FastAPI()

# CORS 허용 설정
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 테이블 생성
Base.metadata.create_all(bind=engine)

# 라우터 등록
app.include_router(users_router, tags=["users"])
app.include_router(groups_router, tags=["groups"])
app.include_router(books_router, tags=["books"])
app.include_router(favoritegroups_router, tags=["favoritegroups"])
app.include_router(bookmemo_router, tags=["bookmemo"])
app.include_router(groupmembers_router, tags=["groupmembers"])
app.include_router(groupbooks_router, tags=["groupbooks_router"])
app.include_router(groupposts_router, tags=["groupposts_router"])
app.include_router(readingpages_router, tags=["readingpages_router"])
app.include_router(bookcircle_router, tags=["bookcircle_router"])
app.include_router(bookcirclemember_router, tags=["bookcirclemember_router"])
app.include_router(bookcirclebooks_router, tags=["bookcirclebooks_router"])
app.include_router(bookcirclelogs_router, tags=["bookcirclelogs_router"])
app.include_router(comments_router, tags=["comments_router"])
app.include_router(notifications_router, tags=["notifications_router"])
app.include_router(hearts_router, tags=["hearts_router"])

app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
