from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, date, time
from sqlalchemy.dialects import postgresql as psql

import sqlalchemy as sa
import typing as t
import uuid

from .base import Base, begin_connection
from enums import UserStatus


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(sa.BigInteger, nullable=True, unique=True)
    first_visit: Mapped[datetime] = mapped_column(sa.DateTime(), server_default=sa.func.now(), nullable=True)
    last_visit: Mapped[datetime] = mapped_column(sa.DateTime(), server_default=sa.func.now(), nullable=True)
    last_check_time: Mapped[datetime] = mapped_column(sa.DateTime(), nullable=True)
    full_name: Mapped[str] = mapped_column(sa.String(255), nullable=True)
    username: Mapped[str] = mapped_column(sa.String(255), nullable=True)
    phone: Mapped[str] = mapped_column(sa.String(255), nullable=True)
    plugin_hash: Mapped[str] = mapped_column(sa.String(255), unique=True)
    bind_hash: Mapped[str] = mapped_column(sa.String(255), unique=True)
    is_sub: Mapped[bool] = mapped_column(sa.Boolean, server_default=sa.false())
    is_tg_user: Mapped[bool] = mapped_column(sa.Boolean, server_default=sa.true())

    # emails = relationship("UserEmail", back_populates="user")
    # gc_ids = relationship("UserGetCourse", back_populates="user")

    @staticmethod
    def _get_hash():
        return uuid.uuid4().hex[:16]

    @classmethod
    async def add(cls, user_id: int, full_name: str, username: str) -> None:
        """Добавляет новую запись в таблицу users"""
        now = datetime.now()
        query = (
            psql.insert(cls)
            .values(
                first_visit=now,
                last_visit=now,
                user_id=user_id,
                full_name=full_name,
                username=username,
                plugin_hash=cls._get_hash(),
                bind_hash=cls._get_hash(),
            ).on_conflict_do_update(
                index_elements=[cls.user_id],
                set_={"full_name": full_name, 'username': username, 'last_visit': now}
            )
        )

        async with begin_connection() as conn:
            result = await conn.execute(query)
            await conn.commit()
            return result.inserted_primary_key[0]

    @classmethod
    async def add_by_bind(
            cls,
            bind_hash: str,
            user_id: int,
            full_name: str,
            username: str
    ) -> None:
        now = datetime.now()
        query = (
            sa.insert(cls)
            .values(
                first_visit=now,
                last_visit=now,
                user_id=user_id,
                full_name=full_name,
                username=username,
                plugin_hash=cls._get_hash(),
                bind_hash=bind_hash,
            )
        )

        async with begin_connection() as conn:
            result = await conn.execute(query)
            await conn.commit()
            return result.inserted_primary_key[0]

    @classmethod
    async def update(
            cls,
            user_id: int,
            by_pk: bool = False,  # обновляем по tg_id при False и по id при True
            tg_id: int = None,  # для добавления tg_id при его отсутствии
            full_name: str = None,
            username: str = None,
            last_check_time: datetime = None,
            is_sub: bool = None,
            plugin_hash: str = None,
            phone: str = None,
            # email: str = None,
    ) -> None:
        """Обновляет запись в таблице users"""

        if by_pk:
            query = sa.update(cls).where(cls.id == user_id)
        else:
            query = sa.update(cls).where(cls.user_id == user_id)

        if tg_id and by_pk:
            query = query.values(user_id=tg_id, is_tg_user=True)

        if full_name:
            query = query.values(full_name=full_name)

        if username:
            query = query.values(username=username)

        if last_check_time:
            query = query.values(last_check_time=last_check_time, is_sub=True)

        if is_sub is not None:
            query = query.values(is_sub=is_sub)

        if plugin_hash:
            query = query.values(plugin_hash=plugin_hash)

        if phone:
            query = query.values(phone=phone)

        # if email:
        #     query = query.values(email=email)

        async with begin_connection() as conn:
            await conn.execute(query)
            await conn.commit()

    @classmethod
    async def get_by_id(cls, user_id: int) -> t.Optional[t.Self]:
        """Возвращает строку по user_id"""

        query = sa.select(cls).where(cls.user_id == user_id)

        async with begin_connection() as conn:
            result = await conn.execute(query)

        return result.first()

    @classmethod
    async def get_by_bind_hash(cls, bind_hash: str) -> t.Optional[t.Self]:
        """Возвращает строку по user_id"""

        query = sa.select(cls).where(cls.bind_hash == bind_hash)

        async with begin_connection() as conn:
            result = await conn.execute(query)

        return result.first()

    @classmethod
    async def get_for_check_sub(cls) -> t.Optional[t.Self]:
        """Последнего проверенного пользователя"""

        query = sa.select(cls).where(cls.last_check_time.is_not(None), cls.is_sub).order_by(sa.desc(cls.last_check_time))
        async with begin_connection() as conn:
            result = await conn.execute(query)

        return result.first()

