import pandas as pd
import numpy as np
from pathlib import Path

CATALOG_PATH = Path("data/catalog/antariksh_catalog.csv")

class GalaxyCatalog:
    def __init__(self):
        self.catalog = pd.read_csv(CATALOG_PATH)
        self.catalog = self.catalog.set_index("filename")

    def get_profile(self, filename: str):
        if filename not in self.catalog.index:
            return None

        row = self.catalog.loc[filename]
        return {
            "filename": filename,
            "ra": row.ra,
            "dec": row.dec,
            "gz2_class": row.gz2_class,
            "p_smooth": row.t01_smooth_or_features_a01_smooth_debiased,
            "p_features": row.t01_smooth_or_features_a02_features_or_disk_debiased,
            "p_bar": row.t03_bar_a06_bar_debiased,
            "p_spiral": row.t04_spiral_a08_spiral_debiased
        }

    def analyze_neighborhood(self, filenames: list):
        subset = self.catalog.loc[filenames]

        stats = {
            "mean_spiral": float(subset.t04_spiral_a08_spiral_debiased.mean()),
            "mean_bar": float(subset.t03_bar_a06_bar_debiased.mean()),
            "mean_smooth": float(subset.t01_smooth_or_features_a01_smooth_debiased.mean()),
            "bar_fraction": float((subset.t03_bar_a06_bar_debiased > 0.5).mean()),
            "sky_dispersion": subset[["ra","dec"]].std().to_dict()
        }

        return stats

    def get_sky_points(self, filenames: list):
        return self.catalog.loc[filenames][["ra","dec"]].to_dict(orient="records")
