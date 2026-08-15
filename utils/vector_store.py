import os
import pickle
import warnings
import numpy as np
from typing import List, Dict, Any, Optional
import faiss

warnings.filterwarnings("ignore", category=FutureWarning)

# Try importing Google Generative AI for embeddings
try:
    from google import genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

try:
    import google.generativeai as legacy_genai
    HAS_LEGACY_GENAI = True
except ImportError:
    HAS_LEGACY_GENAI = False

from sklearn.feature_extraction.text import TfidfVectorizer


class SimpleEmbeddingEngine:
    """
    Dual-mode embedding engine:
    1. Uses Gemini Embedding Model (text-embedding-004) if API key is provided.
    2. Fallback to TF-IDF dense vectorizer for 100% offline & zero-cost reliability.
    """
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        self.tfidf = TfidfVectorizer(max_features=384, stop_words='english')
        self.is_fitted = False

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """Embeds a list of strings into a normalized float32 numpy array."""
        if not texts:
            return np.empty((0, 384), dtype=np.float32)

        # Try Gemini Embeddings if API key is available
        if self.api_key and HAS_GENAI:
            try:
                client = genai.Client(api_key=self.api_key)
                embeddings = []
                for text in texts:
                    res = client.models.embed_content(
                        model="text-embedding-004",
                        contents=text
                    )
                    embeddings.append(res.embeddings[0].values)
                arr = np.array(embeddings, dtype=np.float32)
                # Normalize for cosine similarity
                faiss.normalize_L2(arr)
                return arr
            except Exception:
                pass

        if self.api_key and HAS_LEGACY_GENAI:
            try:
                legacy_genai.configure(api_key=self.api_key)
                embeddings = []
                for text in texts:
                    res = legacy_genai.embed_content(
                        model="models/text-embedding-004",
                        content=text,
                        task_type="retrieval_document"
                    )
                    embeddings.append(res['embedding'])
                arr = np.array(embeddings, dtype=np.float32)
                faiss.normalize_L2(arr)
                return arr
            except Exception:
                pass

        # Robust Fallback: TF-IDF dense representation
        if not self.is_fitted:
            matrix = self.tfidf.fit_transform(texts).toarray().astype(np.float32)
            self.is_fitted = True
        else:
            matrix = self.tfidf.transform(texts).toarray().astype(np.float32)

        # Pad to 384 dimensions if fewer features
        if matrix.shape[1] < 384:
            pad_width = 384 - matrix.shape[1]
            matrix = np.pad(matrix, ((0, 0), (0, pad_width)), mode='constant')

        faiss.normalize_L2(matrix)
        return matrix

    def embed_query(self, query: str) -> np.ndarray:
        """Embeds a single query string into a 2D float32 numpy array."""
        if self.api_key and HAS_GENAI:
            try:
                client = genai.Client(api_key=self.api_key)
                res = client.models.embed_content(
                    model="text-embedding-004",
                    contents=query
                )
                arr = np.array([res.embeddings[0].values], dtype=np.float32)
                faiss.normalize_L2(arr)
                return arr
            except Exception:
                pass

        if self.api_key and HAS_LEGACY_GENAI:
            try:
                legacy_genai.configure(api_key=self.api_key)
                res = legacy_genai.embed_content(
                    model="models/text-embedding-004",
                    content=query,
                    task_type="retrieval_query"
                )
                arr = np.array([res['embedding']], dtype=np.float32)
                faiss.normalize_L2(arr)
                return arr
            except Exception:
                pass

        if self.is_fitted:
            matrix = self.tfidf.transform([query]).toarray().astype(np.float32)
            if matrix.shape[1] < 384:
                pad_width = 384 - matrix.shape[1]
                matrix = np.pad(matrix, ((0, 0), (0, pad_width)), mode='constant')
            faiss.normalize_L2(matrix)
            return matrix
        else:
            dummy = np.zeros((1, 384), dtype=np.float32)
            dummy[0, 0] = 1.0
            return dummy


class FAISSVectorStore:
    """
    FAISS Index management with metadata tracking and top-k retrieval.
    """
    def __init__(self, api_key: Optional[str] = None):
        self.embedding_engine = SimpleEmbeddingEngine(api_key=api_key)
        self.index: Optional[faiss.IndexFlatIP] = None
        self.chunks: List[Dict[str, Any]] = []

    def build_from_chunks(self, chunks: List[Dict[str, Any]]) -> int:
        """
        Builds a FAISS Index from a list of chunk dictionaries.
        """
        if not chunks:
            raise ValueError("No chunks provided to build vector index.")

        self.chunks = chunks
        texts = [c["text"] for c in chunks]
        embeddings = self.embedding_engine.embed_texts(texts)

        dimension = embeddings.shape[1]
        # IndexFlatIP gives Cosine Similarity for L2-normalized vectors
        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings)

        return len(chunks)

    def similarity_search(self, query: str, k: int = 4) -> List[Dict[str, Any]]:
        """
        Searches the FAISS index for the top-k most relevant chunks to the query.
        """
        if self.index is None or len(self.chunks) == 0:
            return []

        query_vector = self.embedding_engine.embed_query(query)
        top_k = min(k, len(self.chunks))
        scores, indices = self.index.search(query_vector, top_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx != -1 and idx < len(self.chunks):
                chunk_copy = dict(self.chunks[idx])
                chunk_copy["similarity_score"] = float(score)
                results.append(chunk_copy)

        return results

    def save_local(self, folder_path: str = "vectorstore") -> None:
        """Persists the index and chunk metadata to disk."""
        os.makedirs(folder_path, exist_ok=True)
        if self.index:
            faiss.write_index(self.index, os.path.join(folder_path, "index.faiss"))
            with open(os.path.join(folder_path, "chunks.pkl"), "wb") as f:
                pickle.dump((self.chunks, self.embedding_engine), f)

    def load_local(self, folder_path: str = "vectorstore") -> bool:
        """Loads index and metadata from disk if available."""
        index_file = os.path.join(folder_path, "index.faiss")
        meta_file = os.path.join(folder_path, "chunks.pkl")
        if os.path.exists(index_file) and os.path.exists(meta_file):
            self.index = faiss.read_index(index_file)
            with open(meta_file, "rb") as f:
                self.chunks, self.embedding_engine = pickle.load(f)
            return True
        return False
