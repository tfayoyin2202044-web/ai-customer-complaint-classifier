from fastapi import FastAPI

from app.routers import ai

app = FastAPI(
    title="AI Customer Complaint Classifier",
    description="An AI-powered API for classifying customer complaints.",
    version="1.0.0",
)

app.include_router(ai.router)


@app.get("/")
def root():
    return {
        "message": "AI Customer Complaint Classifier API is running."
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}