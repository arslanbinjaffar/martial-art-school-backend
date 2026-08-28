from fastapi import APIRouter, Depends, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from collections import defaultdict
from typing import Optional
import time

from app.core.database import get_db
from app.core.response import success_response
from app.models.app_data import ScreenTranslationModel
from app.schemas.app_data import GetScreenTranslationRequest

router = APIRouter()

@router.post("/translation/getScreenTranslation")
@router.get("/translation/getScreenTranslation")
@router.post("/getScreenTranslation")
async def get_screen_translation(payload: Optional[GetScreenTranslationRequest] = Body(None), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(ScreenTranslationModel)
    res = await db.execute(stmt)
    translations_list = res.scalars().all()
    
    translations_grouped = defaultdict(list)
    for tr in translations_list:
        translations_grouped[tr.screenName].append({
            "id": str(tr.id),
            "screenName": tr.screenName,
            "labelKey": tr.labelKey,
            "en": tr.en,
            "es": tr.es,
            "pt": tr.pt,
            "ar": tr.ar,
            "ur": tr.ur
        })
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results=dict(translations_grouped),
        message="Translations retrieved successfully",
        exec_time=exec_time
    )
