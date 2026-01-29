import numpy as np
import json
from sklearn.decomposition import PCA


class VectorSpaceEngine:
    """
    Builds a global 3D latent universe from all galaxy embeddings.
    """

    def __init__(
        self,
        embedding_path="vector_db/embeddings.npy",
        filename_path="vector_db/filenames.json"
    ):
        self.embeddings = np.load(embedding_path)

        with open(filename_path) as f:
            self.filenames = json.load(f)

        self.lookup = {f: i for i, f in enumerate(self.filenames)}

        # 🌌 PCA reducer
        self.reducer = PCA(n_components=3, random_state=42)
        self.global_3d = self.reducer.fit_transform(self.embeddings)

    def project(self, filenames: list, query_embedding=None):
        points = []

        for f in filenames:
            if f in self.lookup:
                idx = self.lookup[f]
                x, y, z = self.global_3d[idx]
                points.append((f, float(x), float(y), float(z)))

        query_point = None
        if query_embedding is not None:
            q = self.reducer.transform([query_embedding])[0] # type: ignore
            query_point = {
                "x": float(q[0]),
                "y": float(q[1]),
                "z": float(q[2])
            }

        return query_point, points
