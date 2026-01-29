import os
import json
import faiss
import numpy as np
from torch.utils.data import DataLoader
from typing import List, Tuple, Optional
from datetime import datetime
from backend.utils.logger import logger
from backend.src.processor import FeatureExtractor, LoadData
from backend.src.galaxy_catalog import GalaxyCatalog
from backend.src.cloud.s3_manager import S3Manager
from pathlib import Path


class Retriever:
    def __init__(self,
                 feature_extractor: Optional[FeatureExtractor] = None,
                 index_path: Optional[str] = None,
                 metadata_path: Optional[str] = None,
                 n_regions: int = 100,
                 nprobe: int = 10):

        self.feature_extractor = feature_extractor or FeatureExtractor()
        self.catalog = GalaxyCatalog()
        self.feature_dim = self.feature_extractor.feature_dim
        self.s3 = S3Manager(bucket="antariksh-galaxies-standard", region="ap-south-1")
        self.cache_dir = Path("cache/s3_images")

        self.n_regions = n_regions
        self.nprobe = nprobe
        self.metadata = {}

        logger.info(f"Initializing CBIR engine | dim={self.feature_dim}")

        if (index_path and metadata_path):
            self.load(index_path, metadata_path)
        else:
            logger.info(f"Creating FAISS IVF index | regions={n_regions}")
            self.quantizer = faiss.IndexFlatIP(self.feature_dim) 

            ivf = faiss.IndexIVFFlat(
                self.quantizer,
                self.feature_dim,
                self.n_regions,
                faiss.METRIC_INNER_PRODUCT
            )

            self.index = faiss.IndexIDMap(ivf)
            faiss.extract_index_ivf(self.index).nprobe = self.nprobe

    def index_images(self, s3_prefix: str, batch_size: int, num_workers: int):

        logger.info(f"Indexing galaxies from S3: {s3_prefix}")

        s3_keys = self.s3.list_files(s3_prefix)

        if len(s3_keys) == 0:
            raise ValueError("No valid galaxy images found in S3.")

        local_paths = []

        logger.info("Downloading galaxies from S3 to cache...")
        for key in s3_keys:
            local_path = self.cache_dir / Path(key).name
            if not local_path.exists():
                self.s3.download(key, local_path)
            local_paths.append(str(local_path))

        data = LoadData(local_paths, transform=self.feature_extractor.transform)

        dataloader = DataLoader(
            data,
            batch_size=batch_size,
            num_workers=num_workers,
            shuffle=False
        )

        embeddings, paths = self.feature_extractor.extract_batch_features(dataloader)

        np.save("vector_db/embeddings.npy", embeddings)
        with open("vector_db/filenames.json", "w") as f:
            json.dump([Path(p).name for p in paths], f)

        embeddings = np.ascontiguousarray(embeddings.astype('float32'))

        if not self.index.is_trained:
            logger.info("Training IVF quantizer...")
            self.index.train(embeddings) # type: ignore
            logger.info("IVF Training Complete")

        start_id = len(self.metadata)
        ids = np.arange(start_id, start_id + len(paths)).astype(np.int64)
        self.index.add_with_ids(embeddings, ids) # type: ignore

        for i, path in zip(ids, paths):
            filename = Path(path).name
            s3_key = f"{s3_prefix}/{filename}"

            self.metadata[str(i)] = {
                "s3_key": s3_key,
                "filename": filename,
                "indexed_at": datetime.now().isoformat()
            }

        logger.info(f"Indexed {len(paths)} galaxies | Total: {self.index.ntotal}")


    def search(self, query_image_path: str, k: int = 10):
        if self.index.ntotal == 0:
            raise RuntimeError("Index empty. Run indexing first.")
        
        # FIX 2: Corrected to 'extract_single' to match processor.py naming
        query_vec = self.feature_extractor.extract_single_feature(query_image_path)
        query_vec = np.ascontiguousarray(query_vec.reshape(1, -1).astype('float32'))

        k = min(k, self.index.ntotal)
        scores, indices = self.index.search(query_vec, k) # type: ignore

        results = []
        for score, idx in zip(scores[0], indices[0]):
            # FIX 3: Convert idx to string because JSON keys are stored as strings
            idx_str = str(idx)
            if idx_str in self.metadata:
                s3_key = self.metadata[idx_str]["s3_key"]
                filename = self.metadata[idx_str]["filename"]

                profile = self.catalog.get_profile(filename)

                results.append({
                "filename": filename,
                "s3_key": s3_key,
                "similarity": float(score),
                "profile": profile,
                "cataloged": profile is not None
            })


        filenames = [r["filename"] for r in results]
        neighborhood_stats = self.catalog.analyze_neighborhood(filenames)

        return {
            "query_image": query_image_path,
            "results": results,
            "neighborhood": neighborhood_stats
        }

    
    def save(self, index_path: str, metadata_path: str):
        faiss.write_index(self.index, index_path)
        with open(metadata_path, "w") as f:
            json.dump(self.metadata, f, indent=2)

    def load(self, index_path: str, metadata_path: str):
        self.index = faiss.read_index(index_path)
        if isinstance(self.index, faiss.IndexIDMap):
            faiss.extract_index_ivf(self.index).nprobe = self.nprobe

        with open(metadata_path, "r") as f:
            self.metadata = json.load(f)