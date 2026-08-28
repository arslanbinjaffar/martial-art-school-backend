from pydantic import BaseModel
from typing import Optional, List, Any, Union

class CreatePostRequest(BaseModel):
    postId: Optional[Union[int, str]] = None
    userId: Optional[Union[int, str]] = None
    description: Optional[str] = ""
    postLayout: Optional[int] = 1
    imagesURLS: Optional[Union[List[str], str]] = None
    videosURLS: Optional[Union[List[str], str]] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    turnOffCommenting: Optional[bool] = False
    hideLikesAndViewsCounts: Optional[bool] = False

class CreateStoryRequest(BaseModel):
    storyId: Optional[Union[int, str]] = None
    userId: Optional[Union[int, str]] = None
    storyText: Optional[str] = ""
    imagesURLS: Optional[Union[List[str], str]] = None
    videosURLS: Optional[Union[List[str], str]] = None
    address: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class LikeRequest(BaseModel):
    newsFeedId: int
    userId: Optional[Union[int, str]] = None

class AddCommentRequest(BaseModel):
    newsFeedId: int
    userId: Optional[Union[int, str]] = None
    comment: str
    parentCommentId: Optional[int] = None

class EditCommentRequest(BaseModel):
    commentId: int
    comment: str

class FollowRequest(BaseModel):
    userId: Optional[Union[int, str]] = None
    followingId: Optional[Union[int, str]] = None
    followTo: Optional[Union[int, str]] = None
