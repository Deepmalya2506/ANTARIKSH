from fastapi import APIRouter, UploadFile, File,  HTTPException
from backend.services import run_search, health_check
from backend.schemas import SearchResponse, HealthResponse
from fastapi.responses import FileResponse
from pathlib import Path
from backend.config import RAW_IMAGE_DIR, CACHE_IMAGE_DIR

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health():
    return health_check()


@router.post("/search", response_model=SearchResponse)
async def search_galaxy(file: UploadFile = File(...), k: int = 25):
    contents = await file.read()
    result = run_search(contents, file.filename, k) # type: ignore
    return result

@router.get("/galaxy/image/{filename}")
def get_galaxy_image(filename: str):

    # 1. check cache first
    cached = CACHE_IMAGE_DIR / filename
    if cached.exists():
        return FileResponse(cached)

    # 2. check local dataset
    local = RAW_IMAGE_DIR / filename
    if local.exists():
        return FileResponse(local)

    # 3. otherwise → later S3 fallback
    raise HTTPException(status_code=404, detail="Galaxy image not found")
