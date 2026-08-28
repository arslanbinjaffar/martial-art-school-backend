from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional, List
import json
import time

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional
from app.models.user import User
from app.models.social import Post, Like, Comment
from app.schemas.social import CreatePostRequest

router = APIRouter()

def parse_urls(val) -> List[str]:
    if not val:
        return []
    if isinstance(val, list):
        return val
    try:
        parsed = json.loads(val)
        if isinstance(parsed, list):
            return parsed
        return [str(parsed)]
    except:
        return [str(val)]

def format_post(post: Post, user: Optional[User] = None, is_liked: bool = False, total_likes: int = 0, total_comments: int = 0) -> dict:
    author_first = user.firstName if user else "Martial"
    author_last = user.lastName if user else "Artist"
    author_username = user.userName if user else "martial_artist"
    author_pic = user.profilePictureURL if user else ""
    
    return {
        "postId": post.id,
        "newsFeedId": post.id,
        "ownerId": post.userId,
        "ownerFirstName": author_first,
        "ownerLastName": author_last,
        "ownerUserName": author_username,
        "ownerProfilePicture": author_pic,
        "postType": "POST",
        "description": post.description or "",
        "postLayout": post.postLayout or 1,
        "imagesURLS": parse_urls(post.imagesURLS),
        "videoURL": post.videosURLS or "",
        "address": post.address or "",
        "cityName": post.city or "",
        "city": post.city or "",
        "state": post.state or "",
        "country": post.country or "",
        "longitude": post.longitude or 0.0,
        "latitude": post.latitude or 0.0,
        "postStatusId": post.postStatusId,
        "turnOffCommenting": post.turnOffCommenting,
        "hideLikesAndViewsCounts": post.hideLikesAndViewsCounts,
        "isEdited": post.isEdited,
        "isLiked": is_liked,
        "totalLikes": total_likes,
        "totalComments": total_comments,
        "createdDateTime": post.createdDateTime.isoformat() if post.createdDateTime else ""
    }

@router.post("/post/create")
@router.post("/create")
async def create_post(
    payload: CreatePostRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    user_id = int(payload.userId) if payload.userId else (current_user.id if current_user else 1)
    
    # Format images and videos into json if list
    images_str = json.dumps(payload.imagesURLS) if isinstance(payload.imagesURLS, list) else (payload.imagesURLS or "[]")
    videos_str = json.dumps(payload.videosURLS) if isinstance(payload.videosURLS, list) else (payload.videosURLS or "")
    
    post = Post(
        userId=user_id,
        description=payload.description,
        postLayout=payload.postLayout or 1,
        imagesURLS=images_str,
        videosURLS=videos_str,
        address=payload.address,
        city=payload.city,
        state=payload.state,
        country=payload.country,
        latitude=payload.latitude,
        longitude=payload.longitude,
        turnOffCommenting=payload.turnOffCommenting or False,
        hideLikesAndViewsCounts=payload.hideLikesAndViewsCounts or False
    )
    db.add(post)
    await db.commit()
    await db.refresh(post)
    
    # Set newsFeedId equal to post id for standard reference
    post.newsFeedId = post.id
    await db.commit()
    
    u_stmt = select(User).where(User.id == user_id)
    u_res = await db.execute(u_stmt)
    author = u_res.scalar_one_or_none()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=format_post(post, author), message="Post created successfully", exec_time=exec_time)

@router.get("/post/getPostDetails")
@router.post("/post/getPostDetails")
async def get_post_details(
    postId: Optional[int] = Query(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    if not postId:
        return error_response("postId is required", code=400)
        
    stmt = select(Post).where(Post.id == postId, Post.isDeleted == False)
    res = await db.execute(stmt)
    post = res.scalar_one_or_none()
    if not post:
        return error_response("Post not found", code=404)
        
    u_stmt = select(User).where(User.id == post.userId)
    u_res = await db.execute(u_stmt)
    author = u_res.scalar_one_or_none()
    
    # Count likes and comments
    likes_cnt = await db.execute(select(Like).where(Like.newsFeedId == post.id))
    comments_cnt = await db.execute(select(Comment).where(Comment.newsFeedId == post.id, Comment.isDeleted == False))
    
    is_liked = False
    if current_user:
        like_check = await db.execute(select(Like).where(Like.newsFeedId == post.id, Like.userId == current_user.id))
        is_liked = like_check.scalar_one_or_none() is not None
        
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results=format_post(
            post,
            author,
            is_liked=is_liked,
            total_likes=len(likes_cnt.scalars().all()),
            total_comments=len(comments_cnt.scalars().all())
        ),
        message="Post details loaded",
        exec_time=exec_time
    )

@router.post("/post/edit")
@router.put("/post/edit")
async def edit_post(payload: CreatePostRequest, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    if not payload.postId:
        return error_response("postId is required", code=400)
        
    stmt = select(Post).where(Post.id == int(payload.postId), Post.isDeleted == False)
    res = await db.execute(stmt)
    post = res.scalar_one_or_none()
    if not post:
        return error_response("Post not found", code=404)
        
    if payload.description is not None:
        post.description = payload.description
    if payload.postLayout is not None:
        post.postLayout = payload.postLayout
    if payload.imagesURLS is not None:
        post.imagesURLS = json.dumps(payload.imagesURLS) if isinstance(payload.imagesURLS, list) else str(payload.imagesURLS)
    if payload.videosURLS is not None:
        post.videosURLS = json.dumps(payload.videosURLS) if isinstance(payload.videosURLS, list) else str(payload.videosURLS)
    post.isEdited = True
    
    await db.commit()
    await db.refresh(post)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"id": post.id}, message="Post updated", exec_time=exec_time)

@router.delete("/post/delete")
@router.post("/post/delete")
async def delete_post(postId: Optional[int] = Query(None), payload: dict = None, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    p_id = postId or (payload.get("postId") if payload else None)
    if not p_id:
        return error_response("postId is required", code=400)
        
    stmt = select(Post).where(Post.id == int(p_id), Post.isDeleted == False)
    res = await db.execute(stmt)
    post = res.scalar_one_or_none()
    if not post:
        return error_response("Post not found", code=404)
        
    post.isDeleted = True
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"deleted": True}, message="Post deleted successfully", exec_time=exec_time)

@router.get("/post/getPostsByUserId")
@router.post("/post/getPostsByUserId")
async def get_posts_by_user_id(userId: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    u_id = userId or 1
    stmt = select(Post).where(Post.userId == int(u_id), Post.isDeleted == False).order_by(Post.id.desc())
    res = await db.execute(stmt)
    posts = res.scalars().all()
    
    u_stmt = select(User).where(User.id == int(u_id))
    u_res = await db.execute(u_stmt)
    author = u_res.scalar_one_or_none()
    
    results = [format_post(p, author) for p in posts]
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={
            "totalItems": len(results),
            "postList": results,
            "totalPages": 1,
            "currentPage": 1
        },
        message="User posts loaded",
        exec_time=exec_time
    )

@router.get("/post/getAllPosts")
@router.post("/post/getAllPosts")
async def get_all_posts(pageNo: int = 1, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(Post).where(Post.isDeleted == False).order_by(Post.id.desc())
    res = await db.execute(stmt)
    posts = res.scalars().all()
    
    formatted = []
    for p in posts:
        u_res = await db.execute(select(User).where(User.id == p.userId))
        author = u_res.scalar_one_or_none()
        formatted.append(format_post(p, author))
        
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={
            "totalItems": len(formatted),
            "postList": formatted,
            "totalPages": 1,
            "currentPage": pageNo
        },
        message="All posts loaded",
        exec_time=exec_time
    )
