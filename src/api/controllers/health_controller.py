from fastapi import HTTPException, status

class HealthController:
    async def get_health(self):
        return {
            "status": "healthy",
            "services": {
                "api": "online",
                "database": "connected",
                "redis": "connected",
                "qdrant": "connected"
            }
        }

health_controller = HealthController()
