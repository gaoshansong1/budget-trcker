from datetime import date

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import select

from database import RecordDB, SessionLocal

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RecordCreate(BaseModel):
    title: str
    amount: float
    type: str
    category: str
    # 可选日期（格式 "YYYY-MM-DD"），不传默认今天
    record_date: str | None = None


@app.get("/")
def home():
    return {"message": "记账本后端启动成功！"}


# 1. 查：获取账单列表，支持按月份筛选（如 /records?month=2026-12）
@app.get("/records")
def get_records(month: str | None = None):
    with SessionLocal() as db:
        stmt = select(RecordDB).order_by(RecordDB.record_date.desc(), RecordDB.id.desc())
        if month:
            stmt = stmt.where(RecordDB.record_date.startswith(month))
        return db.scalars(stmt).all()


# 2. 增：创建一条 RecordDB 记录并保存到硬盘
@app.post("/records")
def create_record(record: RecordCreate):
    with SessionLocal() as db:
        new_record = RecordDB(
            title=record.title,
            amount=record.amount,
            type=record.type,
            category=record.category,
            record_date=record.record_date or date.today().isoformat(),
        )
        db.add(new_record)
        db.commit()  # 真正写入 budget.db 文件（相当于按 Ctrl+S 保存）
        db.refresh(new_record)  # 把数据库自动生成的 id 同步回对象里
        return new_record


# 3. 删：按 id 找到那条记录并删除
@app.delete("/records/{record_id}")
def delete_record(record_id: int):
    with SessionLocal() as db:
        item = db.get(RecordDB, record_id)  # 一行代码按主键查找，不用再写 for 循环！
        if not item:
            raise HTTPException(status_code=404, detail="找不到这条账单")
        db.delete(item)
        db.commit()
        return {"message": "删除成功"}


# 4. 改：按 id 找到记录，修改字段并提交保存
@app.put("/records/{record_id}")
def update_record(record_id: int, record: RecordCreate):
    with SessionLocal() as db:
        item = db.get(RecordDB, record_id)
        if not item:
            raise HTTPException(status_code=404, detail="找不到这条账单")
        item.title = record.title
        item.amount = record.amount
        item.type = record.type
        item.category = record.category
        if record.record_date:
            item.record_date = record.record_date
        db.commit()
        db.refresh(item)
        return item


# 5. 统计：按月份汇总总收入和总支出（供前端柱状图使用）
@app.get("/stats/monthly")
def get_monthly_stats():
    with SessionLocal() as db:
        all_records = db.scalars(select(RecordDB)).all()

    summary: dict[str, dict[str, float]] = {}
    for item in all_records:
        month = (item.record_date or date.today().isoformat())[:7]  # 截取 "YYYY-MM"
        if month not in summary:
            summary[month] = {"income": 0.0, "expense": 0.0}
        if item.type == "income":
            summary[month]["income"] += item.amount
        else:
            summary[month]["expense"] += item.amount

    # 按月份从小到大排序返回给前端画图
    return [
        {
            "month": m,
            "income": round(summary[m]["income"], 2),
            "expense": round(summary[m]["expense"], 2),
        }
        for m in sorted(summary.keys())
    ]

