from fastapi import FastAPI
from contextlib import asynccontextmanager

from backend.api import router
from backend.state import antariksh_state
from backend.config import APP_NAME, APP_VERSION

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    antariksh_state.initialize()
    yield
    # Optional: add shutdown logic here if needed

app = FastAPI(
    title="Antariksh",
    version="V2.0",
    description="Antariksh — Galaxy Intelligence Observatory",
    lifespan=lifespan
)

app.include_router(router)

@app.get("/")
def root():
    return {"message": "Antariksh Observatory online 🌌"}
