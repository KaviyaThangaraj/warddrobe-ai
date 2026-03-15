import os

import chromadb
from dotenv import load_dotenv
from google import genai

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHROMA_PATH = os.path.join(BASE_DIR, "data", "chroma_db")
load_dotenv(os.path.join(BASE_DIR, ".env"))

gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)

collection = chroma_client.get_or_create_collection(
    name="wardrobe",
    metadata={"hnsw:space": "cosine"},
)


def create_embedding(text: str):
    try:
        result = gemini_client.models.embed_content(
            model="gemini-embedding-2-preview",
            contents=text,
        )
        return result.embeddings[0].values
    except Exception as e:
        print(f"Embedding failed: {e}")
        return []

def store_clothing_item(
        item_id: str,
        item_name: str,
        image_path: str,
        clothing_tags: dict,
        fit_analysis: dict
) -> dict:
    try:
        description = f"""
        {item_name}.
        Type: {clothing_tags.get('type')}.
        Color: {clothing_tags.get('color')}.
        Fabric: {clothing_tags.get('fabric')}.
        Style: {clothing_tags.get('style')}.
        Pattern: {clothing_tags.get('pattern')}.
        Fit: {clothing_tags.get('fit')}.
        Occasion: {', '.join(clothing_tags.get('occasion', []))}.
        Season: {', '.join(clothing_tags.get('season', []))}.
        Notes: {clothing_tags.get('notes')}.
        Fit score: {fit_analysis.get('fit_score')}.
        Color match: {fit_analysis.get('color_match')}.
        Silhouette: {fit_analysis.get('silhouette_verdict')}.
        Styling tip: {fit_analysis.get('styling_tip')}.
        """

        embedding = create_embedding(description.strip())

        if not embedding:
            return {"success": False, "error": "Embedding failed"}

        metadata = {
            "item_name":          item_name,
            "image_path":         image_path,
            "type":               clothing_tags.get("type", ""),
            "color":              clothing_tags.get("color", ""),
            "fabric":             clothing_tags.get("fabric", ""),
            "style":              clothing_tags.get("style", ""),
            "pattern":            clothing_tags.get("pattern", ""),
            "fit":                clothing_tags.get("fit", ""),
            "occasion":           ", ".join(clothing_tags.get("occasion", [])),
            "season":             ", ".join(clothing_tags.get("season", [])),
            "notes":              clothing_tags.get("notes", ""),
            "fit_score":          str(fit_analysis.get("fit_score", 0)),
            "color_match":        fit_analysis.get("color_match", ""),
            "silhouette_verdict": fit_analysis.get("silhouette_verdict", ""),
            "concerns":           fit_analysis.get("concerns", ""),
            "styling_tip":        fit_analysis.get("styling_tip", "")
        }

        collection.upsert(
            ids=[item_id],
            embeddings=[embedding],
            metadatas=[metadata],
            documents=[description.strip()]
        )

        return {
            "success": True,
            "item_id": item_id,
            "message": f"{item_name} stored in wardrobe"
        }

    except Exception as e:
        print(f"Store failed: {e}")
        return {"success": False, "error": str(e)}



