from __future__ import annotations

from typing import TYPE_CHECKING

import asyncio
from pathlib import Path
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from alembic.runtime.migration import MigrationContext
from sqlalchemy import create_engine

if TYPE_CHECKING:
    from asyncio import AbstractEventLoop
    from sqlalchemy import Engine


def make_alembic_config(db_url: str) -> Config:
    cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", db_url)
    return cfg


def is_upgrade_needed(cfg: Config) -> bool:
    script: ScriptDirectory = ScriptDirectory.from_config(cfg)
    engine: Engine = create_engine(cfg.get_main_option("sqlalchemy.url"))

    try:
        with engine.connect() as connection:
            context: MigrationContext = MigrationContext.configure(connection)
            db_rev: str | None = context.get_current_revision()
            head_rev: str | None = script.get_current_head()
            print(f"[Alembic] DB revision: {db_rev}, head revision: {head_rev}")
            return db_rev != head_rev
    finally:
        engine.dispose()


async def upgrade_head(db_url: str) -> None:
    cfg: Config = make_alembic_config(db_url)

    if not is_upgrade_needed(cfg):
        print("[Alembic] ✅ Database is already up-to-date.")
        return

    print(f"[Alembic] ⏳ Running upgrade to head")
    loop: AbstractEventLoop = asyncio.get_running_loop()
    try:
        await loop.run_in_executor(None, lambda: command.upgrade(cfg, "head"))
        print("[Alembic] ✅ Upgrade to head complete.")
    except Exception as e:
        print(f"[Alembic] ❌ Upgrade failed: {e}")
        raise
