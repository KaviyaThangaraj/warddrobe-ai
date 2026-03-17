from GeminiClient import get_gemini_client

class EmbeddingManager:
    def __init__(self,model):
        self.model = model
        self.client = get_gemini_client()

    def create_embedding(self,text: str):
        try:
            result = self.client.models.embed_content(
                model=self.model,
                contents=text,
            )
            return result.embeddings[0].values
        except Exception as e:
            print(f"Embedding failed: {e}")
            raise


