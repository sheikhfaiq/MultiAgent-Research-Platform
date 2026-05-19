import logging

logger = logging.getLogger("autonomous_platform.transaction")

class TransactionManager:
    async def __aenter__(self):
        logger.debug("Beginning transaction")
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        if exc_type:
            logger.warning("Transaction rollback due to exception")
        else:
            logger.debug("Transaction committed")

transaction_manager = TransactionManager()
