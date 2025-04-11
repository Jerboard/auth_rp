from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, date, time
from sqlalchemy.dialects import postgresql as psql

import sqlalchemy as sa
import typing as t

from .base import Base, begin_connection
from enums import UserStatus


class UserEmail(Base):
    __tablename__ = "users_emails"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(), server_default=sa.func.now())
    user_id: Mapped[int] = mapped_column(sa.BigInteger())
    email: Mapped[str] = mapped_column(sa.String(255), unique=True)

    # user = relationship("User", back_populates="emails")

    @classmethod
    async def add(cls, user_id: int, email: str):
        now = datetime.now()
        query = sa.insert(cls).values(created_at=now, user_id=user_id, email=email)

        async with begin_connection() as conn:
            result = await conn.execute(query)
            await conn.commit()
            return result.inserted_primary_key[0]

    @classmethod
    async def get_one(cls, user_id: int) -> t.Optional[t.Self]:
        query = sa.select(cls).where(cls.user_id == user_id)

        async with begin_connection() as conn:
            result = await conn.execute(query)
        return result.first()
