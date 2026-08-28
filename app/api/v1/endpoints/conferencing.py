import time
import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel

from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional
from app.models.user import User

router = APIRouter(prefix="/conferencing")

class CreateMeetingRequest(BaseModel):
    title: str
    provider: str = "WebRTC"  # "Zoom", "GoogleMeet", "WebRTC"
    scheduled_time: Optional[str] = "Now"
    duration_minutes: Optional[int] = 60
    host_name: Optional[str] = "Sensei Master"
    is_public: Optional[bool] = False

class ChatMessagePayload(BaseModel):
    room_id: str
    sender_name: str
    message: str
    sender_role: Optional[str] = "Student"

ROOM_STORE = {
    "live-bjj-masterclass-904": {
        "roomId": "live-bjj-masterclass-904",
        "title": "🥋 BJJ Guard Retention & Inversions Masterclass",
        "instructor": "Master Rodrigo Silva",
        "provider": "Zoom & WebRTC Hybrid",
        "status": "LIVE",
        "liveStreamUrl": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
        "zoomMeetingId": "982-411-0982",
        "zoomPasscode": "OSS2026",
        "googleMeetUrl": "https://meet.google.com/dojo-oss-live",
        "activeParticipants": 42,
        "chatMessages": [
            {"id": "1", "sender": "Sensei Rodrigo", "role": "Instructor", "text": "Welcome everyone! Warm up your hips before we begin guard drills.", "time": "18:00"},
            {"id": "2", "sender": "Alex Rivera", "role": "Student", "text": "Oss Sensei! Audio and 1080p video are crisp.", "time": "18:02"},
            {"id": "3", "sender": "Carlos M.", "role": "Student", "text": "Can we review the berimbolo counter later?", "time": "18:04"}
        ]
    }
}

@router.post("/rooms/create")
async def create_conferencing_room(payload: CreateMeetingRequest):
    room_id = f"dojo-live-{uuid.uuid4().hex[:8]}"
    
    room_data = {
        "roomId": room_id,
        "title": payload.title,
        "instructor": payload.host_name,
        "provider": payload.provider,
        "status": "LIVE" if payload.scheduled_time == "Now" else "SCHEDULED",
        "liveStreamUrl": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
        "zoomMeetingId": f"{uuid.uuid4().int % 1000000000:09d}",
        "zoomPasscode": "DOJO2026",
        "googleMeetUrl": f"https://meet.google.com/{room_id}",
        "activeParticipants": 1,
        "chatMessages": [
            {"id": "1", "sender": payload.host_name, "role": "Instructor", "text": f"Welcome to {payload.title}! Class is starting soon.", "time": "Now"}
        ]
    }
    ROOM_STORE[room_id] = room_data
    return success_response(data=room_data, message="Conferencing room created successfully")

@router.get("/rooms/{room_id}")
async def get_room_details(room_id: str):
    if room_id in ROOM_STORE:
        return success_response(data=ROOM_STORE[room_id], message="Room loaded")
    
    # Fallback dynamic mock room
    room_data = {
        "roomId": room_id,
        "title": "🥋 Live Dojo Masterclass Stream",
        "instructor": "Sensei Master",
        "provider": "WebRTC Live",
        "status": "LIVE",
        "liveStreamUrl": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
        "zoomMeetingId": "872-911-3321",
        "zoomPasscode": "OSS2026",
        "googleMeetUrl": f"https://meet.google.com/{room_id}",
        "activeParticipants": 28,
        "chatMessages": [
            {"id": "1", "sender": "Sensei", "role": "Instructor", "text": "Welcome to live seminar! Ask any questions in the chat.", "time": "18:00"}
        ]
    }
    return success_response(data=room_data, message="Room loaded")

@router.post("/rooms/chat")
async def send_room_chat(payload: ChatMessagePayload):
    room = ROOM_STORE.get(payload.room_id)
    new_msg = {
        "id": str(uuid.uuid4().hex[:6]),
        "sender": payload.sender_name,
        "role": payload.sender_role or "Student",
        "text": payload.message,
        "time": time.strftime("%H:%M")
    }
    if room:
        room["chatMessages"].append(new_msg)
    return success_response(data=new_msg, message="Message sent")
