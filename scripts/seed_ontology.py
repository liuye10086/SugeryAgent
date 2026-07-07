"""将 LC 知识本体 JSON 写入 PostgreSQL

使用方法：
    cd backend
    python -m scripts.seed_ontology
或：
    python scripts/seed_ontology.py
"""

import json
import asyncio
import sys
import os

# 确保能找到 backend 模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.procedure import Procedure, ProcedureStep


async def seed_lc_procedure(json_path: str):
    """读取 JSON 文件，写入数据库"""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    async with AsyncSessionLocal() as db:
        # 检查是否已存在
        result = await db.execute(
            select(Procedure).where(Procedure.code == data["code"])
        )
        existing = result.scalar_one_or_none()

        if existing:
            print(f"术式 {data['code']} 已存在，跳过")
            return

        # 创建术式
        procedure = Procedure(
            code=data["code"],
            name=data["name"],
            name_en=data.get("name_en"),
            approach=data.get("approach"),
            department=data.get("department"),
            complications=data.get("complications"),
            contraindications=data.get("contraindications"),
            preoperative_assessment=data.get("preoperative_assessment"),
        )
        db.add(procedure)
        await db.flush()

        # 创建步骤
        for step_data in data["steps"]:
            step = ProcedureStep(
                procedure_id=procedure.id,
                step_number=step_data["step_number"],
                code=step_data["code"],
                title=step_data["title"],
                key_points=step_data.get("key_points"),
                key_anatomy=step_data.get("key_anatomy"),
                instruments=step_data.get("instruments"),
                common_variations=step_data.get("common_variations"),
                expected_duration_seconds=step_data.get("expected_duration_seconds"),
            )
            db.add(step)

        await db.commit()
        print(f"✅ 术式 {data['code']}: {data['name']} 已入库，{len(data['steps'])} 个步骤")


async def main():
    file_path = os.path.join(
        os.path.dirname(__file__), "..", "data", "ontology", "lc_procedure.json"
    )
    file_path = os.path.abspath(file_path)
    print(f"读取: {file_path}")
    await seed_lc_procedure(file_path)


if __name__ == "__main__":
    asyncio.run(main())
