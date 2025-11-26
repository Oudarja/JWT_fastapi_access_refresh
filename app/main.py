from fastapi import FastAPI
from app.routers import users_router
from app.database.db import Base, engine


Base.metadata.create_all(bind=engine)
app=FastAPI()
app.include_router(users_router.router, tags=["users"])
