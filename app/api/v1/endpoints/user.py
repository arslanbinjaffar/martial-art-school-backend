from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
import time

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional
from app.models.user import User
from app.models.social import Post, Story, Follow
from app.models.school import School
from app.schemas.user import UpdateUserRequest, UpdateUserStatusRequest
from app.schemas.social import FollowRequest
from app.api.v1.endpoints.post import format_post
from app.api.v1.endpoints.story import format_story

router = APIRouter()

def format_user_summary(u: User) -> dict:
    return {
        "id": u.id,
        "userName": u.userName or "",
        "firstName": u.firstName,
        "lastName": u.lastName,
        "emailAddress": u.emailAddress,
        "phoneNumber": u.phoneNumber or "",
        "country": u.country or "United States",
        "city": u.city or "",
        "state": u.state or "",
        "address": u.address or "",
        "profilePicture": u.profilePictureURL or "",
        "userStatusId": u.userStatusId,
        "userStatusName": u.userStatusName,
        "roleId": u.roleId,
        "createdDateTime": u.createdDateTime.isoformat() if u.createdDateTime else ""
    }

@router.get("/user/viewUserProfile")
@router.post("/user/viewUserProfile")
@router.get("/viewUserProfile")
@router.post("/viewUserProfile")
async def view_user_profile(
    userId: Optional[int] = Query(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    target_id = userId or (current_user.id if current_user else 1)
    
    stmt = select(User).where(User.id == int(target_id), User.isDeleted == False)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    if not user:
        return error_response("User not found", code=404)
        
    # Get followers & following count
    followers_res = await db.execute(select(Follow).where(Follow.followingId == user.id))
    total_followers = len(followers_res.scalars().all())
    
    following_res = await db.execute(select(Follow).where(Follow.followerId == user.id))
    total_following = len(following_res.scalars().all())
    
    # Get user posts
    posts_res = await db.execute(select(Post).where(Post.userId == user.id, Post.isDeleted == False))
    posts = posts_res.scalars().all()
    formatted_posts = [format_post(p, user) for p in posts]
    
    # Get user stories
    stories_res = await db.execute(select(Story).where(Story.userId == user.id, Story.isDeleted == False))
    stories = stories_res.scalars().all()
    formatted_stories = [format_story(s, user) for s in stories]
    
    profile_data = {
        "id": user.id,
        "firstName": user.firstName,
        "lastName": user.lastName,
        "userName": user.userName or "",
        "profilePictureURL": user.profilePictureURL or "",
        "status": user.userStatusId,
        "emailAddress": user.emailAddress,
        "phoneNumber": user.phoneNumber or "",
        "totalFollowers": total_followers,
        "totalFollowing": total_following,
        "totalVisitRequests": 0,
        "totalSendRequests": 0,
        "totalSoldProperties": 0,
        "totalProperties": 0,
        "postList": {
            "totalItems": len(formatted_posts),
            "postList": formatted_posts,
            "totalPages": 1,
            "currentPage": 1
        },
        "propertiesList": {
            "totalItems": 0,
            "propertyList": [],
            "totalPages": 0,
            "currentPage": 1
        },
        "likedNewsFeedList": [],
        "storiesNewsFeedList": {
            "totalItems": len(formatted_stories),
            "storiesList": formatted_stories,
            "totalPages": 1,
            "currentPage": 1
        },
        "active": user.userStatusId == 1,
        "ProfessionalDetails": None,
        "createdAt": user.createdDateTime.isoformat() if user.createdDateTime else ""
    }
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=profile_data, message="User profile loaded", exec_time=exec_time)

@router.post("/user/followto")
@router.post("/followto")
async def follow_user(
    payload: FollowRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    follower_id = int(payload.userId) if payload.userId else (current_user.id if current_user else 1)
    following_id = int(payload.followingId or payload.followTo or 1)
    
    stmt = select(Follow).where(Follow.followerId == follower_id, Follow.followingId == following_id)
    res = await db.execute(stmt)
    existing = res.scalar_one_or_none()
    
    if not existing:
        follow = Follow(followerId=follower_id, followingId=following_id)
        db.add(follow)
        await db.commit()
        
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"following": True}, message="Successfully followed user", exec_time=exec_time)

@router.post("/user/unfollowto")
@router.post("/unfollowto")
async def unfollow_user(
    payload: FollowRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    follower_id = int(payload.userId) if payload.userId else (current_user.id if current_user else 1)
    following_id = int(payload.followingId or payload.followTo or 1)
    
    stmt = select(Follow).where(Follow.followerId == follower_id, Follow.followingId == following_id)
    res = await db.execute(stmt)
    existing = res.scalar_one_or_none()
    
    if existing:
        await db.delete(existing)
        await db.commit()
        
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"following": False}, message="Successfully unfollowed user", exec_time=exec_time)

@router.get("/user/getfollowers")
@router.get("/getfollowers")
async def get_followers(userId: int = Query(...), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(Follow).where(Follow.followingId == userId)
    res = await db.execute(stmt)
    follows = res.scalars().all()
    
    followers = []
    for f in follows:
        u_res = await db.execute(select(User).where(User.id == f.followerId))
        u = u_res.scalar_one_or_none()
        if u:
            followers.append(format_user_summary(u))
            
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=followers, message="Followers retrieved", exec_time=exec_time)

@router.get("/user/getfollowing")
@router.get("/getfollowing")
async def get_following(userId: int = Query(...), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(Follow).where(Follow.followerId == userId)
    res = await db.execute(stmt)
    follows = res.scalars().all()
    
    following = []
    for f in follows:
        u_res = await db.execute(select(User).where(User.id == f.followingId))
        u = u_res.scalar_one_or_none()
        if u:
            following.append(format_user_summary(u))
            
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=following, message="Following list retrieved", exec_time=exec_time)

@router.get("/admin/user/getAllUsers")
@router.get("/getAllUsers")
async def admin_get_all_users(pageNo: int = 1, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(User).where(User.isDeleted == False).order_by(User.id.desc())
    res = await db.execute(stmt)
    users = res.scalars().all()
    
    results = [format_user_summary(u) for u in users]
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={
            "totalItems": len(results),
            "userList": results,
            "totalPages": 1,
            "currentPage": pageNo
        },
        message="All users retrieved",
        exec_time=exec_time
    )

@router.get("/admin/user/getdetails")
@router.post("/admin/user/getdetails")
async def admin_get_user_details(userId: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    u_id = userId or 1
    stmt = select(User).where(User.id == int(u_id), User.isDeleted == False)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    if not user:
        return error_response("User not found", code=404)
        
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=format_user_summary(user), message="User details loaded", exec_time=exec_time)

@router.post("/admin/user/updateStatus")
@router.put("/admin/user/updateStatus")
async def admin_update_user_status(payload: UpdateUserStatusRequest, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(User).where(User.id == int(payload.userId), User.isDeleted == False)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    if not user:
        return error_response("User not found", code=404)
        
    user.userStatusId = payload.statusId
    user.userStatusName = payload.statusName or ("Active" if payload.statusId == 1 else "Inactive")
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=format_user_summary(user), message="User status updated", exec_time=exec_time)

@router.post("/admin/user/updateUser")
@router.put("/admin/user/updateUser")
@router.post("/user/updateUser")
@router.put("/user/updateUser")
@router.post("/user/update")
async def admin_update_user(payload: UpdateUserRequest, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    u_id = payload.userId or payload.id
    if not u_id:
        return error_response("userId is required", code=400)
        
    stmt = select(User).where(User.id == int(u_id), User.isDeleted == False)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    if not user:
        return error_response("User not found", code=404)
        
    if payload.firstName:
        user.firstName = payload.firstName
    if payload.lastName:
        user.lastName = payload.lastName
    if payload.phoneNumber:
        user.phoneNumber = payload.phoneNumber
    if payload.address:
        user.address = payload.address
    if payload.city:
        user.city = payload.city
    if payload.state:
        user.state = payload.state
    if payload.country:
        user.country = payload.country
    if payload.profilePictureURL:
        user.profilePictureURL = payload.profilePictureURL
        
    await db.commit()
    await db.refresh(user)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=format_user_summary(user), message="User updated successfully", exec_time=exec_time)

@router.get("/admin/user/search")
@router.post("/admin/user/search")
async def admin_search_users(query: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(User).where(User.isDeleted == False)
    if query:
        q = f"%{query}%"
        stmt = stmt.where((User.firstName.ilike(q)) | (User.lastName.ilike(q)) | (User.emailAddress.ilike(q)) | (User.userName.ilike(q)))
    res = await db.execute(stmt)
    users = res.scalars().all()
    
    results = [format_user_summary(u) for u in users]
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=results, message="Search results", exec_time=exec_time)

# Sub-accounts CRUD
@router.get("/user/sub-accounts")
async def get_sub_accounts(
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    user_id = current_user.id if current_user else 1
    from app.models.belts import SubAccount
    res = await db.execute(select(SubAccount).where(SubAccount.parent_user_id == user_id))
    subs = res.scalars().all()
    
    data = [
        {
            "id": s.id,
            "firstName": s.first_name,
            "lastName": s.last_name,
            "relationship": s.relationship_type,
            "discipline": s.discipline,
            "beltRank": s.belt_rank,
            "dateOfBirth": s.date_of_birth,
            "emergencyPhone": s.emergency_phone
        }
        for s in subs
    ]
    return success_response(data=data, message="Sub accounts retrieved")

@router.post("/user/sub-accounts/create")
async def create_sub_account(
    payload: dict,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    user_id = current_user.id if current_user else 1
    from app.models.belts import SubAccount
    sub = SubAccount(
        parent_user_id=user_id,
        first_name=payload.get("firstName") or payload.get("first_name") or "Young",
        last_name=payload.get("lastName") or payload.get("last_name") or "Warrior",
        relationship_type=payload.get("relationship") or "Child",
        discipline=payload.get("discipline") or "Karate",
        belt_rank=payload.get("beltRank") or "White Belt",
        date_of_birth=payload.get("dateOfBirth"),
        emergency_phone=payload.get("emergencyPhone")
    )
    db.add(sub)
    await db.commit()
    await db.refresh(sub)
    return success_response(data={"id": sub.id, "firstName": sub.first_name}, message="Sub-account added successfully!")

# Global Universal Search for Navbar
@router.get("/search")
async def universal_search(
    q: Optional[str] = Query(""),
    db: AsyncSession = Depends(get_db)
):
    from app.models.classes import ClassSession
    search_term = f"%{q}%" if q else "%"
    
    # Search classes
    classes_q = await db.execute(select(ClassSession).where(
        (ClassSession.title.ilike(search_term)) | (ClassSession.discipline.ilike(search_term)) | (ClassSession.instructor_name.ilike(search_term))
    ).limit(5))
    classes = [{"type": "Class", "title": c.title, "subtitle": f"{c.discipline} • {c.instructor_name}", "route": "/classes"} for c in classes_q.scalars().all()]
    
    # Search schools
    schools_q = await db.execute(select(School).where(School.businessName.ilike(search_term)).limit(5))
    schools = [{"type": "Dojo / School", "title": s.businessName, "subtitle": s.address or "Main Dojo", "route": "/school/create"} for s in schools_q.scalars().all()]
    
    # Search fighters / users
    users_q = await db.execute(select(User).where(
        (User.firstName.ilike(search_term)) | (User.lastName.ilike(search_term))
    ).limit(5))
    users = [{"type": "Fighter", "title": f"{u.firstName} {u.lastName}", "subtitle": u.emailAddress, "route": "/"} for u in users_q.scalars().all()]
    
    return success_response(
        data={"classes": classes, "schools": schools, "users": users},
        message="Search results loaded"
    )
