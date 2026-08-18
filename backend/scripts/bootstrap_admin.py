"""
One-time bootstrap script — creates the FIRST admin account directly in the
database, bypassing the API (since the API now requires an existing admin
to create new official/admin accounts — a chicken-and-egg problem for the
very first one).

Run this ONCE, from the backend/ folder, with your venv activated:

    python scripts/bootstrap_admin.py

Then log in as this admin via POST /api/auth/login, and use that admin's
token to create official accounts via POST /api/auth/admin/users.
"""
import asyncio
import sys

sys.path.insert(0, ".")  # so `app.*` imports work when run from backend/

# IMPORTANT: import ALL models before running any query, so SQLAlchemy can
# resolve string-based relationship() references (e.g. User.farms -> "Farm").
# Same reasoning as app/db/init_db.py — mirrors that same import list.
from app.models import (  # noqa: F401
    ai_assessment,
    anomaly_flag,
    case_history,
    crop,
    evidence,
    farm,
    loss_report,
    refresh_token,
    user,
    weather_event,
)

from app.db.session import AsyncSessionLocal
from app.services.auth_service import create_user, get_user_by_phone


ADMIN_NAME = "System Admin"
ADMIN_PHONE = "+918355078410"  # CHANGE THIS to a real number before running
ADMIN_PASSWORD = "Passwordhai"  # CHANGE THIS before running


async def main():
    async with AsyncSessionLocal() as db:
        existing = await get_user_by_phone(db, ADMIN_PHONE)
        if existing:
            print(f"An account with phone {ADMIN_PHONE} already exists (role={existing.role}). Aborting.")
            return

        user = await create_user(
            db,
            name=ADMIN_NAME,
            phone=ADMIN_PHONE,
            password=ADMIN_PASSWORD,
            role="admin",
            language="en",
        )
        print(f"Created admin account: id={user.id}, phone={user.phone}")
        print("Log in via POST /api/auth/login with this phone + password, then")
        print("use the returned access_token to call POST /api/auth/admin/users")
        print("to create official accounts.")
        print()
        print("⚠️  Change ADMIN_PASSWORD immediately after first login, and delete")
        print("    or move this script out of version control if it contains real credentials.")


if __name__ == "__main__":
    asyncio.run(main())
