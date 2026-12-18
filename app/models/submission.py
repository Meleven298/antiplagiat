from datetime import datetime
from sqlalchemy import String, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from typing import Optional

from app.database import Base
from app.models.user import User
from app.models.assignment import Assignment


class Submission(Base):
    __tablename__ = 'submission'

    submit_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    answer: Mapped[str] = mapped_column(Text)
    signature: Mapped[str] = mapped_column(Text)
    submitted_at: Mapped[datetime] = mapped_column(server_default=func.now())

    submitted_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey('user.id'))
    submitted_by: Mapped[Optional[User]] = relationship()

    assign_id: Mapped[Optional[int]] = mapped_column(ForeignKey('assignment.assign_id'))
    assign_for: Mapped[Optional[Assignment]] = relationship()