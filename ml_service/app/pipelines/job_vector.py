from ml_service.app.models.embedding_model import EmbeddingModel
from ml_service.app.utils.preprocess import clean_text

embedding_model = EmbeddingModel()

def build_job_vectors(jobs):
    texts = []

    for job in jobs:
        combined = f"{job.title} {job.description} {job.company}"

        # 🔥 NEW: preprocessing
        combined = clean_text(combined)

        texts.append(combined)

    return embedding_model.batch_encode(texts)