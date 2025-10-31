from fastapi import FastAPI
from app.routes import router

app = FastAPI(
    title="Performance Data API",
    version="1.0.0",
    description="Provides portfolio and benchmark data from Supabase."
)

app.include_router(router)
