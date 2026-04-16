from ml_service.app.models.embedding_model import EmbeddingModel
from ml_service.app.utils.preprocess import clean_text

embedding_model = EmbeddingModel()

def build_candidate_vector(user):
    text_parts = []

    if user.skills:
        text_parts.append(user.skills)

    if user.name:
        text_parts.append(user.name)

    combined_text = " ".join(text_parts)

    # 🔥 NEW: preprocessing
    combined_text = clean_text(combined_text)

    return embedding_model.encode(combined_text)