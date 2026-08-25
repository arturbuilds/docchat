from fastapi import FastAPI
from app.core.config import settings
from app.api.v1.router import api_router

app = FastAPI(title='DocChat')

app.include_router(api_router, prefix='/api/v1')