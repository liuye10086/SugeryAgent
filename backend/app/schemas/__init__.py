from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# ── 术式 / 步骤 ──

class StepSchema(BaseModel):
    """步骤输出"""
    id: int
    procedure_id: int
    step_number: int
    code: str
    title: str
    description: Optional[str] = None
    key_points: Optional[list[str]] = None
    key_anatomy: Optional[list[str]] = None
    instruments: Optional[list[str]] = None
    common_variations: Optional[list[str]] = None
    expected_duration_seconds: Optional[int] = None
    children: Optional[list["StepSchema"]] = None

    class Config:
        from_attributes = True


class ProcedureSchema(BaseModel):
    """术式输出"""
    id: int
    code: str
    name: str
    name_en: Optional[str] = None
    approach: Optional[str] = None
    department: Optional[str] = None
    complications: Optional[list[str]] = None
    contraindications: Optional[list[str]] = None
    preoperative_assessment: Optional[list[str]] = None
    steps: list[StepSchema] = []

    class Config:
        from_attributes = True


# ── 视频上传 ──

class VideoUploadResponse(BaseModel):
    video_id: int
    status: str
    message: str


# ── 审核 ──

class SegmentInfo(BaseModel):
    id: int
    step_code: str
    step_title: str
    start_time: float
    end_time: float
    confidence: str  # high / medium / low
    segment_start: Optional[float] = None
    segment_end: Optional[float] = None


class ReviewDetail(BaseModel):
    review_id: int
    video_id: int
    video_url: str
    procedure_name: str
    status: str
    segments: list[SegmentInfo]
    auto_approved_count: int
    manual_review_count: int


class SegmentAdjustment(BaseModel):
    """管理员调整步骤边界"""
    segment_id: int
    new_start: Optional[float] = None
    new_end: Optional[float] = None


# ── 查询 ──

class QueryRequest(BaseModel):
    query_text: str
    user_id: Optional[int] = None


class StepChapter(BaseModel):
    """视频章节锚点"""
    step_number: int
    step_title: str
    start_time: float   # 视频内时间戳（秒）
    is_missing: bool = False  # 素材缺失标记


class QueryResponse(BaseModel):
    query_id: int
    intent: str
    procedure_name: str
    video_url: Optional[str] = None
    step_directory: list[StepChapter]
    processing: bool = False  # 还在拼接中
    message: Optional[str] = None


# ── 反馈 ──

class FeedbackRequest(BaseModel):
    user_id: int
    query_id: int
    overall_rating: int  # 1-5
    comment: Optional[str] = None


class FeedbackResponse(BaseModel):
    id: int
    message: str


# ── 通用 ──

class HealthResponse(BaseModel):
    status: str
    version: str
