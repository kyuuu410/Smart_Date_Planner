import os
from dotenv import load_dotenv
from pathlib import Path

# Load .env from project root (parent of backend directory)
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import courses, culture, directions

app = FastAPI(title="Smart Date Planner API", version="1.0.0")

# CORS Configuration
origins = [
    "http://localhost:5173",  # Vite default port
    "http://127.0.0.1:5173",  # Vite default IP
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(courses.router, prefix="/api/courses", tags=["courses"])
app.include_router(culture.router, prefix="/api/culture", tags=["culture"])
app.include_router(directions.router, prefix="/api/directions", tags=["directions"])

@app.get("/")
def read_root():
    return {"message": "Smart Date Planner API is running"}

