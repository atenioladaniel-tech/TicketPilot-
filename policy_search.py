
import os
import json
import hashlib
import math
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key not found in .env")

client = genai.Client(api_key=API_KEY)

BASE_DIR = Path(__file__).resolve().parent
POLICY_DIR = BASE_DIR / "policy_docs"
CACHE_FILE = BASE_DIR / "embedding_cache.json"

EMBEDDING_MODEL = "gemini-embedding-001"

def chunk_text(text, max_words=300):
    words = text.split()
    chunks = []

    for start in range(0, len(words), max_words):
        chunk = " ".join(words[start:start + max_words])

        if chunk.strip():
            chunks.append(chunk)

    return chunks

def load_policy_documents():
    documents = []

    for file_path in POLICY_DIR.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8")

        for chunk in chunk_text(text):
            documents.append({
                "source": file_path.name,
                "text": chunk
            })

    return documents

def get_chunk_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def load_cache():
    if CACHE_FILE.exists():
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    return {}

def save_cache(cache):
    with open(CACHE_FILE, "w", encoding="utf-8") as file:
        json.dump(cache, file, indent=2)

def get_embedding(text):
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text
    )

    return response.embeddings[0].values

def prepare_policy_embeddings():
    documents = load_policy_documents()
    cache = load_cache()

    for document in documents:
        text = document["text"]
        chunk_hash = get_chunk_hash(text)

        if chunk_hash not in cache:
            print("Embedding new policy chunk:", document["source"])

            cache[chunk_hash] = {
                "embedding": get_embedding(text),
                "source": document["source"],
                "text": text
            }

            save_cache(cache)

    print("Policy documents loaded:", len(documents))
    print("Cached embeddings:", len(cache))

    return documents, cache

def cosine_similarity(vector_a, vector_b):
    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)

def search_policy_docs(query: str, top_k=3):
    documents, cache = prepare_policy_embeddings()

    query_embedding = get_embedding(query)

    results = []

    for document in documents:
        chunk_hash = get_chunk_hash(document["text"])
        cached_data = cache[chunk_hash]

        score = cosine_similarity(
            query_embedding,
            cached_data["embedding"]
        )

        results.append({
            "source": cached_data["source"],
            "text": cached_data["text"],
            "score": round(score, 4)
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]

if __name__ == "__main__":
    print("\nTICKETPILOT POLICY SEARCH TEST")
    print("--------------------------------")

    question = input("Enter a policy question: ")

    matches = search_policy_docs(question)

    print("\nRetrieved policy chunks:\n")

    for index, match in enumerate(matches, start=1):
        print(f"Result {index}")
        print("Source:", match["source"])
        print("Similarity:", match["score"])
        print("Content:", match["text"])
        print("-" * 40)