from sqlalchemy import delete, func, select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from bot.db.models import AllowedUser, Base, Download, User, utcnow


def make_engine(url: str) -> AsyncEngine:
    return create_async_engine(url)


def make_session_pool(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


async def init_db(engine: AsyncEngine) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def upsert_user(
    session: AsyncSession, user_id: int, username: str | None, full_name: str
) -> None:
    stmt = insert(User).values(
        id=user_id,
        username=username,
        full_name=full_name,
        created_at=utcnow(),
        last_seen_at=utcnow(),
    )
    stmt = stmt.on_conflict_do_update(
        index_elements=[User.id],
        set_={
            "username": username,
            "full_name": full_name,
            "last_seen_at": utcnow(),
        },
    )
    await session.execute(stmt)
    await session.commit()


async def add_download(
    session: AsyncSession,
    user_id: int,
    url: str,
    kind: str,
    height: int | None,
    status: str,
) -> None:
    session.add(
        Download(user_id=user_id, url=url, kind=kind, height=height, status=status)
    )
    await session.commit()


async def user_stats(session: AsyncSession, user_id: int) -> tuple[int, int]:
    total = await session.scalar(
        select(func.count()).select_from(Download).where(Download.user_id == user_id)
    )
    ok = await session.scalar(
        select(func.count())
        .select_from(Download)
        .where(Download.user_id == user_id, Download.status == "ok")
    )
    return total or 0, ok or 0


async def is_allowed(session: AsyncSession, user_id: int) -> bool:
    return await session.get(AllowedUser, user_id) is not None


async def allow_user(session: AsyncSession, user_id: int, added_by: int | None) -> None:
    stmt = insert(AllowedUser).values(
        user_id=user_id, added_by=added_by, created_at=utcnow()
    )
    await session.execute(stmt.on_conflict_do_nothing())
    await session.commit()


async def deny_user(session: AsyncSession, user_id: int) -> bool:
    result = await session.execute(
        delete(AllowedUser).where(AllowedUser.user_id == user_id)
    )
    await session.commit()
    return result.rowcount > 0


async def list_allowed(session: AsyncSession) -> list[int]:
    rows = await session.scalars(
        select(AllowedUser.user_id).order_by(AllowedUser.created_at)
    )
    return list(rows)
