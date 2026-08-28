import pytest
import pytest_asyncio
from app.core.database import engine, Base, AsyncSessionLocal
from app.core.seed_data import seed_initial_data
import app.models  # ensure all models are registered with Base

@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    async with AsyncSessionLocal() as session:
        await seed_initial_data(session)
        
    yield
    
    # Teardown
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
