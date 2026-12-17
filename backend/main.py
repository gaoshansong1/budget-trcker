from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
  CORSMiddleware,
  allow_origins=["*"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

# 用一个列表假装数据库，每一笔账单是一个字典
records = [
  {"id": 1, "title": "午饭", "amount": 25.5, "type": "expense", "category": "餐饮"},
  {"id": 2, "title": "工资", "amount": 8000, "type": "income", "category": "工资"},
  {"id": 3, "title": "电影票", "amount": 50, "type": "expense", "category": "娱乐"},
  {"id": 4, "title": "出租车", "amount": 30, "type": "expense", "category": "交通"},
  {"id": 5, "title": "股票分红", "amount": 200, "type": "income", "category": "投资"},
  {"id": 6, "title": "书籍", "amount": 120, "type": "expense", "category": "教育"},
  {"id": 7, "title": "房租", "amount": 3000, "type": "expense", "category": "住房"},
  {"id": 8, "title": "兼职收入", "amount": 500, "type": "income", "category": "兼职"},
]


class RecordCreate(BaseModel):
  title: str
  amount: float
  type: str
  category: str


@app.get("/")
def home():
  return {"message": "记账本后端启动成功！"}


@app.get("/records")
def get_records():
  return records


@app.post("/records")
def create_record(record: RecordCreate):
  new_record = {
    "id": len(records) + 1,
    "title": record.title,
    "amount": record.amount,
    "type": record.type,
    "category": record.category,
  }
  records.append(new_record)
  return new_record
