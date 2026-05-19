import logging
import sys
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Ensure package imports work when executing `python src/main.py` from the repo root.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.core.config.settings import settings
from src.core.logging.logger import setup_logging
from src.infrastructure.database.prisma_client import connect_db, disconnect_db
from src.infrastructure.cache.redis_client import redis_client
from src.infrastructure.vectorstore.qdrant_client import qdrant_wrapper
from src.api.routes import health_routes, goal_routes, session_routes, workflow_routes, report_routes
from src.workers.worker import background_worker

# Initialize logging
setup_logging()
logger = logging.getLogger("autonomous_platform")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Modern lifespan context manager to coordinate platform service startup and shutdown."""
    logger.info("🚀 Starting up Autonomous AI Platform services...")

    # 1. Connect to PostgreSQL via Prisma
    await connect_db()

    # 2. Connect to Redis Cache
    await redis_client.connect()

    # 3. Connect to Qdrant Vector Store
    try:
        await qdrant_wrapper.connect()
    except Exception as e:
        logger.error(f"⚠️ Vector Store (Qdrant) connection failed at startup: {e}. Semantic memory features may be disabled.")

    # 4. Boot up Background Worker Polling Loop
    background_worker.start()

    logger.info("⚡ Platform services initialized successfully. Ready for agent execution.")
    yield

    logger.info("🛑 Shutting down Autonomous AI Platform services...")

    # Terminate Background Worker Polling Loop
    background_worker.stop()

    # Safe disconnections
    await disconnect_db()
    await redis_client.disconnect()
    await qdrant_wrapper.disconnect()
    logger.info("✅ Platform services shutdown completed.")


app = FastAPI(
    title=settings.APP_NAME,
    description="A multi-agent autonomous workflow orchestration platform.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS configuration for client/web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(health_routes.router, prefix="/api/health", tags=["Health"])
app.include_router(goal_routes.router, prefix="/api/goals", tags=["Goals"])
app.include_router(session_routes.router, prefix="/api/sessions", tags=["Sessions"])
app.include_router(workflow_routes.router, prefix="/api/workflows", tags=["Workflows"])
app.include_router(report_routes.router, prefix="/api/reports", tags=["Reports"])

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global catch-all exception handler to return clean JSON errors rather than stack traces."""
    logger.error(f"Unhandled Exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred."}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
