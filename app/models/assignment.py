from datetime import datetime

from sqlalchemy import Integer, Text, String, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from typing import Optional

from app.database import Base
from app.models.user import User


class Assignment(Base):
    __tablename__ ='assignment'

    assign_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    requirements: Mapped[str] = mapped_column(Text)
    uploaded_at: Mapped[datetime] = mapped_column(server_default=func.now())
    deadline: Mapped[datetime]

    uploaded_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey('user.id'))
    uploaded_by: Mapped[Optional[User]] = relationship()