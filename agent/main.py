from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from database import init_db, close_pool, get_pool
from seed import seed_database
from routers import alerts, compliance, ratio

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    pool = await get_pool()
    async with pool.acquire() as conn:
        count = await conn.fetchval("SELECT COUNT(*) FROM centers")
        if count == 0:
            print("No data found — seeding demo center...")
            await seed_database(conn)
    yield
    # Shutdown
    await close_pool()


app = FastAPI(title="ChildcareOS API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3010"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(alerts.router, prefix="/api")
from routers import dashboard
app.include_router(dashboard.router, prefix="/api")
app.include_router(compliance.router, prefix="/api")
app.include_router(ratio.router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/seed")
async def reseed():
    pool = await get_pool()
    async with pool.acquire() as conn:
        # Clear existing data in dependency order
        await conn.execute("DELETE FROM alerts")
        await conn.execute("DELETE FROM daily_reports")
        await conn.execute("DELETE FROM attendance")
        await conn.execute("DELETE FROM staff_attendance")
        await conn.execute("DELETE FROM certifications")
        await conn.execute("DELETE FROM children")
        await conn.execute("DELETE FROM staff")
        await conn.execute("DELETE FROM rooms")
        await conn.execute("DELETE FROM centers")
        await seed_database(conn)
    return {"seeded": True, "message": "Sunshine Learning Center created"}
