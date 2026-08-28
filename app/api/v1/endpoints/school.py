from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional, Union
import time

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional
from app.models.user import User
from app.models.school import School
from app.schemas.school import CreateSchoolRequest

router = APIRouter()

def format_school_details(school: School) -> dict:
    return {
        "id": school.id,
        "schoolId": school.id,
        "userId": school.userId,
        "businessName": school.businessName,
        "businessType": school.businessType,
        "address": school.address,
        "phoneNumber": school.phoneNumber,
        "belts": school.belts,
        "languageId": school.languageId,
        "currencyId": school.currencyId,
        "activities": school.activities,
        "facilities": school.facilities,
        "description": school.description,
        "bannerPicture": school.bannerPicture or "",
        "profilePicture": school.profilePicture or "",
        "stripePublicKey": school.stripePublicKey or "",
        "stripeSecretKey": school.stripeSecretKey or "",
        "gclAccessToken": school.gclAccessToken or "",
        "gclClientId": school.gclClientId or "",
        "gclWebHook": school.gclWebHook or "",
        "gclClientSecret": school.gclClientSecret or "",
        "schoolStripeMethod": school.schoolStripeMethod,
        "schoolGclMethod": school.schoolGclMethod,
        "status": school.status,
        "createdDateTime": school.createdDateTime.isoformat() if school.createdDateTime else ""
    }

@router.post("/school/create")
@router.post("/create")
async def create_school(
    payload: CreateSchoolRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    user_id = payload.userId or (current_user.id if current_user else 1)
    try:
        user_id = int(user_id)
    except:
        user_id = 1
        
    school = School(
        userId=user_id,
        businessName=payload.businessName,
        businessType=payload.businessType,
        address=payload.address,
        phoneNumber=payload.phoneNumber,
        belts=bool(payload.belts),
        languageId=payload.languageId or "en",
        currencyId=payload.currencyId or "USD",
        activities=payload.activities,
        facilities=payload.facilities,
        description=payload.description,
        stripePublicKey=payload.stripePublicKey,
        stripeSecretKey=payload.stripeSecretKey,
        gclAccessToken=payload.gclAccessToken,
        gclClientId=payload.gclClientId,
        gclWebHook=payload.gclWebHook,
        gclClientSecret=payload.gclClientSecret,
        bannerPicture=payload.bannerPicture,
        profilePicture=payload.profilePicture
    )
    db.add(school)
    await db.commit()
    await db.refresh(school)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results=format_school_details(school),
        message="School created successfully",
        exec_time=exec_time
    )

@router.post("/school/edit")
@router.put("/school/edit")
@router.post("/edit")
@router.put("/edit")
async def edit_school(
    payload: CreateSchoolRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    school_id = payload.schoolId
    if not school_id:
        # Fallback by user id
        user_id = payload.userId or (current_user.id if current_user else 1)
        stmt = select(School).where(School.userId == int(user_id), School.isDeleted == False)
    else:
        stmt = select(School).where(School.id == int(school_id), School.isDeleted == False)
        
    res = await db.execute(stmt)
    school = res.scalar_one_or_none()
    
    if not school:
        return error_response("School not found", code=404)
        
    if payload.businessName is not None:
        school.businessName = payload.businessName
    if payload.businessType is not None:
        school.businessType = payload.businessType
    if payload.address is not None:
        school.address = payload.address
    if payload.phoneNumber is not None:
        school.phoneNumber = payload.phoneNumber
    if payload.belts is not None:
        school.belts = bool(payload.belts)
    if payload.languageId is not None:
        school.languageId = payload.languageId
    if payload.currencyId is not None:
        school.currencyId = payload.currencyId
    if payload.activities is not None:
        school.activities = payload.activities
    if payload.facilities is not None:
        school.facilities = payload.facilities
    if payload.description is not None:
        school.description = payload.description
    if payload.stripePublicKey is not None:
        school.stripePublicKey = payload.stripePublicKey
    if payload.stripeSecretKey is not None:
        school.stripeSecretKey = payload.stripeSecretKey
    if payload.gclAccessToken is not None:
        school.gclAccessToken = payload.gclAccessToken
    if payload.gclClientId is not None:
        school.gclClientId = payload.gclClientId
    if payload.gclWebHook is not None:
        school.gclWebHook = payload.gclWebHook
    if payload.gclClientSecret is not None:
        school.gclClientSecret = payload.gclClientSecret
    if payload.bannerPicture is not None:
        school.bannerPicture = payload.bannerPicture
    if payload.profilePicture is not None:
        school.profilePicture = payload.profilePicture
        
    await db.commit()
    await db.refresh(school)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results=format_school_details(school),
        message="School updated successfully",
        exec_time=exec_time
    )

@router.get("/school/getById")
@router.post("/school/getById")
@router.get("/getById")
@router.post("/getById")
async def get_school_by_id(
    schoolId: Optional[int] = Query(None),
    userId: Optional[int] = Query(None),
    body: Optional[dict] = Body(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    target_school_id = schoolId or (body.get("schoolId") if isinstance(body, dict) else None)
    target_user_id = userId or (body.get("userId") if isinstance(body, dict) else None)
    
    if target_school_id:
        try:
            s_id = int(target_school_id)
            stmt = select(School).where(School.id == s_id, School.isDeleted == False)
        except (ValueError, TypeError):
            stmt = select(School).where(School.isDeleted == False).limit(1)
    elif target_user_id:
        try:
            u_id = int(target_user_id)
            stmt = select(School).where(School.userId == u_id, School.isDeleted == False)
        except (ValueError, TypeError):
            stmt = select(School).where(School.isDeleted == False).limit(1)
    elif current_user:
        stmt = select(School).where(School.userId == current_user.id, School.isDeleted == False)
    else:
        # Return first active school for demo / fallback
        stmt = select(School).where(School.isDeleted == False).limit(1)
        
    res = await db.execute(stmt)
    school = res.scalar_one_or_none()
    
    if not school:
        # Return empty school object structure so frontend does not fail
        return success_response(
            results={
                "schoolId": 0,
                "id": 0,
                "userId": 0,
                "businessName": "",
                "businessType": "",
                "address": "",
                "phoneNumber": "",
                "belts": False,
                "languageId": "en",
                "currencyId": "USD",
                "activities": "",
                "facilities": "",
                "description": "",
                "bannerPicture": "",
                "profilePicture": "",
                "stripePublicKey": "",
                "stripeSecretKey": "",
                "gclAccessToken": "",
                "gclClientId": "",
                "gclWebHook": "",
                "gclClientSecret": "",
                "status": 1
            },
            message="No school found",
            exec_time=int((time.time() - start_time) * 1000)
        )
        
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results=format_school_details(school),
        message="School loaded successfully",
        exec_time=exec_time
    )
