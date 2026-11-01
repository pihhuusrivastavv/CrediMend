from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.customer import router as customer_router
from app.api.user import router as user_router
from app.api.transaction import router as transaction_router
from app.api.shop import router as shop_router
from app.api.whatsapp import router as whatsapp_router

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="CrediMend API",
    description="Backend API for CrediMend",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(customer_router)
app.include_router(user_router)
app.include_router(transaction_router)
app.include_router(shop_router)
app.include_router(whatsapp_router)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "CrediMend API"
    }


