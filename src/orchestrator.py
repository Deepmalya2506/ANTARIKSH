import os
import math
from pathlib import Path
from src.processor import FeatureExtractor
from src.outlier_engine import GalaxyOutlierEngine
from src.retrieval import Retriever
from utils.logger import logger

def calculate_optimal_regions(num_images: int) -> int:
    if num_images < 1:
        return 1
    if num_images < 200:
        return max(1, int(math.sqrt(num_images)))
    return min(int(4 * math.sqrt(num_images)), num_images // 2)

def display_results(response):
    """Prints galaxy matches with morphology context."""
    results = response["results"]
    neighborhood = response["neighborhood"]

    if not results:
        print("\n[!] No similar galaxies found.")
        return

    print("\n" + "="*90)
    print(f"{'Rank':<5} | {'Similarity':<10} | {'Galaxy'} | {'Morphology'} | {'RA, DEC'}")
    print("-" * 90)

    for i, g in enumerate(results, 1):

        if g["profile"] is None:
            morph = "Uncataloged"
            ra_dec = "(?, ?)"
        else:
            morph = g["profile"]["gz2_class"]
            ra_dec = f"({g['profile']['ra']:.3f}, {g['profile']['dec']:.3f})"
        
        print(f"{i:<5} | {g['similarity']:<10.4f} | {g['filename']:<10} | "
              f"{g['profile']['gz2_class']:<12} | "
              f"({g['profile']['ra']:.3f}, {g['profile']['dec']:.3f})")

    print("="*90)

    print("\n🌌 Neighborhood Intelligence")
    for k, v in neighborhood.items():
        print(f"- {k}: {v}")

    print("\n")

def run_antariksh(
    task: str,
    data_dir: str = "data/galaxy_archive",
    query_image: str = None, # type: ignore
    db_path: str = "vector_db/galaxy.index",
    meta_path: str = "vector_db/metadata.json"
):
    os.makedirs("vector_db", exist_ok=True)
    extractor = FeatureExtractor()

    if task.lower() == "index":
        image_files = [
            f for f in os.listdir(data_dir) 
            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
        ]
        
        n_regions = calculate_optimal_regions(len(image_files))
        logger.info(f"Auto-tuning: Setting IVF regions to {n_regions}")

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
        
        response = retriever.search(query_image_path=query_image, k=5)
        display_results(response)

if __name__ == "__main__":

    #run_antariksh(task="index", data_dir="data/raw_data")
    run_antariksh(task="search", query_image="data/query/1072.jpg")

    # engine = GalaxyOutlierEngine()
    # spotlight = engine.save_outliers()

    # logger.info(f"Global anomaly engine complete | Spotlight galaxies: {len(spotlight)}")

