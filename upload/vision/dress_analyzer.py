import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MIME_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


def analyze_clothing_image(image_path: str) -> dict:
    try:
        ext = os.path.splitext(image_path)[1].lower()
        mime_type = MIME_TYPES.get(ext, "image/jpeg")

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
            model="gemini-2.5-flash",
            contents=[
                types.Part.from_bytes(data=image_data, mime_type=mime_type),
                prompt,
            ],
        )

        return json.loads(response.text.strip())

    except Exception as e:
        print(f"Vision analysis failed: {e}")
        return {
            "type": "unknown",
            "color": "unknown",
            "secondary_colors": [],
            "fabric": "unknown",
            "style": "unknown",
            "occasion": ["casual"],
            "season": ["all"],
            "pattern": "unknown",
            "fit": "regular",
            "notes": "Analysis failed",
        }
