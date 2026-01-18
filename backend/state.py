from src.processor import FeatureExtractor
from src.retrieval import Retriever
from src.galaxy_catalog import GalaxyCatalog
from src.cloud.s3_manager import S3Manager
from backend.config import FAISS_INDEX_PATH, FAISS_META_PATH, S3_BUCKET


class AntarikshState:
    """
    Long-lived scientific state of the observatory.
    Loaded once when backend starts.
    """

    def __init__(self):
        self.extractor = None
        self.retriever = None
        self.catalog = None
        self.s3 = None

    def initialize(self):
        # Vision system
        self.extractor = FeatureExtractor()

        # Catalog brain
        self.catalog = GalaxyCatalog()

        # S3 bridge
        self.s3 = S3Manager(bucket_name=S3_BUCKET)

        # FAISS universe
        self.retriever = Retriever(
            feature_extractor=self.extractor,
            index_path=str(FAISS_INDEX_PATH),
            metadata_path=str(FAISS_META_PATH)
        )


# global singleton
antariksh_state = AntarikshState()
