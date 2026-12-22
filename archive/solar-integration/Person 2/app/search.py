from .chroma_client import get_collection


def search(question: str, n: int = 5):
    return get_collection().query(query_texts=[question], n_results=n)


if __name__ == "__main__":
    q = "What size solar system is needed for 600 monthly units?"
    results = search(q, 3)
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        print(f"\nSOURCE: {meta['filename']} | SECTION: {meta['section']}\n{doc[:600]}")
