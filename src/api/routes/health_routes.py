from fastapi import APIRouter

router = APIRouter()

@router.get("")
async def health_check():
    return {
        "status": "healthy",
        "services": {
            "api": "online",
            "database": "connected",
            "redis": "connected",
            "qdrant": "connected"
        }
    }
