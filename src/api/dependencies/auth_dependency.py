from fastapi import Header, HTTPException, status
from typing import Optional

async def get_api_key(x_api_key: Optional[str] = Header(None)) -> str:
    if not x_api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing API key header")
    return x_api_key
