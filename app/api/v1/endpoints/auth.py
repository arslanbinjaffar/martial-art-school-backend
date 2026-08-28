from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime, timezone
import uuid
import time

from app.core.database import get_db
from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token, decode_token
from app.core.response import success_response, error_response
from app.models.user import User
from app.models.school import School
from app.schemas.auth import UserSignUp, UserSignIn, OAuthSignIn, RefreshTokenRequest

router = APIRouter()

def format_user_login_payload(user: User, school_id: int = 0) -> dict:
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)
    
    role_map = {
        9: "Super Admin",
        2: "School Owner",
        3: "Parent / Guardian",
        1: "Student / Fighter"
    }
    role_name = role_map.get(user.roleId, "Student / Fighter")
    
    return {
        "jwtDetails": {
            "token": access_token,
            "refreshToken": refresh_token,
            "type": "Bearer"
        },
        "userDetails": {
            "id": user.id,
            "username": user.userName or f"{user.firstName.lower()}{user.id}",
            "userSecretId": user.secretId or str(uuid.uuid4()),
            "email": user.emailAddress,
            "phoneNumber": user.phoneNumber or "",
            "profileImageURL": user.profilePictureURL or "",
            "userFirstName": user.firstName,
            "userLastName": user.lastName,
            "countryCode": user.countryCode or "+1",
            "roleId": user.roleId or 1,
            "roleName": role_name
        },
        "schoolId": school_id,
        "ProfessionalDetails": None,
        "planSubscriptionDetails": {
            "planId": 1,
            "subscriptionDate": datetime.now(timezone.utc).isoformat(),
            "expiryDate": None,
            "isExpired": False,
            "availablePlans": None
        }
    }

@router.post("/auth/signup")
@router.post("/signup")
async def signup(payload: UserSignUp, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    # Check if email exists
    stmt = select(User).where(User.emailAddress == payload.emailAddress, User.isDeleted == False)
    existing = await db.execute(stmt)
    if existing.scalar_one_or_none():
        return error_response(
            message="User with this email already exists",
            code=400,
            exec_time=int((time.time() - start_time) * 1000)
        )
    
    # Create user
    generated_username = f"{payload.firstName.lower()}_{uuid.uuid4().hex[:6]}"
    user = User(
        firstName=payload.firstName,
        lastName=payload.lastName,
        userName=generated_username,
        emailAddress=payload.emailAddress,
        phoneNumber=payload.phoneNumber,
        countryCode=payload.countryCode,
        countryName=payload.countryName,
        passwordHash=get_password_hash(payload.password),
        secretId=str(uuid.uuid4()),
        roleId=payload.roleId or 1,
        channel=payload.channel or "Web",
        address=payload.address,
        city=payload.city,
        state=payload.state,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={"id": user.id, "email": user.emailAddress},
        message="Account Created Successfully! Thank You For Joining Us",
        exec_time=exec_time
    )

@router.post("/auth/signin")
@router.post("/signin")
async def signin(payload: UserSignIn, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    identifier = payload.emailAddress or payload.userName
    if not identifier:
        return error_response("Please provide an email or username", code=400)
    
    stmt = select(User).where(
        (User.emailAddress == str(identifier)) | (User.userName == str(identifier))
    )
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    
    if not user or not user.passwordHash or not verify_password(payload.password, user.passwordHash):
        return error_response("Invalid credentials", code=401)
    
    if user.isDeleted:
        return error_response("User account is inactive or deleted", code=403)
    
    # Check if user has an associated school
    school_stmt = select(School).where(School.userId == user.id, School.isDeleted == False)
    school_res = await db.execute(school_stmt)
    school = school_res.scalar_one_or_none()
    school_id = school.id if school else 0
    
    login_data = format_user_login_payload(user, school_id=school_id)
    exec_time = int((time.time() - start_time) * 1000)
    
    return success_response(
        results=login_data,
        message="Login Successful",
        exec_time=exec_time
    )

@router.post("/auth/refreshtoken")
@router.post("/refreshtoken")
async def refresh_token(payload: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    if not payload.refreshToken:
        return error_response("Refresh token is required", code=400)
    
    token = payload.refreshToken.replace("Bearer ", "")
    decoded = decode_token(token)
    if not decoded or decoded.get("type") != "refresh":
        return error_response("Invalid or expired refresh token", code=401)
    
    user_id = int(decoded.get("sub"))
    stmt = select(User).where(User.id == user_id, User.isDeleted == False)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    if not user:
        return error_response("User not found", code=404)
    
    school_stmt = select(School).where(School.userId == user.id, School.isDeleted == False)
    school_res = await db.execute(school_stmt)
    school = school_res.scalar_one_or_none()
    school_id = school.id if school else 0
    
    login_data = format_user_login_payload(user, school_id=school_id)
    exec_time = int((time.time() - start_time) * 1000)
    
    return success_response(
        results=login_data,
        message="Token Refreshed",
        exec_time=exec_time
    )

@router.post("/oauth2/signup")
@router.post("/oauth2/signin")
async def oauth_auth(payload: OAuthSignIn, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    if not payload.email:
        return error_response("Email required from OAuth provider", code=400)
    
    stmt = select(User).where(User.emailAddress == payload.email)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    
    if not user:
        first_name = payload.firstName or "User"
        last_name = payload.lastName or ""
        generated_username = f"{first_name.lower()}_{uuid.uuid4().hex[:6]}"
        user = User(
            firstName=first_name,
            lastName=last_name,
            userName=generated_username,
            emailAddress=payload.email,
            secretId=str(uuid.uuid4()),
            profilePictureURL=payload.profilePictureURL,
            roleId=1,
            channel="OAuth"
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    
    school_stmt = select(School).where(School.userId == user.id, School.isDeleted == False)
    school_res = await db.execute(school_stmt)
    school = school_res.scalar_one_or_none()
    school_id = school.id if school else 0
    
    login_data = format_user_login_payload(user, school_id=school_id)
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=login_data, message="OAuth Successful", exec_time=exec_time)

@router.post("/auth/change-password")
@router.post("/user/change-password")
async def change_password_endpoint(
    payload: dict,
    db: AsyncSession = Depends(get_db)
):
    current_password = payload.get("current_password") or payload.get("currentPassword") or ""
    new_password = payload.get("new_password") or payload.get("newPassword") or ""
    user_id = payload.get("user_id") or payload.get("userId") or 1

    if not current_password or not new_password:
        return error_response(message="Current and new password are required", code=400)

    stmt = select(User).where(User.id == user_id)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    if not user:
        return error_response(message="User not found", code=404)

    # Verify if user has existing password
    if user.passwordHash and not verify_password(current_password, user.passwordHash):
        return error_response(message="Incorrect current password", code=400)

    user.passwordHash = get_password_hash(new_password)
    user.updatedDateTime = datetime.now(timezone.utc)
    await db.commit()

    return success_response(message="Password updated successfully!")
