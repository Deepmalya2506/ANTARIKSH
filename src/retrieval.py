import os
import json
import faiss
import numpy as np
from torch.utils.data import DataLoader
from typing import List, Tuple, Optional
from datetime import datetime
from utils.logger import logger
from src.processor import FeatureExtractor, LoadData
from src.galaxy_catalog import GalaxyCatalog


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

    def index_images(self, image_dir: str, batch_size: int, num_workers: int):
            
            logger.info(f"Indexing galaxies from: {image_dir}")

            image_paths = [
                os.path.join(image_dir, f) 
                for f in os.listdir(image_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
            ]

            if len(image_paths) == 0:
                raise ValueError("No valid galaxy images found.")
            
            data = LoadData(image_paths, transform=self.feature_extractor.transform)

            dataloader = DataLoader(
                data,
                batch_size=batch_size,
                num_workers=num_workers,
                shuffle=False
            )

            # FIX 1: Corrected to plural 'extract_batch_features' to match processor.py
            embeddings, paths = self.feature_extractor.extract_batch_features(dataloader)

            # storing the embeddings for further use
            np.save("vector_db/embeddings.npy", embeddings)
            with open("vector_db/filenames.json", "w") as f:
                json.dump([os.path.basename(p) for p in paths], f)

            # Ensure embeddings are C-contiguous (fixes some FAISS runtime errors)
            embeddings = np.ascontiguousarray(embeddings.astype('float32'))

            if not self.index.is_trained:
                logger.info("Training IVF quantizer...")
                # FAISS train/add arguments are often flagged by IDEs incorrectly; it's safe to ignore if type is float32
                self.index.train(embeddings) # type: ignore
                logger.info("IVF Training Complete")

            start_id = len(self.metadata)
            ids = np.arange(start_id, start_id + len(paths)).astype(np.int64)

            self.index.add_with_ids(embeddings, ids) # type: ignore

            for i, path in zip(ids, paths):
                # JSON keys must be strings; we'll use strings for consistency
                self.metadata[str(i)] = {
                    "path": path,
                    "filename": os.path.basename(path),
                    "indexed_at": datetime.now().isoformat()
                }
                
            logger.info(f"Indexed {len(paths)} galaxies | Total: {self.index.ntotal}")

    def search(self, query_image_path: str, k: int = 25):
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
                path = self.metadata[idx_str]["path"]
                filename = os.path.basename(path)

                profile = self.catalog.get_profile(filename)

                results.append({
                    "filename": filename,
                    "path": path,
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