import json
import os

from dotenv import load_dotenv
from google import genai

from user_profile import get_user_profile

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def analyze_fit(clothing_tags: dict) -> dict:
    try:
        profile = get_user_profile()

        if not profile:
            return {
                "fit_score": 5.0,
                "color_match": "unknown",
                "silhouette_verdict": "unknown",
                "concerns": "No profile found",
                "styling_tip": "Create a profile first",
            }

        measurements = profile.get("measurements", {})
        preferences = profile.get("preferences", {})
        features = profile.get("features", {})

        prompt = f"""
        You are a professional fashion stylist with deep knowledge
        of body types, color theory, and Indian fashion.

        Analyze if this clothing item suits this specific person.
        Be specific and practical in your advice.

        CLOTHING ITEM DETAILS:
        {json.dumps(clothing_tags, indent=2)}

        PERSON'S BODY MEASUREMENTS:
        {json.dumps(measurements, indent=2)}

        PERSON'S DETECTED FEATURES FROM PHOTO:
        {json.dumps(features, indent=2)}

        PERSON'S STYLE PREFERENCES:
        Avoid: {preferences.get('avoid', [])}
        Favorite colors: {preferences.get('favorite_colors', [])}
        Style: {preferences.get('style', 'unknown')}

        Based on ALL of the above, analyze:
        1. Does the color suit their skin tone and undertone?
        2. Does the silhouette flatter their body type?
        3. Does the fit work for their measurements?
        4. Does anything conflict with their preferences?

        Return ONLY this JSON:
        {{
            "fit_score": <number 1.0 to 10.0>,
            "color_match": "poor/fair/good/excellent",
            "silhouette_verdict": "unflattering/neutral/flattering/very flattering",
            "concerns": "<specific concern or empty string if none>",
            "styling_tip": "<one specific actionable styling tip>"
        }}

        Return ONLY the JSON. No explanation. No markdown. No backticks.
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt],
        )

        return json.loads(response.text.strip())

    except Exception as e:
        print(f"Fit analysis failed: {e}")
        return {
            "fit_score": 5.0,
            "color_match": "unknown",
            "silhouette_verdict": "unknown",
            "concerns": f"Analysis failed: {str(e)}",
            "styling_tip": "Unable to analyze fit",
        }
