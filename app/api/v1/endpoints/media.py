from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
import aiofiles
import os
import uuid
import time

from app.core.config import settings
from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional
from app.models.user import User

router = APIRouter()

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

@router.post("/user/uploadProfilePicture")
@router.post("/uploadProfilePicture")
@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    userId: Optional[int] = Form(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    ext = os.path.splitext(file.filename)[1] or ".jpg"
    unique_filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    async with aiofiles.open(file_path, 'wb') as out_file:
        content = await file.read()
        await out_file.write(content)
        
    file_url = f"{settings.MEDIA_BASE_URL}/{unique_filename}"
    
    # If userId or authenticated user, update their profile picture
    target_user_id = userId or (current_user.id if current_user else None)
    if target_user_id:
        stmt = select(User).where(User.id == int(target_user_id))
        res = await db.execute(stmt)
        user = res.scalar_one_or_none()
        if user:
            user.profilePictureURL = file_url
            await db.commit()
            
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={
            "url": file_url,
            "filename": unique_filename,
            "originalName": file.filename
        },
        message="File uploaded successfully",
        exec_time=exec_time
    )
