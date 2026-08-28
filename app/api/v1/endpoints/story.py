from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime, timedelta, timezone
from typing import Optional
import json
import time

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional
from app.models.user import User
from app.models.social import Story
from app.schemas.social import CreateStoryRequest

router = APIRouter()

def format_story(story: Story, user: Optional[User] = None) -> dict:
    return {
        "storyId": story.id,
        "newsFeedId": story.id,
        "userId": story.userId,
        "userName": user.userName if user else "user",
        "firstName": user.firstName if user else "",
        "lastName": user.lastName if user else "",
        "profilePicture": user.profilePictureURL if user else "",
        "storyText": story.storyText or "",
        "imagesURLS": story.imagesURLS or "",
        "videosURLS": story.videosURLS or "",
        "address": story.address or "",
        "city": story.city or "",
        "latitude": story.latitude or 0.0,
        "longitude": story.longitude or 0.0,
        "statusId": story.statusId,
        "createdDateTime": story.createdDateTime.isoformat() if story.createdDateTime else ""
    }

@router.post("/story/create")
@router.post("/create")
async def create_story(
    payload: CreateStoryRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    user_id = int(payload.userId) if payload.userId else (current_user.id if current_user else 1)
    
    expires_at = datetime.now(timezone.utc) + timedelta(hours=24)
    story = Story(
        userId=user_id,
        storyText=payload.storyText,
        imagesURLS=json.dumps(payload.imagesURLS) if isinstance(payload.imagesURLS, list) else str(payload.imagesURLS or ""),
        videosURLS=json.dumps(payload.videosURLS) if isinstance(payload.videosURLS, list) else str(payload.videosURLS or ""),
        address=payload.address,
        city=payload.city,
        latitude=payload.latitude,
        longitude=payload.longitude,
        expiresAt=expires_at
    )
    db.add(story)
    await db.commit()
    await db.refresh(story)
    
    story.newsFeedId = story.id
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"id": story.id}, message="Story published successfully", exec_time=exec_time)

@router.delete("/story/delete")
@router.post("/story/delete")
async def delete_story(storyId: Optional[int] = Query(None), payload: dict = None, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    s_id = storyId or (payload.get("storyId") if payload else None)
    if not s_id:
        return error_response("storyId is required", code=400)
        
    stmt = select(Story).where(Story.id == int(s_id), Story.isDeleted == False)
    res = await db.execute(stmt)
    story = res.scalar_one_or_none()
    if not story:
        return error_response("Story not found", code=404)
        
    story.isDeleted = True
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"deleted": True}, message="Story deleted", exec_time=exec_time)

@router.get("/story/getStoriesByUserId")
@router.post("/story/getStoriesByUserId")
async def get_stories_by_user_id(userId: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    u_id = userId or 1
    stmt = select(Story).where(Story.userId == int(u_id), Story.isDeleted == False).order_by(Story.id.desc())
    res = await db.execute(stmt)
    stories = res.scalars().all()
    
    u_stmt = select(User).where(User.id == int(u_id))
    u_res = await db.execute(u_stmt)
    user = u_res.scalar_one_or_none()
    
    results = [format_story(s, user) for s in stories]
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={
            "totalItems": len(results),
            "storiesList": results,
            "totalPages": 1,
            "currentPage": 1
        },
        message="User stories loaded",
        exec_time=exec_time
    )
