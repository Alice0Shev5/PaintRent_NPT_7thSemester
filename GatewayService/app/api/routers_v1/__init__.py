from fastapi import APIRouter
from . import admin, cart, orders, paintings, users

api_router = APIRouter()


api_router.include_router(users.router)
api_router.include_router(paintings.router)
api_router.include_router(cart.router)
api_router.include_router(orders.router)
api_router.include_router(admin.router)