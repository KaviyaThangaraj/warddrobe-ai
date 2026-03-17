from EmbeddingManager import EmbeddingManager
from VectorStore import VectorStore


class RagRetreiver:
    def __init__(self,vector_store: VectorStore,embedding_manager: EmbeddingManager):
        self.vector_store = vector_store
        self.embedding_manager = embedding_manager

    def retrieve(self,query,top_k=5,score_threshold: float = 0.0):
        query_embeddings=[self.embedding_manager.create_embedding(query)]
        try:
            count = self.vector_store.collection.count()

            results = self.vector_store.collection.query(
                query_embeddings,
                n_results=min(top_k, count),
                include=["metadatas", "distances", "documents"],
            )
            retrieved_docs = []

            if results['documents'] and results['documents'][0]:
                documents = results['documents'][0]
                metadatas = results['metadatas'][0]
                distances = results['distances'][0]
                ids = results['ids'][0]

                for i, (doc_id, document, metadata, distance) in enumerate(zip(ids, documents, metadatas, distances)):
                    similarity_score = 1 - distance

                    if similarity_score >= score_threshold:
                        retrieved_docs.append({
                            'id': doc_id,
                            'content': document,
                            'metadata': metadata,
                            'similarity_score': similarity_score,
                            'distance': distance,
                            'rank': i + 1
                        })

                print(f"Retrieved {len(retrieved_docs)} documents (after filtering)")
            else:
                print("No documents found")

            return retrieved_docs

        except Exception as e:
             print(f"Error during retrieval: {e}")
             raise

