import os
import math
from backend.src.processor import FeatureExtractor
from backend.src.outlier_engine import GalaxyOutlierEngine
from backend.src.retrieval import Retriever
from backend.utils.logger import logger


def calculate_optimal_regions(num_images: int) -> int:
    if num_images < 1:
        return 1
    if num_images < 200:
        return max(1, int(math.sqrt(num_images)))
    return min(int(4 * math.sqrt(num_images)), num_images // 2)


def display_results(response):
    results = response["results"]
    neighborhood = response["neighborhood"]

    if not results:
        print("\n[!] No similar galaxies found.")
        return

    print("\n" + "=" * 90)
    print(f"{'Rank':<5} | {'Similarity':<10} | {'Galaxy'} | {'Morphology'} | {'RA, DEC'}")
    print("-" * 90)

    for i, g in enumerate(results, 1):

        if g["profile"] is None:
            morph = "Uncataloged"
            ra_dec = "(?, ?)"
        else:
            morph = g["profile"]["gz2_class"]
            ra_dec = f"({g['profile']['ra']:.3f}, {g['profile']['dec']:.3f})"

        print(
            f"{i:<5} | {g['similarity']:<10.4f} | {g['filename']:<12} | "
            f"{morph:<12} | {ra_dec}"
        )

    print("=" * 90)

    print("\n🌌 Neighborhood Intelligence")
    for k, v in neighborhood.items():
        print(f"- {k}: {v}")

    print("\n")


def run_antariksh(
    task: str,
    query_image: str = None, # type: ignore
    db_path: str = "vector_db/galaxy.index",
    meta_path: str = "vector_db/metadata.json"
):
    os.makedirs("vector_db", exist_ok=True)
    extractor = FeatureExtractor()

    # -------------------
    # INDEX MODE
    # -------------------
    if task.lower() == "index":

        n_regions = 256
        logger.info(f"Auto-tuning: Setting IVF regions to {n_regions}")

        retriever = Retriever(feature_extractor=extractor, n_regions=n_regions)
        retriever.index_images(s3_prefix="raw_data", batch_size=32, num_workers=4)

        retriever.save(db_path, meta_path)
        logger.info("Antariksh Galaxy Archive built successfully.")
        return   # 🚨 CRITICAL: stop here


    # -------------------
    # SEARCH MODE
    # -------------------
    elif task.lower() == "search":

        if query_image is None:
            raise ValueError("query_image must be provided for search task")

        if not os.path.exists(db_path):
            raise FileNotFoundError("Index not found. Run with task='index' first.")

        retriever = Retriever(
            feature_extractor=extractor,
            index_path=db_path,
            metadata_path=meta_path
        )

        response = retriever.search(query_image_path=query_image, k=5)
        display_results(response)
        return


    # -------------------
    # OUTLIER MODE 
    # -------------------
    elif task.lower() == "outliers":

        engine = GalaxyOutlierEngine()
        spotlight = engine.save_outliers()

        logger.info(f"Global anomaly engine complete | Spotlight galaxies: {len(spotlight)}")
        return

    else:
        raise ValueError("Unknown task. Use: index | search | outliers")


if __name__ == "__main__":

    # BUILD ARCHIVE (from S3)
    run_antariksh(task="index")

    # SEARCH
    # run_antariksh(task="search", query_image="data/query/1072.jpg")

    # GLOBAL ANOMALIES
    # run_antariksh(task="outliers")
