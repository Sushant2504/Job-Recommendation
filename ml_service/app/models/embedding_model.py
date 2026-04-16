# ml_service/app/models/embedding_model.py

from sentence_transformers import SentenceTransformer

class EmbeddingModel:
    def __init__(self):
        # Load pre-trained model (lightweight + fast)
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    def encode(self, text: str):
        if not text:
            return [0.0] * 384  # default vector
        
        return self.model.encode(text)

    def batch_encode(self, texts: list[str]):
        return self.model.encode(texts)