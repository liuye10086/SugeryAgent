"""管理员审核 API"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..database import get_db
from ..models.video import VideoSource
from ..models.review import Review, SegmentationResult
from ..schemas import ReviewDetail, SegmentInfo, SegmentAdjustment

router = APIRouter()


@router.get("/reviews/pending", response_model=list[ReviewDetail])
async def list_pending_reviews(db: AsyncSession = Depends(get_db)):
    """列出待审核的视频"""
    # 简化版：查所有 pending_review 状态的视频
    result = await db.execute(
        select(VideoSource).where(VideoSource.status == "pending_review")
    )
    videos = result.scalars().all()

    reviews = []
    for v in videos:
        seg_result = await db.execute(
            select(SegmentationResult).where(
                SegmentationResult.video_id == v.id,
                SegmentationResult.is_boundary == True,
            ).order_by(SegmentationResult.segment_start)
        )
        segments = seg_result.scalars().all()

        reviews.append(ReviewDetail(
            review_id=v.id,
            video_id=v.id,
            video_url="",  # TODO: 生成 OSS 签名 URL
            procedure_name="",
            status="pending_review",
            segments=[SegmentInfo(
                id=s.id,
                step_code=s.segment_step_code or s.predicted_step or "",
                step_title="",
                start_time=s.segment_start or 0,
                end_time=s.segment_end or 0,
                confidence=s.confidence or "medium",
                segment_start=s.segment_start,
                segment_end=s.segment_end,
            ) for s in segments],
            auto_approved_count=sum(1 for s in segments if s.review_status == "auto_approved"),
            manual_review_count=sum(1 for s in segments if s.review_status != "auto_approved"),
        ))

    return reviews


@router.put("/reviews/segments/{segment_id}")
async def adjust_segment(
    segment_id: int,
    adjustment: SegmentAdjustment,
    db: AsyncSession = Depends(get_db),
):
    """管理员调整步骤边界"""
    result = await db.execute(
        select(SegmentationResult).where(SegmentationResult.id == segment_id)
    )
    seg = result.scalar_one_or_none()
    if not seg:
        raise HTTPException(status_code=404, detail="片段不存在")

    if adjustment.new_start is not None:
        seg.admin_adjusted_start = adjustment.new_start
    if adjustment.new_end is not None:
        seg.admin_adjusted_end = adjustment.new_end

    return {"message": "边界已更新", "segment_id": segment_id}
