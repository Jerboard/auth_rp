from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, date, time
from sqlalchemy.dialects import postgresql as psql

import sqlalchemy as sa
import typing as t

from .base import Base, begin_connection


class Tariff(Base):
    __tablename__ = "tariffs"

    id: Mapped[int] = mapped_column(sa.BigInteger, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(), server_default=sa.func.now())
    updated_at: Mapped[datetime] = mapped_column(sa.DateTime(), server_default=sa.func.now())
    plugin_id: Mapped[int] = mapped_column(sa.Integer)
    name: Mapped[str] = mapped_column(sa.String)
    price: Mapped[float] = mapped_column(sa.Integer)
    # duration: Mapped[int] = mapped_column(sa.Integer)
    is_corporate: Mapped[bool] = mapped_column(sa.Boolean, server_default=sa.false())
    is_active: Mapped[bool] = mapped_column(sa.Boolean, server_default=sa.true())

    @classmethod
    async def get_plugin_tariffs(cls, plugin_id: int) -> t.Optional[list[t.Self]]:
        """Возвращает все тарифы для плагина"""

        query = sa.select(cls).where(cls.is_active, cls.plugin_id == plugin_id)

        async with begin_connection() as conn:
            result = await conn.execute(query)

        return result.all()
