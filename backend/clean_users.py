import asyncio
from app.db.session import async_engine
from sqlalchemy import text

async def clean():
    phones = ('demo_farmer_001', 'demo_official_001', '+919876543210')
    async with async_engine.begin() as conn:
        result = await conn.execute(
            text("DELETE FROM users WHERE phone = ANY(:phones) RETURNING phone, role"),
            {"phones": list(phones)}
        )
        rows = result.fetchall()
        print("Deleted users:", rows)

        # Also verify what's left
        remaining = await conn.execute(text("SELECT phone, role FROM users ORDER BY created_at DESC LIMIT 10"))
        print("Remaining users:", remaining.fetchall())

asyncio.run(clean())
