from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
from app.core.database import get_db
from app.core.security import decode_token
from app.models.user import User

security = HTTPBearer(auto_error=False)

async def get_current_user_optional(
    auth: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    if not auth or not auth.credentials:
        return None
    token = auth.credentials
    payload = decode_token(token)
    if not payload or not payload.get("sub"):
        return None
    
    user_id = payload.get("sub")
    try:
        user_id_int = int(user_id)
        stmt = select(User).where(User.id == user_id_int, User.isDeleted == False)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()
    except (ValueError, TypeError):
        return None

async def get_current_user(
    current_user: Optional[User] = Depends(get_current_user_optional)
) -> User:
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials or token expired"
        )
    return current_user
