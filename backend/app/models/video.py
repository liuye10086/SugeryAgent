"""视频素材与步骤片段"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum as SqlEnum
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
import enum

from .base import Base, TimestampMixin


class VideoStatus(str, enum.Enum):
    UPLOADED = "uploaded"        # 已上传，待处理
    TRANSCODING = "transcoding"  # 转码中
    SEGMENTING = "segmenting"    # VLM 分割中
    PENDING_REVIEW = "pending_review"  # 待管理员审核
    APPROVED = "approved"        # 已审核通过
    REJECTED = "rejected"        # 已驳回


class VideoSource(Base, TimestampMixin):
    """原始手术视频"""
    __tablename__ = "video_sources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    procedure_id = Column(Integer, ForeignKey("procedures.id"), nullable=False, index=True)

    title = Column(String(200), comment="视频标题")
    surgeon = Column(String(100), comment="主刀医师")
    surgery_date = Column(DateTime, comment="手术日期")
    approach = Column(String(50), comment="入路方式")

    # 文件信息
    original_filename = Column(String(500), comment="原始文件名")
    oss_key = Column(String(500), comment="OSS 存储 key（转码后）")
    duration_seconds = Column(Float, comment="视频时长（秒）")
    resolution = Column(String(20), comment="分辨率，如 1920x1080")

    # 状态
    status = Column(SqlEnum(VideoStatus), default=VideoStatus.UPLOADED, nullable=False, index=True)
    quality_report = Column(String(2000), comment="质量检测报告 JSON")
    error_message = Column(String(500), comment="处理失败原因")

    fragments = relationship("VideoFragment", back_populates="source_video")
    segmentation_results = relationship("SegmentationResult", back_populates="video")


class VideoFragment(Base, TimestampMixin):
    """切割后的步骤片段"""
    __tablename__ = "video_fragments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_video_id = Column(Integer, ForeignKey("video_sources.id"), nullable=False, index=True)
    step_id = Column(Integer, ForeignKey("procedure_steps.id"), nullable=False, index=True)

    # 时间戳
    start_time = Column(Float, nullable=False, comment="片段开始时间（秒）")
    end_time = Column(Float, nullable=False, comment="片段结束时间（秒）")

    # 文件
    oss_key = Column(String(500), comment="片段 OSS 存储 key")
    duration_seconds = Column(Float, comment="片段时长")

    # 基础质量评分（MVP 2 维，后续扩展到 6 维）
    clarity_score = Column(Float, comment="画面清晰度 0-10")
    completeness_score = Column(Float, comment="步骤完整性 0-10")

    # 语义向量（提前建，迭代 1 用）
    embedding = Column(Vector(1536), comment="步骤描述文本的向量嵌入")

    # 管理员标记
    review_status = Column(String(20), default="pending", comment="审核状态")
    quality_marking = Column(String(20), comment="管理员质量标记：good/fair/poor")
    is_approved = Column(String(20), default=False, comment="是否通过审核")

    # 引用计数
    usage_count = Column(Integer, default=0, comment="被选用的次数")

    source_video = relationship("VideoSource", back_populates="fragments")
