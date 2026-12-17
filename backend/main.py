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


@app.get("/")
def home():
  return {"message": "记账本后端启动成功！"}


# 1. 查：从数据库表里查出所有账单
@app.get("/records")
def get_records():
  with SessionLocal() as db:
    return db.scalars(select(RecordDB)).all()


# 2. 增：创建一条 RecordDB 记录并保存到硬盘
@app.post("/records")
def create_record(record: RecordCreate):
  with SessionLocal() as db:
    new_record = RecordDB(
      title=record.title,
      amount=record.amount,
      type=record.type,
      category=record.category,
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
    db.commit()
    db.refresh(item)
    return item
