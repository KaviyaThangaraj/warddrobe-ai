import os
from pathlib import Path

from Chunker import Chunker
from EmbeddingManager import EmbeddingManager
from VectorStore import VectorStore
from dataloader import get_profile_details
from retrieval.RagRetreiver import RagRetreiver
from wardrobeloader import WardrobeLoader

BASE_DIR = Path(__file__).resolve().parent.parent


chunks=[]
chunker=Chunker(chunk_size=100, chunk_overlap=0)


profile=get_profile_details(os.path.join(BASE_DIR, "data", "user","user_profile.json"))
chunks.extend(chunker.split(profile))

wardrobeloader=WardrobeLoader("gemini-2.5-flash")
images=wardrobeloader.load_images()
split_chunks=chunker.split(images)
chunks.extend(split_chunks)


print(f"split into {len(chunks)}")


embeddingManager=EmbeddingManager("gemini-embedding-2-preview")
embeddings=[]
for chunk in chunks:
    embeddings.append(embeddingManager.create_embedding(chunk.page_content))
print(embeddings)


vector_store=VectorStore("wardrobe-vector-store",os.path.join(BASE_DIR, "data", "chroma_db"))
vector_store.store_embeddings(chunks, embeddings)

rag_retriever=RagRetreiver(vector_store,embeddingManager)
retried_docs=rag_retriever.retrieve("Give me best Outfit for Diwali")

print(retried_docs)

