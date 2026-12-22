"""
Simple retriever example using Chroma DB. Query examples:
  python rag/retriever.py "What is MAA's mission?"
"""
import sys
from pathlib import Path
import chromadb
from chromadb.config import Settings

COLLECTION_NAME = 'maa_kb'

client = chromadb.PersistentClient(path=str(Path.cwd() / 'chroma_db'))
col = client.get_collection(COLLECTION_NAME)

query = ' '.join(sys.argv[1:]) if len(sys.argv) > 1 else 'What does MAA do?'

results = col.query(query_texts=[query], n_results=3)

for i, doc in enumerate(results['documents'][0]):
    print(f"[{i}] Source: {results['metadatas'][0][i].get('source')}\n{doc}\n---\n")
