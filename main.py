from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database.connection import client, db
from routes.url_routes import (
    router as url_router,
    redirect_router
)

app = FastAPI(title="URL Shortener API")


app.include_router(url_router)
app.include_router(redirect_router)



app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "URL Shortener API is running!"
    }


@app.get("/health/db")
async def database_health():
    await client.admin.command("ping")

    return {
        "database": "connected",
        "database_name": db.name
    }