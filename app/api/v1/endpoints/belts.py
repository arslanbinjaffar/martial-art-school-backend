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
from app.models.belts import StudentBeltHistory
from app.schemas.belts import PromoteStudentRequest

router = APIRouter(prefix="/belts")

@router.get("/my-progress")
async def get_my_progress(
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1

    # Get latest belt history
    res = await db.execute(
        select(StudentBeltHistory).where(
            StudentBeltHistory.user_id == user_id
        ).order_by(StudentBeltHistory.awarded_date.desc())
    )
    latest_belt = res.scalars().first()

    # Get attendance count
    cnt_q = await db.execute(
        select(func.count(AttendanceRecord.id)).where(AttendanceRecord.user_id == user_id)
    )
    attended = cnt_q.scalar() or 18

    current_rank = latest_belt.belt_rank if latest_belt else "Blue Belt"
    stripes = latest_belt.stripes if latest_belt else 2
    discipline = latest_belt.discipline if latest_belt else "Brazilian Jiu-Jitsu"
    required_classes = 30
    eligible = attended >= required_classes

    return success_response(
        data={
            "discipline": discipline,
            "currentBelt": current_rank,
            "stripes": stripes,
            "totalClassesAttended": attended,
            "requiredClassesForExam": required_classes,
            "examEligible": eligible,
            "nextBelt": "Purple Belt" if current_rank == "Blue Belt" else "Black Belt",
            "certificateNo": latest_belt.certificate_no if latest_belt else "CERT-BJJ-2026-904",
            "awardedBy": latest_belt.awarded_by if latest_belt else "Grandmaster Rodrigo Silva",
            "curriculumLevels": [
                {"rank": "White Belt", "stripes": 4, "completed": True},
                {"rank": "Blue Belt", "stripes": stripes, "completed": False, "current": True},
                {"rank": "Purple Belt", "stripes": 0, "completed": False},
                {"rank": "Brown Belt", "stripes": 0, "completed": False},
                {"rank": "Black Belt", "stripes": 0, "completed": False},
            ]
        },
        message="Belt progression loaded"
    )


@router.post("/promote-student")
async def promote_student(
    payload: PromoteStudentRequest,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    master_name = f"{current_user.first_name} {current_user.last_name}" if current_user else "Grandmaster Rodrigo Silva"
    new_record = StudentBeltHistory(
        user_id=payload.user_id,
        discipline=payload.discipline,
        belt_rank=payload.new_belt,
        stripes=payload.stripes or 0,
        awarded_by=master_name,
        certificate_no=payload.certificate_no or f"CERT-{payload.discipline[:3].upper()}-{payload.user_id}-2026",
        notes=payload.notes or "Promotion examination passed with excellence"
    )
    db.add(new_record)
    await db.commit()

    return success_response(
        data={
            "userId": payload.user_id,
            "newBelt": payload.new_belt,
            "stripes": payload.stripes,
            "certificateNo": new_record.certificate_no
        },
        message=f"Student promoted to {payload.new_belt} successfully!"
    )
