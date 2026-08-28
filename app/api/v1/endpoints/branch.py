from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
import time

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional
from app.models.user import User
from app.models.school import School
from app.models.branch import Branch
from app.schemas.branch import CreateBranchRequest

router = APIRouter()

def format_branch_details(branch: Branch) -> dict:
    return {
        "id": branch.id,
        "branchId": branch.id,
        "schoolId": branch.schoolId,
        "userId": branch.userId,
        "branchName": branch.branchName,
        "branchType": branch.branchType,
        "address": branch.address,
        "phoneNumber": branch.phoneNumber,
        "belts": branch.belts,
        "activities": branch.activities,
        "facilities": branch.facilities,
        "description": branch.description,
        "stripePublicKey": branch.stripePublicKey or "",
        "stripeSecretKey": branch.stripeSecretKey or "",
        "gclAccessToken": branch.gclAccessToken or "",
        "gclClientId": branch.gclClientId or "",
        "gclWebHook": branch.gclWebHook or "",
        "gclClientSecret": branch.gclClientSecret or "",
        "schoolStripeMethod": branch.schoolStripeMethod,
        "schoolGclMethod": branch.schoolGclMethod,
        "status": branch.status,
        "createdDateTime": branch.createdDateTime.isoformat() if branch.createdDateTime else ""
    }

@router.post("/branch/create")
@router.post("/create")
async def create_branch(
    payload: CreateBranchRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    school_id = payload.schoolId
    if not school_id:
        # Fallback to first school
        s_stmt = select(School).where(School.isDeleted == False).limit(1)
        s_res = await db.execute(s_stmt)
        s = s_res.scalar_one_or_none()
        school_id = s.id if s else 1
    
    branch = Branch(
        schoolId=int(school_id),
        userId=int(payload.userId) if payload.userId else (current_user.id if current_user else 1),
        branchName=payload.branchName,
        branchType=payload.branchType,
        address=payload.address,
        phoneNumber=payload.phoneNumber,
        belts=bool(payload.belts),
        activities=payload.activities,
        facilities=payload.facilities,
        description=payload.description,
        stripePublicKey=payload.stripePublicKey,
        stripeSecretKey=payload.stripeSecretKey,
        gclAccessToken=payload.gclAccessToken,
        gclClientId=payload.gclClientId,
        gclWebHook=payload.gclWebHook,
        gclClientSecret=payload.gclClientSecret,
        schoolStripeMethod=payload.schoolStripeMethod,
        schoolGclMethod=payload.schoolGclMethod
    )
    db.add(branch)
    await db.commit()
    await db.refresh(branch)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results=format_branch_details(branch),
        message="Branch created successfully",
        exec_time=exec_time
    )

@router.post("/branch/edit")
@router.put("/branch/edit")
@router.post("/edit")
@router.put("/edit")
async def edit_branch(
    payload: CreateBranchRequest,
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    if not payload.branchId:
        return error_response("branchId is required", code=400)
        
    stmt = select(Branch).where(Branch.id == int(payload.branchId), Branch.isDeleted == False)
    res = await db.execute(stmt)
    branch = res.scalar_one_or_none()
    
    if not branch:
        return error_response("Branch not found", code=404)
        
    if payload.branchName is not None:
        branch.branchName = payload.branchName
    if payload.branchType is not None:
        branch.branchType = payload.branchType
    if payload.address is not None:
        branch.address = payload.address
    if payload.phoneNumber is not None:
        branch.phoneNumber = payload.phoneNumber
    if payload.belts is not None:
        branch.belts = bool(payload.belts)
    if payload.activities is not None:
        branch.activities = payload.activities
    if payload.facilities is not None:
        branch.facilities = payload.facilities
    if payload.description is not None:
        branch.description = payload.description
    if payload.stripePublicKey is not None:
        branch.stripePublicKey = payload.stripePublicKey
    if payload.stripeSecretKey is not None:
        branch.stripeSecretKey = payload.stripeSecretKey
    if payload.gclAccessToken is not None:
        branch.gclAccessToken = payload.gclAccessToken
    if payload.gclClientId is not None:
        branch.gclClientId = payload.gclClientId
    if payload.gclWebHook is not None:
        branch.gclWebHook = payload.gclWebHook
    if payload.gclClientSecret is not None:
        branch.gclClientSecret = payload.gclClientSecret
        
    await db.commit()
    await db.refresh(branch)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results=format_branch_details(branch),
        message="Branch updated successfully",
        exec_time=exec_time
    )

@router.get("/branch/getBySchoolId")
@router.post("/branch/getBySchoolId")
@router.get("/getBySchoolId")
@router.post("/getBySchoolId")
@router.get("/branch/list")
@router.get("/list")
async def get_branches_by_school(
    schoolId: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    if schoolId:
        stmt = select(Branch).where(Branch.schoolId == schoolId, Branch.isDeleted == False)
    else:
        stmt = select(Branch).where(Branch.isDeleted == False)
        
    res = await db.execute(stmt)
    branches = res.scalars().all()
    
    results = [format_branch_details(b) for b in branches]
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=results, message="Branches retrieved successfully", exec_time=exec_time)

@router.delete("/branch/delete/{branch_id}")
@router.post("/branch/delete")
async def delete_branch(branch_id: Optional[int] = None, payload: dict = None, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    b_id = branch_id or (payload.get("branchId") if payload else None)
    if not b_id:
        return error_response("branchId is required", code=400)
        
    stmt = select(Branch).where(Branch.id == int(b_id), Branch.isDeleted == False)
    res = await db.execute(stmt)
    branch = res.scalar_one_or_none()
    if not branch:
        return error_response("Branch not found", code=404)
        
    branch.isDeleted = True
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"deleted": True}, message="Branch deleted successfully", exec_time=exec_time)
