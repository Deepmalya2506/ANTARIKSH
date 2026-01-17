# retriever.py

import os
import json
import faiss
import numpy as np
from torch.utils.data import DataLoader
from typing import List, Tuple, Optional
from datetime import datetime
from utils.logger import logger
from src.processor import FeatureExtractor, LoadData

class Retriever:
    def __init__(self,
                 feature_extractor: Optional[FeatureExtractor] = None,
                 index_path: Optional[str] = None,
                 metadata_path: Optional[str] = None,
                 n_regions: int = 100,
                 nprobe: int = 10):

        self.feature_extractor = feature_extractor or FeatureExtractor()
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

    def search(self, query_image_path: str, k: int = 25) -> List[Tuple[str, float]]:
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
                results.append((self.metadata[idx_str]['path'], float(score)))
        return results
    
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


    #orchestrator.py
import os
import math
from pathlib import Path
from src.processor import FeatureExtractor
from src.retrieval import Retriever
from utils.logger import logger

def calculate_optimal_regions(num_images: int) -> int:
    """Heuristic: Sets the number of Voronoi cells based on dataset size."""
    if num_images < 1:
        return 1
    # Standard heuristic: sqrt(N), or 4*sqrt(N) for larger datasets
    if num_images < 200:
        return max(1, int(math.sqrt(num_images)))
    return min(int(4 * math.sqrt(num_images)), num_images // 2)

def display_results(results):
    """Prints a clean, formatted table of galaxy matches."""
    if not results:
        print("\n[!] No similar galaxies found.")
        return

    print("\n" + "="*70)
    print(f"{'Rank':<5} | {'Similarity':<10} | {'Galaxy Filename'}")
    print("-" * 70)

    for i, (path, score) in enumerate(results, 1):
        filename = os.path.basename(path)
        # Score is the Cosine Similarity (0.0 to 1.0)
        print(f"{i:<5} | {score:<10.4f} | {filename}")
    
    print("="*70 + "\n")

def run_antariksh(
    task: str,
    data_dir: str = "data/galaxy_archive",
    query_image: str = None, #type: ignore
    db_path: str = "vector_db/galaxy.index",
    meta_path: str = "vector_db/metadata.json"
):
    os.makedirs("vector_db", exist_ok=True)
    extractor = FeatureExtractor()

    if task.lower() == "index":
        # 1. Count images to calculate optimal regions
        image_files = [
            f for f in os.listdir(data_dir) 
            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
        ]
        
        n_regions = calculate_optimal_regions(len(image_files))
        logger.info(f"Auto-tuning: Setting IVF regions to {n_regions}")

        # 2. Initialize and Run
        retriever = Retriever(feature_extractor=extractor, n_regions=n_regions)
        retriever.index_images(image_dir=data_dir, batch_size=32, num_workers=4)
        
        retriever.save(db_path, meta_path)
        logger.info("Antariksh Galaxy Archive built successfully.")

    elif task.lower() == "search":
        if not os.path.exists(db_path):
            logger.error("Database not found. Please run 'index' first.")
            return

        retriever = Retriever(
            feature_extractor=extractor, 
            index_path=db_path, 
            metadata_path=meta_path
        )
        
        results = retriever.search(query_image_path=query_image, k=5)
        display_results(results)

if __name__ == "__main__":
    # Example usage:
    # run_antariksh(task="index", data_dir="data/raw_data")
    run_antariksh(task="search", query_image="data/query/1029.jpg")