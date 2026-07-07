"""审核记录与 VLM 分割结果"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship

from .base import Base, TimestampMixin


class Review(Base, TimestampMixin):
    """管理员审核记录"""
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    video_id = Column(Integer, ForeignKey("video_sources.id"), nullable=False, unique=True)
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    status = Column(String(20), default="pending", comment="审核状态：pending/approved/rejected")
    auto_approved_count = Column(Integer, default=0, comment="高置信度自动采纳数")
    manual_review_count = Column(Integer, default=0, comment="需人工审核数")
    notes = Column(String(1000), comment="审核备注")


class SegmentationResult(Base, TimestampMixin):
    """VLM 每帧分类结果与最终合并后的步骤时间轴"""
    __tablename__ = "segmentation_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    video_id = Column(Integer, ForeignKey("video_sources.id"), nullable=False, index=True)

    # 帧级别结果（原始 VLM 输出）
    frame_timestamp = Column(Float, comment="帧时间戳（秒）")
    predicted_step = Column(String(10), comment="VLM 预测步骤标签")
    confidence = Column(String(20), comment="置信度：high/medium/low")
    confidence_score = Column(Float, comment="置信度数值 0-1")
    reasoning = Column(String(500), comment="VLM 推理依据")

    # 合并后的片段结果
    is_boundary = Column(Boolean, default=False, comment="是否为步骤边界")
    segment_start = Column(Float, comment="片段开始时间")
    segment_end = Column(Float, comment="片段结束时间")
    segment_step_code = Column(String(20), comment="合并后的步骤编码")

    # 审核状态
    review_status = Column(String(20), default="pending", comment="auto_approved/manual_review/resolved")
    admin_adjusted_start = Column(Float, comment="管理员调整后的开始时间")
    admin_adjusted_end = Column(Float, comment="管理员调整后的结束时间")

    video = relationship("VideoSource", back_populates="segmentation_results")
