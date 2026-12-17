from datetime import date

from sqlalchemy import Float, String, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

# 1. 连接数据库：数据会保存在当前目录的 budget.db 文件里
engine = create_engine(
    "sqlite:///./budget.db",
    connect_args={"check_same_thread": False},  # SQLite 固定写法
)

# 2. 会话工厂：以后每次读写数据库，用它打开一个连接窗口
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


# 3. 定义数据表结构（就像画一张 Excel 表的表头）
class RecordDB(Base):
    __tablename__ = "records"  # 数据库里的表名

    id: Mapped[int] = mapped_column(primary_key=True)  # 主键，数据库自动生成 1, 2, 3...
    title: Mapped[str] = mapped_column(String(100))
    amount: Mapped[float] = mapped_column(Float)
    type: Mapped[str] = mapped_column(String(20))
    category: Mapped[str] = mapped_column(String(50))
    # 新增记账日期（格式如 "2026-12-17"），不传时默认当天
    record_date: Mapped[str] = mapped_column(
        String(20), default=lambda: date.today().isoformat()
    )


# 4. 如果 budget.db 里还没有 records 表，自动创建它
Base.metadata.create_all(bind=engine)


# 5. 平滑升级已有数据库：如果旧表里还没有 record_date 列，自动补上且不丢旧数据
with engine.begin() as conn:
    columns = [row[1] for row in conn.execute(text("PRAGMA table_info(records)"))]
    if "record_date" not in columns:
        today = date.today().isoformat()
        conn.execute(
            text(f"ALTER TABLE records ADD COLUMN record_date VARCHAR(20) DEFAULT '{today}'")
        )
        conn.execute(
            text("UPDATE records SET record_date = :today WHERE record_date IS NULL"),
            {"today": today},
        )

