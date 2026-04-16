# ml_service/app/faiss_index/faiss_service.py

import faiss
import numpy as np
import os

class FaissService:
    def __init__(self, dim=384, index_path="ml_service/app/faiss_index/index.faiss"):
        self.dim = dim
        self.index_path = index_path

        if os.path.exists(index_path):
            self.index = faiss.read_index(index_path)
        else:
            self.index = faiss.IndexFlatL2(dim)

    def add_vectors(self, vectors):
        vectors = np.array(vectors).astype("float32")
        self.index.add(vectors)

    def search(self, query_vector, top_k=5):
        query_vector = np.array([query_vector]).astype("float32")

        distances, indices = self.index.search(query_vector, top_k)

        return distances[0], indices[0]

    def save_index(self):
        faiss.write_index(self.index, self.index_path)