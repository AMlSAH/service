from fastapi import FastAPI
from app.routers import ads

app = FastAPI(title="Advertisement Service")
app.include_router(ads.router)
