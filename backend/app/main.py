from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from tortoise.contrib.fastapi import register_tortoise

from app.api.router import api_router
from app.core.config import settings
from app.db.session import TORTOISE_ORM

app = FastAPI(title="DQ Lab")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/v2")

register_tortoise(app, config=TORTOISE_ORM, add_exception_handlers=True)
