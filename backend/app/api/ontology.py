"""知识本体 API —— 获取术式与步骤信息"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ..database import get_db
from ..models.procedure import Procedure, ProcedureStep
from ..schemas import ProcedureSchema, StepSchema

router = APIRouter()


@router.get("/procedures", response_model=list[ProcedureSchema])
async def list_procedures(db: AsyncSession = Depends(get_db)):
    """列出所有术式"""
    result = await db.execute(
        select(Procedure).options(selectinload(Procedure.steps))
    )
    procedures = result.scalars().all()
    return [ProcedureSchema.model_validate(p) for p in procedures]


@router.get("/procedures/{procedure_code}", response_model=ProcedureSchema)
async def get_procedure(procedure_code: str, db: AsyncSession = Depends(get_db)):
    """获取单个术式及其完整步骤树"""
    result = await db.execute(
        select(Procedure)
        .where(Procedure.code == procedure_code)
        .options(selectinload(Procedure.steps))
    )
    procedure = result.scalar_one_or_none()
    if not procedure:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="术式不存在")
    return ProcedureSchema.model_validate(procedure)


@router.get("/procedures/{procedure_code}/steps", response_model=list[StepSchema])
async def get_steps(procedure_code: str, db: AsyncSession = Depends(get_db)):
    """获取某个术式的步骤列表（扁平）"""
    result = await db.execute(
        select(ProcedureStep)
        .join(Procedure)
        .where(Procedure.code == procedure_code)
        .order_by(ProcedureStep.step_number)
    )
    steps = result.scalars().all()
    return [StepSchema.model_validate(s) for s in steps]
