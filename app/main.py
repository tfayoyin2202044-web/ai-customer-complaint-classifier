from fastapi import FastAPI
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.routers import ai


app = FastAPI(
    title="AI Customer Complaint Classifier",
    description="An AI-powered API for classifying customer complaints.",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


app.mount(
    "/frontend",
    StaticFiles(directory=FRONTEND_DIR),
    name="frontend",
)


@app.get("/demo", include_in_schema=False)
def complaint_demo():
    return FileResponse(FRONTEND_DIR / "index.html")


app.include_router(ai.router)


@app.get("/")
def root():
    return {
        "message": "AI Customer Complaint Classifier API is running."
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}