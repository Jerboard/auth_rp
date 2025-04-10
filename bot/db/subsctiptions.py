import sqlalchemy as sa
import typing as t
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base  # Базовый класс моделей SQLAlchemy


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[int] = mapped_column(sa.BigInteger, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(), server_default=sa.func.now())
    updated_at: Mapped[datetime] = mapped_column(sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now())

    user_hash: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    plugin_id: Mapped[int] = mapped_column(sa.ForeignKey("plugins.id", ondelete="SET NULL"), nullable=True)
    plugin: Mapped["Plugin"] = relationship("Plugin", back_populates="sub")

    plugin_internal_id: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    paid_email: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    is_corporate: Mapped[bool] = mapped_column(sa.Boolean, default=False)
    end_sub_time: Mapped[datetime] = mapped_column(sa.DateTime(), nullable=False)


    def __repr__(self):
        return f"<{self.user_hash} {self.plugin_internal_id} {self.end_sub_time}>"

    # @classmethod
    # async def get_sub(cls, session, user_hash: str, plugin_id: int) -> t.Optional["Subscription"]:
    #     """Получает подписку по user_hash и plugin_id"""
    #     result = await session.execute(
    #         sa.select(cls).where(cls.user_hash == user_hash, cls.plugin_id == plugin_id)
    #     )
    #     return result.scalars().first()
