import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def analyze_photo_features(image_bytes: bytes, mime_type: str):
    try:
        prompt = """
        Analyze this person's photo for fashion styling purposes.

        Return ONLY a JSON object:
        {
            "skin_tone": "fair/light/medium/tan/deep",
            "skin_undertone": "warm/cool/neutral",
            "body_type": "pear/hourglass/rectangle/apple/inverted triangle",
            "face_shape": "oval/round/square/heart/oblong",
            "hair_color": "black/brown/blonde/red/grey/other",
            "best_colors": ["colors that complement skin tone"],
            "avoid_colors": ["colors that clash with skin tone"],
            "best_necklines": ["v-neck/round/sweetheart/etc"],
            "best_silhouettes": ["A-line/flared/straight/etc"],
            "avoid_silhouettes": ["bodycon/boxy/etc"],
            "height_estimate": "petite/medium/tall"
        }

        Return ONLY the JSON. No explanation. No markdown. No backticks.
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
        )

        return json.loads(response.text.strip())
    except Exception as e:
        print(f"Feature extraction failed: {e}")
        return {}
