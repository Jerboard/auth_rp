from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, date, time
from sqlalchemy.dialects import postgresql as psql

import sqlalchemy as sa
import typing as t

from .base import Base, begin_connection


class Plugin(Base):
    __tablename__ = "plugins"
    __table_args__ = {"extend_existing": True}

    id: Mapped[int] = mapped_column(sa.BigInteger, primary_key=True, autoincrement=True)
    internal_id: Mapped[int] = mapped_column(sa.BigInteger, unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(), server_default=sa.func.now())
    updated_at: Mapped[datetime] = mapped_column(sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now())
    name: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    base_settings: Mapped[str] = mapped_column(sa.Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(sa.Boolean, server_default=sa.true(), nullable=False)

    # Реляции
    tariffs: Mapped[list["Tariff"]] = relationship("Tariff", back_populates="plugin")
    sub: Mapped[list["Subscription"]] = relationship("Subscription", back_populates="plugin")

