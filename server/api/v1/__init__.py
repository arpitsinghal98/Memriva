"""Combine the version-one API routes."""

from fastapi import APIRouter

from api.v1.account import router as account_router

router = APIRouter()
router.include_router(account_router)

__all__ = ["router"]
