import time
from typing import Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional, get_current_user
from app.models.user import User
from app.models.classes import AttendanceRecord
from app.schemas.belts import QrCheckInRequest

router = APIRouter(prefix="/attendance")

@router.get("/qr-token")
async def get_qr_token(
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1
    user_name = f"{current_user.first_name} {current_user.last_name}" if current_user else "Martial Arts Student"
    token_str = f"MARTIAL_APP_USER_{user_id}_TS_{int(time.time())}"
    return success_response(
        data={
            "token": token_str,
            "userId": user_id,
            "userName": user_name,
            "qrCodeUrl": f"https://api.qrserver.com/v1/create-qr-code/?size=240x240&data={token_str}&color=0f172a",
            "expiresInSeconds": 300
        },
        message="Dynamic QR check-in token generated"
    )


@router.post("/scan-qr")
async def scan_qr(
    payload: QrCheckInRequest,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    # Parse token
    parts = payload.qr_token.split("_")
    user_id = 1
    if len(parts) >= 4 and parts[3].isdigit():
        user_id = int(parts[3])

    # Check user
    user_res = await db.execute(select(User).where(User.id == user_id))
    student = user_res.scalar_one_or_none()
    if not student:
        return error_response(message="Invalid student QR pass", code=status.HTTP_404_NOT_FOUND)

    # Log attendance
    record = AttendanceRecord(
        user_id=student.id,
        branch_id=payload.branch_id or 1,
        method="QR_SCAN",
        verified_by=current_user.id if current_user else 1
    )
    db.add(record)
    await db.commit()

    # Get total count
    cnt_q = await db.execute(
        select(func.count(AttendanceRecord.id)).where(AttendanceRecord.user_id == student.id)
    )
    total_attendance = cnt_q.scalar() or 1

    return success_response(
        data={
            "studentId": student.id,
            "studentName": f"{student.firstName} {student.lastName}",
            "email": student.emailAddress,
            "totalAttendance": total_attendance,
            "branchId": payload.branch_id,
            "checkInTime": record.check_in_time.strftime("%Y-%m-%d %H:%M:%S")
        },
        message=f"Check-In Verified for {student.firstName} {student.lastName}!"
    )


@router.get("/history")
async def attendance_history(
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1
    query = select(AttendanceRecord).where(
        AttendanceRecord.user_id == user_id
    ).order_by(AttendanceRecord.check_in_time.desc()).limit(20)

    result = await db.execute(query)
    records = result.scalars().all()

    history = [
        {
            "id": r.id,
            "checkInTime": r.check_in_time.strftime("%b %d, %Y @ %I:%M %p"),
            "method": r.method,
            "branchId": r.branch_id
        }
        for r in records
    ]
    return success_response(data={"history": history, "total": len(history)}, message="Attendance history loaded")
