from ml_service.app.faiss_index.faiss_service import FaissService

faiss_service = FaissService()

def rank_jobs(user_vector, jobs, job_vectors):
    # Add vectors to FAISS
    faiss_service.add_vectors(job_vectors)

    # Search top matches
    distances, indices = faiss_service.search(user_vector, top_k=5)

    results = []

    for idx, dist in zip(indices, distances):
        job = jobs[idx]

        score = 1 / (1 + dist)  # convert distance → similarity

        results.append({
            "job_id": job.id,
            "title": job.title,
            "match_percentage": round(score * 100, 2),
            "reason": "FAISS semantic similarity match"
        })

    return results