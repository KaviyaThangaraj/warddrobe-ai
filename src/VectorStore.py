import os
import uuid

import chromadb


class VectorStore:

    def __init__(self,collectionName, persist_dir):
        self.collectionName = collectionName
        self.persist_dir = persist_dir
        self.collection = None
        self.chroma_client = None
        self.initialize_collection()


    def initialize_collection(self):
        try:
            os.makedirs(self.persist_dir, exist_ok=True)
            self.chroma_client = chromadb.PersistentClient(path=self.persist_dir)
            self.collection = self.chroma_client.get_or_create_collection(
                name=self.collectionName ,
                metadata={"hnsw:space": "cosine"})

            print("Chromadb collection initialized")
        except:
            print("Chromadb collection not initialized")
            raise

    def store_embeddings(self,documents,embeddings):

        ids=[]
        metadatas=[]
        embeddings_list=[]
        documents_text=[]

        for i,(doc,embedding) in enumerate(zip(documents,embeddings)):
            doc_id = f"doc_{uuid.uuid4().hex[:8]}_{i}"
            ids.append(doc_id)
            metadata = {k: str(v) if not isinstance(v, (str, int, float, bool)) else v for k, v in doc.metadata.items()}
            metadata['doc_index'] = i
            metadata['content_length'] = len(doc.page_content)
            metadatas.append(metadata)

            # Document content
            documents_text.append(doc.page_content)

            # Embedding
            embeddings_list.append(embedding)

        try:
            self.collection.add(
                ids=ids,
                embeddings=embeddings_list,
                metadatas=metadatas,
                documents=documents_text
            )
            print(f"Successfully added {len(documents)} documents to vector store")
            print(f"Total documents in collection: {self.collection.count()}")

        except Exception as e:
            print(f"Error adding documents to vector store: {e}")
            raise












