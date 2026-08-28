from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
import time

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.models.school import School
from app.models.franchise import Franchise
from app.schemas.franchise import CreateFranchiseRequest

router = APIRouter()

def format_franchise(f: Franchise) -> dict:
    return {
        "id": f.id,
        "franchiseId": f.id,
        "schoolId": f.schoolId,
        "ownerId": f.ownerId,
        "franchiseName": f.franchiseName,
        "franchiseType": f.franchiseType,
        "address": f.address,
        "phoneNumber": f.phoneNumber,
        "description": f.description,
        "royaltyPercentage": f.royaltyPercentage,
        "status": f.status,
        "createdDateTime": f.createdDateTime.isoformat() if f.createdDateTime else ""
    }

@router.post("/franchise/create")
@router.post("/create")
async def create_franchise(payload: CreateFranchiseRequest, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    school_id = payload.schoolId
    if not school_id:
        s_stmt = select(School).where(School.isDeleted == False).limit(1)
        s_res = await db.execute(s_stmt)
        s = s_res.scalar_one_or_none()
        school_id = s.id if s else 1
        
    franchise = Franchise(
        schoolId=int(school_id),
        ownerId=int(payload.ownerId) if payload.ownerId else 1,
        franchiseName=payload.franchiseName,
        franchiseType=payload.franchiseType,
        address=payload.address,
        phoneNumber=payload.phoneNumber,
        description=payload.description,
        royaltyPercentage=payload.royaltyPercentage or "10%"
    )
    db.add(franchise)
    await db.commit()
    await db.refresh(franchise)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=format_franchise(franchise), message="Franchise created successfully", exec_time=exec_time)

@router.post("/franchise/edit")
@router.put("/franchise/edit")
@router.post("/edit")
@router.put("/edit")
async def edit_franchise(payload: CreateFranchiseRequest, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    if not payload.franchiseId:
        return error_response("franchiseId is required", code=400)
        
    stmt = select(Franchise).where(Franchise.id == int(payload.franchiseId), Franchise.isDeleted == False)
    res = await db.execute(stmt)
    f = res.scalar_one_or_none()
    if not f:
        return error_response("Franchise not found", code=404)
        
    if payload.franchiseName:
        f.franchiseName = payload.franchiseName
    if payload.franchiseType:
        f.franchiseType = payload.franchiseType
    if payload.address:
        f.address = payload.address
    if payload.phoneNumber:
        f.phoneNumber = payload.phoneNumber
    if payload.description:
        f.description = payload.description
    if payload.royaltyPercentage:
        f.royaltyPercentage = payload.royaltyPercentage
        
    await db.commit()
    await db.refresh(f)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=format_franchise(f), message="Franchise updated successfully", exec_time=exec_time)

@router.get("/franchise/list")
@router.get("/list")
async def list_franchises(schoolId: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    if schoolId:
        stmt = select(Franchise).where(Franchise.schoolId == schoolId, Franchise.isDeleted == False)
    else:
        stmt = select(Franchise).where(Franchise.isDeleted == False)
        
    res = await db.execute(stmt)
    franchises = res.scalars().all()
    
    results = [format_franchise(f) for f in franchises]
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=results, message="Franchises loaded", exec_time=exec_time)

@router.delete("/franchise/delete/{franchise_id}")
@router.post("/franchise/delete")
async def delete_franchise(franchise_id: Optional[int] = None, payload: dict = None, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    f_id = franchise_id or (payload.get("franchiseId") if payload else None)
    if not f_id:
        return error_response("franchiseId is required", code=400)
        
    stmt = select(Franchise).where(Franchise.id == int(f_id), Franchise.isDeleted == False)
    res = await db.execute(stmt)
    f = res.scalar_one_or_none()
    if not f:
        return error_response("Franchise not found", code=404)
        
    f.isDeleted = True
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"deleted": True}, message="Franchise deleted successfully", exec_time=exec_time)
