# ml_service/app/models/similarity_model.py

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class SimilarityModel:

    def compute(self, vec1, vec2):
        vec1 = np.array(vec1).reshape(1, -1)
        vec2 = np.array(vec2).reshape(1, -1)

        score = cosine_similarity(vec1, vec2)[0][0]
        return float(score)

    def batch_compute(self, user_vec, job_vecs):
        user_vec = np.array(user_vec).reshape(1, -1)
        job_vecs = np.array(job_vecs)

        scores = cosine_similarity(user_vec, job_vecs)[0]
        return scores.tolist()