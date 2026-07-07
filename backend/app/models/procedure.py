"""术式与步骤知识本体"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship

from .base import Base, TimestampMixin


class Procedure(Base, TimestampMixin):
    """术式定义（如：腹腔镜胆囊切除术）"""
    __tablename__ = "procedures"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(20), unique=True, nullable=False, index=True, comment="术式编码，如 LC-001")
    name = Column(String(100), nullable=False, comment="术式名称")
    name_en = Column(String(100), comment="英文名称")
    approach = Column(String(50), comment="入路：开放/腹腔镜/机器人")
    department = Column(String(50), comment="科室：普外科/肝胆外科")
    complications = Column(JSON, comment="常见并发症列表")
    contraindications = Column(JSON, comment="禁忌症列表")
    preoperative_assessment = Column(JSON, comment="术前评估项")

    steps = relationship("ProcedureStep", back_populates="procedure", order_by="ProcedureStep.step_number")

    def __repr__(self):
        return f"<Procedure {self.code}: {self.name}>"


class ProcedureStep(Base, TimestampMixin):
    """术式步骤（支持树形结构：parent_step_id 自引用）"""
    __tablename__ = "procedure_steps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    procedure_id = Column(Integer, ForeignKey("procedures.id", ondelete="CASCADE"), nullable=False, index=True)
    parent_step_id = Column(Integer, ForeignKey("procedure_steps.id", ondelete="SET NULL"), nullable=True, comment="父步骤 ID，支持子步骤")

    step_number = Column(Integer, nullable=False, comment="步骤序号")
    code = Column(String(20), nullable=False, comment="步骤编码，如 LC-003")
    title = Column(String(200), nullable=False, comment="步骤名称")
    description = Column(Text, comment="步骤描述")

    # 结构化教学信息
    key_points = Column(JSON, comment="操作要点")
    key_anatomy = Column(JSON, comment="关键解剖结构")
    instruments = Column(JSON, comment="常用器械")
    common_variations = Column(JSON, comment="常见变异")
    expected_duration_seconds = Column(Integer, comment="预计耗时（秒）")

    procedure = relationship("Procedure", back_populates="steps")
    children = relationship("ProcedureStep", backref="parent", remote_side=[id])

    def __repr__(self):
        return f"<ProcedureStep {self.code}: {self.title}>"
