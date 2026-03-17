import json
import os
from pathlib import Path

from google.genai import types
from langchain_core.documents import Document

from GeminiClient import get_gemini_client


class WardrobeLoader:
    def __init__(self,model):
        self.model = model
        self.MIME_TYPES = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
        }


    def analyse_images(self,image_path,mime_type):
        client=get_gemini_client()
        with open(image_path, "rb") as f:
            image_data = f.read()
            prompt = """
                        Analyze this clothing item image carefully.
                
                        Return ONLY a JSON object with these exact fields:
                        {
                            "type": "kurta/saree/jeans/dress/etc",
                            "color": "primary color",
                            "secondary_colors": ["list", "of", "other", "colors"],
                            "fabric": "silk/cotton/polyester/etc",
                            "style": "anarkali/straight/flared/etc",
                            "occasion": ["festive", "casual", "office", "wedding", "party"],
                            "season": ["summer", "winter", "all"],
                            "pattern": "solid/printed/embroidered/striped/etc",
                            "fit": "loose/regular/fitted",
                            "notes": "any other important styling detail"
                        }
                
                        Return ONLY the JSON. No explanation. No markdown. No backticks.
                        """
            response = client.models.generate_content(
                model=self.model,
                contents=[
                    types.Part.from_bytes(data=image_data, mime_type=mime_type),
                    prompt,
                ],
            )
            return json.loads(response.text.strip())


    def load_images(self):

        base_dir = Path(__file__).resolve().parent.parent
        wardrobe_dir = base_dir / "data" / "wardrobe"
        image_documents=[]

        for image_path in sorted(wardrobe_dir.iterdir()):
            if image_path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                ext = os.path.splitext(image_path)[1].lower()
                mime_type= self.MIME_TYPES.get(ext, "image/jpeg")
                image = self.analyse_images(image_path, mime_type)
                wardrobe_docs = [
                    Document(
                        page_content=json.dumps(image),
                        metadata={"source": image_path}
                    )
                ]
                image_documents.extend(wardrobe_docs)

        return image_documents







