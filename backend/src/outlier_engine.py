import numpy as np
import json
from sklearn.ensemble import IsolationForest

class GalaxyOutlierEngine:
    def __init__(self,
                 embedding_path="vector_db/embeddings.npy",
                 filename_path="vector_db/filenames.json"):

        self.embeddings = np.load(embedding_path)
        with open(filename_path) as f:
            self.filenames = json.load(f)

    def run_isolation_forest(self, contamination=0.02):
        clf = IsolationForest(
            n_estimators=300,
            contamination=contamination,
            random_state=42,
            n_jobs=-1
        )

        preds = clf.fit_predict(self.embeddings)
        scores = clf.decision_function(self.embeddings)

        results = []
        for fname, p, s in zip(self.filenames, preds, scores):
            results.append({
                "filename": fname,
                "is_outlier": bool(p == -1),
                "anomaly_score": float(-s)  # higher = more anomalous
            })

        return results

    def save_outliers(self, out_path="vector_db/global_outliers.json", top_k=50):
        results = self.run_isolation_forest()
        outliers = sorted(results, key=lambda x: x["anomaly_score"], reverse=True)

        spotlight = [o for o in outliers if o["is_outlier"]][:top_k]

        with open(out_path, "w") as f:
            json.dump(spotlight, f, indent=2)

        return spotlight
