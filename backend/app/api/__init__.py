"""API 路由聚合"""

from fastapi import APIRouter
from . import ontology, upload, review, query, feedback

api_router = APIRouter(prefix="/api")

api_router.include_router(ontology.router, tags=["知识本体"])
api_router.include_router(upload.router, tags=["视频上传"])
api_router.include_router(review.router, tags=["管理员审核"])
api_router.include_router(query.router, tags=["用户查询"])
api_router.include_router(feedback.router, tags=["用户反馈"])
