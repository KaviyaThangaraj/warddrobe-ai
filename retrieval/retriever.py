import os

import chromadb

from upload.db.store import create_embedding

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
client = chromadb.PersistentClient(path=os.path.join(BASE_DIR, "data", "chroma_db"))
collection = client.get_or_create_collection("wardrobe")


def search_wardrobe(query: str, top_k: int = 5) -> list:
    try:
        query_embedding = create_embedding(query)
        if not query_embedding:
            return []

        count = collection.count()
        if count == 0:
            return []

        results = collection.query(
            query_embedding,
            n_results=min(top_k, count),
            include=["metadatas", "distances", "documents"],
        )

        items = []
        for i in range(len(results["ids"][0])):
            metadata = results["metadatas"][0][i]
            distance = results["distances"][0][i]
            similarity = round(1 - distance, 2)

            items.append({
                "item_id": results["ids"][0][i],
                "item_name": metadata.get("item_name"),
                "similarity": similarity,
                "type": metadata.get("type"),
                "color": metadata.get("color"),
                "fabric": metadata.get("fabric"),
                "style": metadata.get("style"),
                "occasion": metadata.get("occasion"),
                "season": metadata.get("season"),
                "fit_score": float(metadata.get("fit_score", 0)),
                "color_match": metadata.get("color_match"),
                "silhouette_verdict": metadata.get("silhouette_verdict"),
                "concerns": metadata.get("concerns"),
                "styling_tip": metadata.get("styling_tip"),
                "image_path": metadata.get("image_path"),
                "notes": metadata.get("notes"),
            })

        items.sort(
            key=lambda x: (x["similarity"] * 0.6) + (x["fit_score"] / 10 * 0.4),
            reverse=True,
        )

        return items

    except Exception as e:
        print(f"Search failed: {e}")
        return []
