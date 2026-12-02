"""Combine all version-one API routes."""

from fastapi import APIRouter

from api.v1.account import router as account_router
from api.v1.recordings import router as recordings_router

router = APIRouter()
router.include_router(account_router)
router.include_router(recordings_router)
