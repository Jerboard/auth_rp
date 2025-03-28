from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased
from datetime import datetime

import sqlalchemy as sa
import typing as t

from .base import begin_connection
from . import Plugin, Subscription


class PluginSubRow(t.Protocol):
    plugin_id: int
    name: str
    # description: str
    is_corporate: bool
    end_sub_time: datetime


#
async def get_plugins_with_subscriptions(user_hash: str) -> tuple[PluginSubRow]:
    """Возвращает список активных плагинов с датой окончания подписки (если есть)"""

    # Алиас для удобства
    sub_alias = aliased(Subscription)

    query = (
        sa.select(
            Plugin.id.label('plugin_id'),
            Plugin.name,
            # Plugin.description,
            sub_alias.is_corporate,
            sub_alias.end_sub_time
        )
        .outerjoin(
            sub_alias,
            sa.and_(
                sub_alias.plugin_internal_id == Plugin.internal_id,
                sub_alias.user_hash == user_hash
            )
        )
        .where(Plugin.is_active.is_(True))
    )
    async with begin_connection() as conn:
        result = await conn.execute(query)

    return result.all()
