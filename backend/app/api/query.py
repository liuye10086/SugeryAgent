"""用户查询 API"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..database import get_db
from ..models.user import Query, QueryIntent
from ..models.procedure import Procedure
from ..schemas import QueryRequest, QueryResponse, StepChapter

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def process_query(
    req: QueryRequest,
    db: AsyncSession = Depends(get_db),
):
    """处理用户查询，返回拼接视频 + 步骤目录"""
    # TODO 阶段 3：接入 DeepSeek 意图识别 + 片段检索 + 视频拼接
    #   MVP 阶段先返回占位响应

    query = Query(
        user_id=req.user_id or 1,
        query_text=req.query_text,
        intent=QueryIntent.STEP_LIST,
    )
    db.add(query)
    await db.flush()

    return QueryResponse(
        query_id=query.id,
        intent="step_list",
        procedure_name="腹腔镜胆囊切除术",
        video_url=None,
        step_directory=[],
        processing=True,
        message="查询已收到。视频拼接功能将在阶段 3 实现。当前可先查看步骤列表：GET /api/procedures/LC-001/steps",
    )
