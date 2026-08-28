from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
import time

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional
from app.models.user import User
from app.models.professional import Professional
from app.schemas.user import BecomeProfessionalRequest

router = APIRouter()

PROFESSIONS_LIST = [
    {"id": 1, "name": "Martial Arts Master / Head Instructor", "description": "Black belt senior instructor with head coaching credentials", "isActive": True},
    {"id": 2, "name": "Dojo / School Franchise Owner", "description": "Owner/operator of a martial arts establishment", "isActive": True},
    {"id": 3, "name": "Strength & Conditioning Coach", "description": "Certified athletic fitness & combat conditioning trainer", "isActive": True},
    {"id": 4, "name": "Tournament Referee & Judge", "description": "Certified combat sports referee", "isActive": True},
    {"id": 5, "name": "Self Defense Specialist", "description": "Tactical and civilian defense instructor", "isActive": True},
]

def format_professional(p: Professional, user: Optional[User] = None) -> dict:
    return {
        "professionalId": p.id,
        "id": p.id,
        "userId": p.userId,
        "user": {
            "id": user.id if user else p.userId,
            "firstName": user.firstName if user else "",
            "lastName": user.lastName if user else "",
            "userName": user.userName if user else "",
            "emailAddress": user.emailAddress if user else "",
            "phoneNumber": user.phoneNumber if user else "",
            "userStatusId": user.userStatusId if user else 1
        } if user else None,
        "professionTypeId": p.professionTypeId,
        "businessName": p.businessName,
        "address": p.address,
        "businessStartedDate": p.businessStartedDate,
        "businessRegisterNumber": p.businessRegisterNumber,
        "businessRegisterDocURL": p.businessRegisterDocURL,
        "idProfileDocURL": p.idProfileDocURL,
        "bannerImage": p.bannerImage,
        "longitude": p.longitude or 0.0,
        "latitude": p.latitude or 0.0,
        "professionalStatusId": p.professionalStatusId,
        "createdDateTime": p.createdDateTime.isoformat() if p.createdDateTime else ""
    }

@router.post("/user/becomeProfessional")
@router.post("/becomeProfessional")
async def become_professional(
    payload: BecomeProfessionalRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    user_id = int(payload.userId) if payload.userId else (current_user.id if current_user else 1)
    
    # Check if professional record exists
    stmt = select(Professional).where(Professional.userId == user_id, Professional.isDeleted == False)
    res = await db.execute(stmt)
    existing = res.scalar_one_or_none()
    
    if existing:
        existing.businessName = payload.businessName
        existing.address = payload.address
        existing.professionTypeId = payload.professionTypeId or 1
        existing.businessStartedDate = payload.businessStartedDate
        existing.businessRegisterNumber = payload.businessRegisterNumber
        existing.businessRegisterDocURL = payload.businessRegisterDocURL
        existing.idProfileDocURL = payload.idProfileDocURL
        existing.bannerImage = payload.bannerImage
        existing.latitude = payload.latitude
        existing.longitude = payload.longitude
        pro = existing
    else:
        pro = Professional(
            userId=user_id,
            professionTypeId=payload.professionTypeId or 1,
            businessName=payload.businessName,
            address=payload.address,
            businessStartedDate=payload.businessStartedDate,
            businessRegisterNumber=payload.businessRegisterNumber,
            businessRegisterDocURL=payload.businessRegisterDocURL,
            idProfileDocURL=payload.idProfileDocURL,
            bannerImage=payload.bannerImage,
            latitude=payload.latitude,
            longitude=payload.longitude
        )
        db.add(pro)
        
    await db.commit()
    await db.refresh(pro)
    
    u_res = await db.execute(select(User).where(User.id == user_id))
    user = u_res.scalar_one_or_none()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=format_professional(pro, user), message="Professional profile registered", exec_time=exec_time)

@router.get("/user/becomeProfessional/isExist")
@router.post("/user/becomeProfessional/isExist")
async def check_professional_exists(userId: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    u_id = userId or 1
    stmt = select(Professional).where(Professional.userId == int(u_id), Professional.isDeleted == False)
    res = await db.execute(stmt)
    pro = res.scalar_one_or_none()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"isExist": pro is not None, "professionalDetails": format_professional(pro) if pro else None}, message="Checked status", exec_time=exec_time)

@router.get("/profession/getallprofessions")
@router.post("/profession/getallprofessions")
async def get_all_professions():
    return success_response(results=PROFESSIONS_LIST, message="Professions list retrieved")

@router.get("/admin/user/professionals/getAll")
@router.get("/user/professionals/getAll")
async def get_all_professionals(db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(Professional).where(Professional.isDeleted == False)
    res = await db.execute(stmt)
    pros = res.scalars().all()
    
    results = []
    for p in pros:
        u_res = await db.execute(select(User).where(User.id == p.userId))
        user = u_res.scalar_one_or_none()
        results.append(format_professional(p, user))
        
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=results, message="All professionals loaded", exec_time=exec_time)

@router.get("/user/professionals/getDetails")
@router.post("/user/professionals/getDetails")
async def get_professional_details(professionalId: Optional[int] = Query(None), userId: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    if professionalId:
        stmt = select(Professional).where(Professional.id == professionalId, Professional.isDeleted == False)
    elif userId:
        stmt = select(Professional).where(Professional.userId == userId, Professional.isDeleted == False)
    else:
        stmt = select(Professional).where(Professional.isDeleted == False).limit(1)
        
    res = await db.execute(stmt)
    pro = res.scalar_one_or_none()
    if not pro:
        return error_response("Professional not found", code=404)
        
    u_res = await db.execute(select(User).where(User.id == pro.userId))
    user = u_res.scalar_one_or_none()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=format_professional(pro, user), message="Professional details loaded", exec_time=exec_time)
