import asyncpg
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

pool = None

async def get_pool() -> asyncpg.Pool:
    global pool
    if pool is None:
        pool = await asyncpg.create_pool(
            dsn=os.environ["POSTGRES_URL"],
            min_size=2,
            max_size=10
        )
    return pool

async def init_db():
    """Run schema migrations on startup."""
    p = await get_pool()
    schema_path = Path(__file__).parent / "schema.sql"
    schema = schema_path.read_text()
    async with p.acquire() as conn:
        await conn.execute(schema)
    print("✓ Database schema initialized")

async def close_pool():
    global pool
    if pool:
        await pool.close()
        pool = None
