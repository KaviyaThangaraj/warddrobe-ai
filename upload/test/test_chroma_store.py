import os

import chromadb

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
client = chromadb.PersistentClient(path=os.path.join(BASE_DIR, "data", "chroma_db"))
collection = client.get_or_create_collection("wardrobe")

count = collection.count()
print(f"Total items in wardrobe: {count}")

items = collection.peek(limit=1)
if items["metadatas"]:
    print(f"Item name: {items['metadatas'][0]['item_name']}")
    print(f"Fit score: {items['metadatas'][0]['fit_score']}")
    print(f"Occasion: {items['metadatas'][0]['occasion']}")
else:
    print("No items in wardrobe yet. Run test_store.py first.")
