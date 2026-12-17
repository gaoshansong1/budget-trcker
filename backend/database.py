from sqlalchemy import Float, String, create_engine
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


# 4. 如果 budget.db 里还没有 records 表，自动创建它
Base.metadata.create_all(bind=engine)
