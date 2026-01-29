from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.app.services import run_search, health_check
from backend.app.schemas import SearchResponse, HealthResponse
from fastapi.responses import FileResponse
from backend.src.cloud.s3_manager import S3Manager
from backend.app.config import CACHE_IMAGES_DIR, S3_BUCKET, AWS_REGION, S3_GALAXY_PREFIX

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
def health():
    return health_check()


@router.post("/search", response_model=SearchResponse)
async def search_galaxy(file: UploadFile = File(...), k: int = 25):
    contents = await file.read()
    result = run_search(contents, file.filename, k)  # type: ignore
    return result


s3_manager = S3Manager(S3_BUCKET, AWS_REGION) #type:ignore


@router.get("/galaxy/image/{filename}")
def get_galaxy_image(filename: str):

    cached_path = CACHE_IMAGES_DIR / filename

    if cached_path.exists():
        return FileResponse(cached_path)

    s3_key = f"{S3_GALAXY_PREFIX}{filename}"

    if not s3_manager.exists(s3_key):
        raise HTTPException(status_code=404, detail="Galaxy image not found in S3")

    try:
        s3_manager.download(s3_key, cached_path)
        return FileResponse(cached_path)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))