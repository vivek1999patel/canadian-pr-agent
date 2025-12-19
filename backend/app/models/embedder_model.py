from sentence_transformers import SentenceTransformer

# Function to embed text
def embed_text(text):
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    vector = model.encode(text, normalize_embeddings=True).tolist()
    return vector