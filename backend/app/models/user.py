"""用户、查询记录、反馈"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, Enum as SqlEnum
from sqlalchemy.orm import relationship
import enum

from .base import Base, TimestampMixin


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    STUDENT = "student"


class User(Base, TimestampMixin):
    """用户"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    role = Column(SqlEnum(UserRole), default=UserRole.STUDENT, nullable=False)
    display_name = Column(String(100))

    # 简化版：MVP 不接登录系统，用 username 区分即可
    # 迭代 2 再加密码哈希、token 等


class QueryIntent(str, enum.Enum):
    FULL_PROCEDURE = "full_procedure"   # 完整手术演示
    SINGLE_STEP = "single_step"         # 单步骤查询
    STEP_LIST = "step_list"             # 只看步骤列表
    KNOWLEDGE_QA = "knowledge_qa"       # 知识问答


class Query(Base, TimestampMixin):
    """用户查询记录"""
    __tablename__ = "queries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    query_text = Column(Text, nullable=False, comment="用户原始输入")
    intent = Column(SqlEnum(QueryIntent), comment="识别意图")
    procedure_id = Column(Integer, ForeignKey("procedures.id"), comment="匹配术式")

    # 结果
    result_video_oss_key = Column(String(500), comment="拼接视频 OSS key")
    step_directory = Column(String(5000), comment="步骤目录 JSON（章节锚点）")


class Feedback(Base, TimestampMixin):
    """用户反馈"""
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    query_id = Column(Integer, ForeignKey("queries.id"), nullable=False)

    overall_rating = Column(Integer, comment="整体评分 1-5")
    comment = Column(Text, comment="文字反馈")
