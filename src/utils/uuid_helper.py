import uuid
import logging

logger = logging.getLogger("autonomous_platform.utils.uuid")

class UuidHelper:
    @staticmethod
    def generate() -> str:
        """Generate a random UUIDv4 string."""
        return str(uuid.uuid4())

    @staticmethod
    def is_valid(val: str) -> bool:
        """Validate if a string is a correctly formatted UUID."""
        if not val:
            return False
        try:
            uuid.UUID(val)
            return True
        except ValueError:
            return False

# Global class reference
uuid_helper = UuidHelper()
