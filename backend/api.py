from fastapi import APIRouter, UploadFile, File
from backend.services import run_search, health_check
from backend.schemas import SearchResponse, HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health():
    return health_check()


@router.post("/search", response_model=SearchResponse)
async def search_galaxy(file: UploadFile = File(...), k: int = 25):
    contents = await file.read()
    result = run_search(contents, file.filename, k) # type: ignore
    return result
