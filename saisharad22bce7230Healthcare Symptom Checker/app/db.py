from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import Column, DateTime, Integer, Text
from sqlalchemy.ext.asyncio import AsyncAttrs, AsyncEngine, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(AsyncAttrs, DeclarativeBase):
    pass


class History(Base):
    __tablename__ = "history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    request_json: Mapped[str] = mapped_column(Text, nullable=False)
    response_json: Mapped[str] = mapped_column(Text, nullable=False)


async def init_db(database_url: str) -> tuple[AsyncEngine, async_sessionmaker]:
    engine: AsyncEngine = create_async_engine(database_url, future=True, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    return engine, session_factory


async def save_history(session_factory: async_sessionmaker, request: Dict[str, Any], response: Dict[str, Any]) -> int:
    async with session_factory() as session:
        record = History(
            created_at=datetime.utcnow(),
            request_json=json.dumps(request, ensure_ascii=False),
            response_json=json.dumps(response, ensure_ascii=False),
        )
        session.add(record)
        await session.commit()
        await session.refresh(record)
        return record.id


async def list_history(session_factory: async_sessionmaker, limit: int = 20) -> list[dict[str, Any]]:
    async with session_factory() as session:
        result = await session.execute(
            History.__table__.select().order_by(History.id.desc()).limit(limit)
        )
        rows = result.fetchall()
        items: list[dict[str, Any]] = []
        for row in rows:
            items.append(
                {
                    "id": row.id,
                    "created_at": row.created_at.isoformat() + "Z",
                    "request": json.loads(row.request_json),
                    "response": json.loads(row.response_json),
                }
            )
        return items
