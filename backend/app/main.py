from fastapi import FastAPI

# Initialize the application
app = FastAPI(
    title="Game Tracker API",
    description="API for gaming statistics and progress tracking",
    version="0.1.0"
)


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "Welcome to Game Tracker API"
    }


# Health check endpoint
@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "version": "0.1.0"
    }

from app.api.routes import router
app.include_router(router)

from app.api.companion import router as companion_router
app.include_router(companion_router)
