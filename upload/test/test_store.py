import os
import uuid

from upload.db.store import store_clothing_item
from upload.vision.dress_analyzer import analyze_clothing_image
from upload.vision.fit_analyzer import analyze_fit

uploads_dir = "data/uploads"

for filename in os.listdir(uploads_dir):
    filepath = os.path.join(uploads_dir, filename)
    if not os.path.isfile(filepath):
        continue

    item_name = os.path.splitext(filename)[0].replace("_", " ").title()
    print(f"\n{'=' * 40}")
    print(f"Processing: {filename}")

    print("  Step 1: Analyzing image...")
    tags = analyze_clothing_image(filepath)
    print("  Tags done")

    print("  Step 2: Analyzing fit...")
    fit = analyze_fit(tags)
    print("  Fit done")

    print("  Step 3: Storing in ChromaDB...")
    result = store_clothing_item(
        item_id=str(uuid.uuid4()),
        item_name=item_name,
        image_path=filepath,
        clothing_tags=tags,
        fit_analysis=fit,
    )
    print(f"  Result: {result}")
