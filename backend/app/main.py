from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.customer import router as customer_router
from app.api.user import router as user_router
from app.api.transaction import router as transaction_router
from app.api.shop import router as shop_router


app = FastAPI(
    title="CrediMend API",
    description="Backend API for CrediMend",
    version="1.0.0"
)


app.include_router(auth_router)
app.include_router(customer_router)
app.include_router(user_router)
app.include_router(transaction_router)
app.include_router(shop_router)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "CrediMend API"
    }
