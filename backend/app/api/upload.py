"""视频上传 API"""

from fastapi import APIRouter, UploadFile, File, Form, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
import os

from ..database import get_db
from ..models.video import VideoSource, VideoStatus
from ..models.procedure import Procedure
from ..schemas import VideoUploadResponse
from ..config import get_settings

router = APIRouter()
settings = get_settings()


@router.post("/videos/upload", response_model=VideoUploadResponse)
async def upload_video(
    file: UploadFile = File(...),
    procedure_code: str = Form(..., description="术式编码，如 LC-001"),
    surgeon: str = Form(None),
    surgery_date: str = Form(None),
    db: AsyncSession = Depends(get_db),
):
    """上传手术视频，返回 video_id，后台异步预处理"""
    # 校验术式存在
    result = await db.execute(
        select(Procedure).where(Procedure.code == procedure_code)
    )
    procedure = result.scalar_one_or_none()
    if not procedure:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=f"术式 {procedure_code} 不存在")

    # 保存到临时目录
    os.makedirs(settings.UPLOAD_TEMP_DIR, exist_ok=True)
    file_ext = os.path.splitext(file.filename or "video.mp4")[1]
    temp_filename = f"{uuid.uuid4()}{file_ext}"
    temp_path = os.path.join(settings.UPLOAD_TEMP_DIR, temp_filename)

    content = await file.read()
    with open(temp_path, "wb") as f:
        f.write(content)

    # 创建视频记录
    video = VideoSource(
        procedure_id=procedure.id,
        title=file.filename,
        surgeon=surgeon,
        surgery_date=surgery_date,
        original_filename=file.filename,
        status=VideoStatus.UPLOADED,
    )
    db.add(video)
    await db.flush()

    # TODO: 投递 Redis 预处理任务（转码 → VLM 分割 → 审核队列）
    # 当前阶段先返回，后续阶段接入异步任务
    # await redis_client.lpush("preprocessing_queue", str(video.id))

    return VideoUploadResponse(
        video_id=video.id,
        status=video.status.value,
        message=f"视频已上传，ID={video.id}，文件暂存于 {temp_path}",
    )
