from fastapi import FastAPI
from contextlib import asynccontextmanager

from backend.app.api import router
from backend.app.state import antariksh_state
from backend.app.config import APP_NAME, APP_VERSION
from fastapi.middleware.cors import CORSMiddleware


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

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(router)

@app.get("/")
def root():
    return {"message": "Antariksh Observatory online 🌌"}
