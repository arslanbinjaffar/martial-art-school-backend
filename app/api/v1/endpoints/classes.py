import random
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional, get_current_user
from app.models.user import User
from app.models.classes import ClassSession, ClassBooking
from app.schemas.classes import ClassSessionCreate, BookClassRequest, CancelBookingRequest

router = APIRouter(prefix="/classes")

@router.get("/list")
async def list_classes(
    discipline: Optional[str] = Query(None),
    branch_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    query = select(ClassSession).where(ClassSession.is_active == True)
    if discipline and discipline != "ALL":
        query = query.where(ClassSession.discipline == discipline)
    if branch_id:
        query = query.where(ClassSession.branch_id == branch_id)
        
    result = await db.execute(query)
    classes = result.scalars().all()

    class_list = []
    for c in classes:
        # Calculate active bookings count
        bookings_count_q = await db.execute(
            select(func.count(ClassBooking.id)).where(
                ClassBooking.class_id == c.id,
                ClassBooking.status == "CONFIRMED"
            )
        )
        enrolled = bookings_count_q.scalar() or 0

        class_list.append({
            "id": c.id,
            "title": c.title,
            "discipline": c.discipline,
            "level": c.level,
            "instructor_name": c.instructor_name,
            "days_of_week": c.days_of_week,
            "start_time": c.start_time,
            "end_time": c.end_time,
            "room_location": c.room_location,
            "max_capacity": c.max_capacity,
            "enrolled_count": enrolled,
            "capacity_text": f"{enrolled} / {c.max_capacity} Enrolled",
            "tag_color": c.tag_color,
            "is_active": c.is_active
        })

    return success_response(data=class_list, message="Classes fetched successfully")


@router.post("/create")
async def create_class(
    payload: ClassSessionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_class = ClassSession(
        title=payload.title,
        discipline=payload.discipline,
        level=payload.level,
        instructor_name=payload.instructor_name,
        days_of_week=payload.days_of_week,
        start_time=payload.start_time,
        end_time=payload.end_time,
        room_location=payload.room_location,
        max_capacity=payload.max_capacity,
        tag_color=payload.tag_color or "#3b82f6",
        branch_id=payload.branch_id,
        school_id=payload.school_id,
        is_active=True
    )
    db.add(new_class)
    await db.commit()
    await db.refresh(new_class)
    return success_response(data={"id": new_class.id, "title": new_class.title}, message="Class created successfully")


@router.post("/book")
async def book_class(
    payload: BookClassRequest,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1

    # Check class
    res = await db.execute(select(ClassSession).where(ClassSession.id == payload.class_id))
    session = res.scalar_one_or_none()
    if not session:
        return error_response(message="Class session not found", code=status.HTTP_404_NOT_FOUND)

    # Check capacity
    count_res = await db.execute(
        select(func.count(ClassBooking.id)).where(
            ClassBooking.class_id == payload.class_id,
            ClassBooking.status == "CONFIRMED"
        )
    )
    enrolled = count_res.scalar() or 0
    if enrolled >= session.max_capacity:
        return error_response(message="Class is fully booked!", code=status.HTTP_400_BAD_REQUEST)

    # Check existing active booking
    existing = await db.execute(
        select(ClassBooking).where(
            ClassBooking.class_id == payload.class_id,
            ClassBooking.user_id == user_id,
            ClassBooking.status == "CONFIRMED"
        )
    )
    existing_booking = existing.scalar_one_or_none()
    if existing_booking:
        existing_booking.booking_date = payload.booking_date or "Upcoming"
        await db.commit()
        return success_response(
            data={"bookingId": existing_booking.id, "classTitle": session.title, "status": "CONFIRMED"},
            message=f"Spot in {session.title} confirmed!"
        )

    booking_id = f"BK-{random.randint(1000, 9999)}"
    new_booking = ClassBooking(
        id=booking_id,
        user_id=user_id,
        class_id=session.id,
        booking_date=payload.booking_date or "Upcoming",
        status="CONFIRMED"
    )
    db.add(new_booking)
    await db.commit()

    return success_response(
        data={"bookingId": booking_id, "classTitle": session.title, "status": "CONFIRMED"},
        message=f"Booked {session.title} successfully!"
    )


@router.post("/cancel-booking")
async def cancel_booking(
    payload: CancelBookingRequest,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1
    res = await db.execute(select(ClassBooking).where(ClassBooking.id == payload.booking_id))
    booking = res.scalar_one_or_none()
    if not booking:
        return error_response(message="Booking not found", code=status.HTTP_404_NOT_FOUND)

    booking.status = "CANCELLED"
    await db.commit()
    return success_response(message=f"Booking {payload.booking_id} cancelled successfully")


@router.get("/my-bookings")
async def my_bookings(
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1
    query = select(ClassBooking, ClassSession).join(
        ClassSession, ClassBooking.class_id == ClassSession.id
    ).where(ClassBooking.user_id == user_id).order_by(ClassBooking.created_at.desc())

    result = await db.execute(query)
    rows = result.all()

    upcoming = []
    previous = []
    for bk, sess in rows:
        item = {
            "id": bk.id,
            "classId": sess.id,
            "classTitle": sess.title,
            "instructor": sess.instructor_name,
            "dateTime": f"{bk.booking_date} @ {sess.start_time}",
            "location": sess.room_location,
            "status": bk.status,
            "beltLevel": sess.level,
        }
        if bk.status == "CONFIRMED":
            upcoming.append(item)
        else:
            previous.append(item)

    return success_response(data={"upcoming": upcoming, "previous": previous}, message="My bookings fetched successfully")


SAMPLE_WEBINARS = [
    {
        "id": 101,
        "roomId": "live-bjj-masterclass-904",
        "title": "🥋 BJJ Guard Retention & Inversions Masterclass",
        "instructor": "Master Rodrigo Silva (4th Degree Black Belt)",
        "discipline": "Brazilian Jiu-Jitsu",
        "date": "Tomorrow, 07:00 PM EST",
        "duration": "90 Minutes",
        "price": 25.0,
        "platform": "Dojo Live HD WebRTC",
        "joinUrl": "/webinar/live/live-bjj-masterclass-904",
        "spotsLeft": 14,
        "description": "Comprehensive tactical breakdown of modern guard retention, bolo defenses, and live Q&A with Master Rodrigo.",
        "tagColor": "#3b82f6",
        "isRecorded": True
    },
    {
        "id": 102,
        "roomId": "live-muaythai-clinch-801",
        "title": "🥊 Muay Thai Power Kicks & Clinch Warfare",
        "instructor": "Kru Somchai & Coach Liam",
        "discipline": "Muay Thai",
        "date": "Saturday, 02:00 PM EST",
        "duration": "75 Minutes",
        "price": 30.0,
        "platform": "Dojo Live HD WebRTC",
        "joinUrl": "/webinar/live/live-muaythai-clinch-801",
        "spotsLeft": 8,
        "description": "Generating knockout kicking power from the hip, off-balancing sweeps from inside the collar-and-elbow tie.",
        "tagColor": "#ef4444",
        "isRecorded": True
    },
    {
        "id": 103,
        "roomId": "live-mindset-webinar-502",
        "title": "🧠 Fighter Mindset & Belt Grading Assessment",
        "instructor": "Grandmaster Jin-Woo Park",
        "discipline": "Taekwondo & Karate",
        "date": "Sunday, 11:00 AM EST",
        "duration": "60 Minutes",
        "price": 15.0,
        "platform": "Dojo Live HD WebRTC",
        "joinUrl": "/webinar/live/live-mindset-webinar-502",
        "spotsLeft": 22,
        "description": "Mental preparation, kata mastery, and scoring criteria for national tournaments and black belt promotion panels.",
        "tagColor": "#f59e0b",
        "isRecorded": True
    }
]

@router.get("/webinars")
async def list_webinars():
    return success_response(data=SAMPLE_WEBINARS, message="Live webinars fetched successfully")


@router.post("/webinars/register")
async def register_webinar(
    payload: dict,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1
    webinar_id = payload.get("webinar_id", 101)
    webinar = next((w for w in SAMPLE_WEBINARS if w["id"] == webinar_id), SAMPLE_WEBINARS[0])
    
    # Log Transaction
    from app.models.billing import Transaction
    import uuid
    txn = Transaction(
        userId=user_id,
        amount=webinar["price"],
        currency="USD",
        planName=f"Webinar: {webinar['title']}",
        status="Completed",
        paymentMethod="Card / Wallet",
        transactionReference=f"wbn_{uuid.uuid4().hex[:10]}"
    )
    db.add(txn)
    await db.commit()
    await db.refresh(txn)

    return success_response(
        data={
            "webinarId": webinar["id"],
            "title": webinar["title"],
            "instructor": webinar["instructor"],
            "joinUrl": webinar["joinUrl"],
            "transactionId": txn.id,
            "reference": txn.transactionReference,
            "status": "Registered & Confirmed"
        },
        message=f"Successfully registered for {webinar['title']}!"
    )

