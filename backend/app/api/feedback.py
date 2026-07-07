"""用户反馈 API"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.user import Feedback
from ..schemas import FeedbackRequest, FeedbackResponse

router = APIRouter()


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(
    req: FeedbackRequest,
    db: AsyncSession = Depends(get_db),
):
    """提交评分反馈"""
    feedback = Feedback(
        user_id=req.user_id,
        query_id=req.query_id,
        overall_rating=req.overall_rating,
        comment=req.comment,
    )
    db.add(feedback)
    await db.flush()

    return FeedbackResponse(id=feedback.id, message="反馈已记录，感谢！")
