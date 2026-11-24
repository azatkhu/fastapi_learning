from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Users(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[String] = mapped_column(String, unique=True)
    password: Mapped[String] = mapped_column(String)
    role: Mapped[String] = mapped_column(String, default="user")
