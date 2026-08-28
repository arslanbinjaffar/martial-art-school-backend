from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
import json
import time

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional
from app.models.user import User
from app.models.social import Post, Story, Like, Comment
from app.schemas.social import LikeRequest, AddCommentRequest, EditCommentRequest
from app.api.v1.endpoints.post import format_post
from app.api.v1.endpoints.story import format_story

router = APIRouter()

@router.get("/newsfeed/getall")
@router.post("/newsfeed/getall")
@router.get("/getall")
@router.post("/getall")
async def get_newsfeed(
    pageNo: int = 1,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    
    # Query posts ordered by creation date descending
    stmt = select(Post).where(Post.isDeleted == False).order_by(Post.id.desc())
    res = await db.execute(stmt)
    posts = res.scalars().all()
    
    feed_items = []
    for post in posts:
        u_res = await db.execute(select(User).where(User.id == post.userId))
        author = u_res.scalar_one_or_none()
        
        # Likes count & user liked status
        likes_res = await db.execute(select(Like).where(Like.newsFeedId == post.id))
        all_likes = likes_res.scalars().all()
        is_liked = False
        if current_user:
            is_liked = any(l.userId == current_user.id for l in all_likes)
            
        # Comments count
        comms_res = await db.execute(select(Comment).where(Comment.newsFeedId == post.id, Comment.isDeleted == False))
        all_comments = comms_res.scalars().all()
        
        feed_items.append(
            format_post(
                post,
                author,
                is_liked=is_liked,
                total_likes=len(all_likes),
                total_comments=len(all_comments)
            )
        )
        
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={
            "totalItems": len(feed_items),
            "newsFeedList": feed_items,
            "totalPages": 1,
            "currentPage": pageNo
        },
        message="Newsfeed loaded successfully",
        exec_time=exec_time
    )

@router.get("/newsfeed/getstories")
@router.post("/newsfeed/getstories")
@router.get("/getstories")
@router.post("/getstories")
async def get_stories_feed(pageNo: int = 1, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(Story).where(Story.isDeleted == False).order_by(Story.id.desc())
    res = await db.execute(stmt)
    stories = res.scalars().all()
    
    formatted = []
    for story in stories:
        u_res = await db.execute(select(User).where(User.id == story.userId))
        user = u_res.scalar_one_or_none()
        formatted.append(format_story(story, user))
        
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={
            "totalItems": len(formatted),
            "storiesList": formatted,
            "totalPages": 1,
            "currentPage": pageNo
        },
        message="Stories loaded successfully",
        exec_time=exec_time
    )

@router.post("/newsfeed/like")
@router.post("/like")
async def toggle_like(
    payload: LikeRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    user_id = int(payload.userId) if payload.userId else (current_user.id if current_user else 1)
    
    stmt = select(Like).where(Like.newsFeedId == payload.newsFeedId, Like.userId == user_id)
    res = await db.execute(stmt)
    existing_like = res.scalar_one_or_none()
    
    if existing_like:
        await db.delete(existing_like)
        await db.commit()
        is_liked = False
        msg = "Post unliked"
    else:
        new_like = Like(newsFeedId=payload.newsFeedId, userId=user_id)
        db.add(new_like)
        await db.commit()
        is_liked = True
        msg = "Post liked"
        
    # Count total
    cnt_res = await db.execute(select(Like).where(Like.newsFeedId == payload.newsFeedId))
    total_likes = len(cnt_res.scalars().all())
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={"isLiked": is_liked, "totalLikes": total_likes, "newsFeedId": payload.newsFeedId},
        message=msg,
        exec_time=exec_time
    )

@router.get("/newsfeed/getlikes")
@router.get("/getlikes")
async def get_likes(newsFeedId: int = Query(...), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(Like).where(Like.newsFeedId == newsFeedId)
    res = await db.execute(stmt)
    likes = res.scalars().all()
    
    users = []
    for l in likes:
        u_res = await db.execute(select(User).where(User.id == l.userId))
        u = u_res.scalar_one_or_none()
        if u:
            users.append({
                "userId": u.id,
                "userName": u.userName,
                "firstName": u.firstName,
                "lastName": u.lastName,
                "profilePicture": u.profilePictureURL or ""
            })
            
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={"totalLikes": len(users), "users": users},
        message="Likes loaded",
        exec_time=exec_time
    )

@router.post("/newsfeed/addcomment")
@router.post("/addcomment")
async def add_comment(
    payload: AddCommentRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    user_id = int(payload.userId) if payload.userId else (current_user.id if current_user else 1)
    
    comment = Comment(
        newsFeedId=payload.newsFeedId,
        userId=user_id,
        parentCommentId=payload.parentCommentId,
        comment=payload.comment
    )
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    
    u_res = await db.execute(select(User).where(User.id == user_id))
    user = u_res.scalar_one_or_none()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={
            "commentId": comment.id,
            "id": comment.id,
            "newsFeedId": comment.newsFeedId,
            "userId": comment.userId,
            "comment": comment.comment,
            "parentCommentId": comment.parentCommentId,
            "userName": user.userName if user else "user",
            "userFirstName": user.firstName if user else "",
            "userLastName": user.lastName if user else "",
            "profilePicture": user.profilePictureURL if user else "",
            "createdDateTime": comment.createdDateTime.isoformat()
        },
        message="Comment added successfully",
        exec_time=exec_time
    )

@router.post("/newsfeed/editcomment")
@router.put("/newsfeed/editcomment")
async def edit_comment(payload: EditCommentRequest, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(Comment).where(Comment.id == payload.commentId, Comment.isDeleted == False)
    res = await db.execute(stmt)
    c = res.scalar_one_or_none()
    if not c:
        return error_response("Comment not found", code=404)
        
    c.comment = payload.comment
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"id": c.id}, message="Comment updated", exec_time=exec_time)

@router.get("/newsfeed/getAllComments")
@router.get("/getAllComments")
async def get_all_comments(newsFeedId: int = Query(...), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(Comment).where(Comment.newsFeedId == newsFeedId, Comment.isDeleted == False).order_by(Comment.id.asc())
    res = await db.execute(stmt)
    comments = res.scalars().all()
    
    results = []
    for c in comments:
        u_res = await db.execute(select(User).where(User.id == c.userId))
        u = u_res.scalar_one_or_none()
        results.append({
            "commentId": c.id,
            "id": c.id,
            "newsFeedId": c.newsFeedId,
            "userId": c.userId,
            "comment": c.comment,
            "parentCommentId": c.parentCommentId,
            "userName": u.userName if u else "user",
            "userFirstName": u.firstName if u else "",
            "userLastName": u.lastName if u else "",
            "profilePicture": u.profilePictureURL if u else "",
            "createdDateTime": c.createdDateTime.isoformat() if c.createdDateTime else ""
        })
        
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=results, message="Comments loaded", exec_time=exec_time)

@router.delete("/newsfeed/deletecomment")
@router.post("/newsfeed/deletecomment")
async def delete_comment(commentId: Optional[int] = Query(None), payload: dict = None, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    c_id = commentId or (payload.get("commentId") if payload else None)
    if not c_id:
        return error_response("commentId is required", code=400)
        
    stmt = select(Comment).where(Comment.id == int(c_id), Comment.isDeleted == False)
    res = await db.execute(stmt)
    c = res.scalar_one_or_none()
    if not c:
        return error_response("Comment not found", code=404)
        
    c.isDeleted = True
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"deleted": True}, message="Comment deleted", exec_time=exec_time)
