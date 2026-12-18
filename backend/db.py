import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

_pool = None

async def init_db():
    global _pool
    _pool = await asyncpg.create_pool(os.getenv("DATABASE_URL"))
    async with _pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id),
                resource_group VARCHAR(255) NOT NULL,
                resources_scanned INTEGER,
                issues_found INTEGER,
                estimated_savings VARCHAR(255),
                analysis_result JSONB,
                status VARCHAR(50) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

async def get_pool():
    return _pool