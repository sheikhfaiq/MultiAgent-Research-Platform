import logging
from prisma import Prisma

logger = logging.getLogger("autonomous_platform.database")

# Single global instance of the Prisma Client
db = Prisma(auto_register=True)

async def connect_db():
    """Establish async connection to the PostgreSQL database via Prisma."""
    try:
        if not db.is_connected():
            logger.info("Connecting to PostgreSQL database...")
            await db.connect()
            logger.info("Successfully connected to the database.")
    except Exception as e:
        logger.warning(
            f"Unable to connect to PostgreSQL database during startup: {e}. "
            "The application will continue to run in degraded mode."
        )

async def disconnect_db():
    """Disconnect from the PostgreSQL database."""
    try:
        if db.is_connected():
            logger.info("Disconnecting from PostgreSQL database...")
            await db.disconnect()
            logger.info("Successfully disconnected from the database.")
    except Exception as e:
        logger.warning(f"Error during database disconnection: {e}", exc_info=True)
