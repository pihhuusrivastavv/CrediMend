from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.customer import router as customer_router
from app.api.user import router as user_router


app = FastAPI(
    title="CrediMend API",
    description="Backend API for CrediMend",
    version="1.0.0"
)


app.include_router(auth_router)
app.include_router(customer_router)
app.include_router(user_router)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "CrediMend API"
    }
