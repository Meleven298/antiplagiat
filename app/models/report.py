from datetime import datetime
from sqlalchemy import String, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from typing import Optional

from app.database import Base
from app.models.user import User


class Report(Base):
    __tablename__ = 'report'

    report_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    made_at: Mapped[datetime] = mapped_column(server_default=func.now())
    percent: Mapped[int] = mapped_column(default=0)

    made_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey('user.id'))
    check_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey('user.id'))

    made_by: Mapped[Optional[User]] = relationship(foreign_keys=[made_by_id])
    check_by: Mapped[Optional[User]] = relationship(foreign_keys=[check_by_id])