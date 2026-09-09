from fastapi import FastAPI

app = FastAPI(
    title="CrediMend API",
    description="Backend API for CrediMend",
    version="1.0.0"
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "CrediMend API"
    }