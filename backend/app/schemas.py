from pydantic import BaseModel
from typing import List, Optional, Dict


class GalaxyProfile(BaseModel):
    ra: float
    dec: float
    gz2_class: str


class GalaxyResult(BaseModel):
    filename: str
    similarity: float
    cataloged: bool
    profile: Optional[Dict]


class SearchResponse(BaseModel):
    query_image: str
    results: List[GalaxyResult]
    neighborhood: Dict


class HealthResponse(BaseModel):
    status: str
    indexed_galaxies: int
