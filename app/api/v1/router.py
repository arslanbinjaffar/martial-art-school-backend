from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    otp,
    app_data,
    translations,
    school,
    branch,
    franchise,
    post,
    story,
    newsfeed,
    user,
    professional,
    billing,
    media,
    classes,
    attendance,
    belts,
    super_admin,
    conferencing
)

api_router = APIRouter()

# Register all modules
api_router.include_router(auth.router, tags=["Authentication"])
api_router.include_router(otp.router, tags=["OTP & Password Reset"])
api_router.include_router(app_data.router, tags=["App Data & Configurations"])
api_router.include_router(translations.router, tags=["Screen Translations"])
api_router.include_router(school.router, tags=["Martial Arts Schools"])
api_router.include_router(branch.router, tags=["Branches & Dojos"])
api_router.include_router(franchise.router, tags=["Franchises"])
api_router.include_router(post.router, tags=["Posts"])
api_router.include_router(story.router, tags=["Stories"])
api_router.include_router(newsfeed.router, tags=["Newsfeed & Interactions"])
api_router.include_router(user.router, tags=["User Profiles & Admin"])
api_router.include_router(professional.router, tags=["Professionals"])
api_router.include_router(billing.router, tags=["Billing & Credit Cards"])
api_router.include_router(media.router, tags=["Media & File Uploads"])
api_router.include_router(classes.router, tags=["Martial Arts Classes & Timetable"])
api_router.include_router(attendance.router, tags=["Attendance & QR Kiosk"])
api_router.include_router(belts.router, tags=["Belt Progression & Grading"])
api_router.include_router(super_admin.router, tags=["Super Admin Platform Console"])
api_router.include_router(conferencing.router, tags=["Live Video Conferencing (Zoom/Meet/WebRTC)"])


