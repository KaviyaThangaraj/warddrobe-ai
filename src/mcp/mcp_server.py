import json
import os
import sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from EmbeddingManager import EmbeddingManager
from VectorStore import VectorStore
from retrieval.RagRetreiver import RagRetreiver

vector_store = VectorStore("wardrobe-vector-store", os.path.join(BASE_DIR, "data", "chroma_db"))
embedding_manager = EmbeddingManager("gemini-embedding-2-preview")
rag_retriever = RagRetreiver(vector_store, embedding_manager)

PROFILE_PATH = BASE_DIR / "data" / "user" / "user_profile.json"


def search_wardrobe(query: str, top_k: int = 5) -> list:
    return rag_retriever.retrieve(query, top_k=top_k)


def get_user_profile() -> dict:
    with open(PROFILE_PATH, "r") as f:
        return json.load(f)


mcp = FastMCP(
    name="Wardrobe Stylist",
    instructions="""
    You are a personal AI fashion stylist.
    The user has uploaded their wardrobe and personal profile.

    When asked for outfit suggestions ALWAYS:
    1. Call get_occasion_guide_tool first
    2. Call search_wardrobe_tool to find relevant items
    3. Call get_user_profile_tool to personalize suggestions
    4. Combine all results to give specific outfit advice

    Never suggest outfits from memory. Always use the tools.
    Be specific: mention actual item names, colors, styling tips.
    """
)


@mcp.tool()
def search_wardrobe_tool(query: str, top_k: int = 5) -> dict:
    """
    Search the user's wardrobe for clothing items relevant
    to an occasion or style query.
    ALWAYS call this before making outfit suggestions.

    Args:
        query: Natural language e.g. 'festive kurta for Diwali'
        top_k: Number of results. Default 5.
    """
    results = search_wardrobe(query, top_k)
    if not results:
        return {"found": False, "message": "No items found", "items": []}
    return {"found": True, "count": len(results), "items": results}


@mcp.tool()
def get_user_profile_tool() -> dict:
    """
    Get the user's measurements, detected features from photo,
    and style preferences. Call this to personalize suggestions.
    """
    profile = get_user_profile()
    if not profile:
        return {"found": False, "message": "No profile found"}
    safe_profile = {
        k: v for k, v in profile.items()
        if k not in ["photo", "photo_mime_type"]
    }
    return {"found": True, "profile": safe_profile}


@mcp.tool()
def get_occasion_guide_tool(occasion: str) -> dict:
    """
    Get dress code rules for a specific occasion.
    Call this first before searching wardrobe.

    Args:
        occasion: e.g. 'Diwali', 'Holi', 'office', 'wedding'
    """
    guides = {
        "diwali": {
            "dress_code":        "festive traditional or indo-western",
            "preferred_colors":  ["gold", "maroon", "green", "purple", "orange", "pink"],
            "avoid_colors":      ["black", "white"],
            "preferred_fabrics": ["silk", "brocade", "velvet", "georgette"],
            "preferred_styles":  ["kurta", "lehenga", "saree", "sherwani"],
            "accessories":       ["jhumkas", "bangles", "potli bag", "mojaris"],
            "tip":               "Rich jewel tones and embroidery work best"
        },
        "holi": {
            "dress_code":        "casual comfortable",
            "preferred_colors":  ["white", "light yellow", "light pink"],
            "avoid_colors":      ["dark colors that show stains"],
            "preferred_fabrics": ["cotton", "linen"],
            "preferred_styles":  ["kurta", "palazzo", "casual dress"],
            "accessories":       ["minimal", "waterproof watch"],
            "tip":               "Wear old clothes you don't mind staining"
        },
        "office": {
            "dress_code":        "smart casual to formal",
            "preferred_colors":  ["navy", "grey", "white", "black", "olive"],
            "avoid_colors":      ["neon", "overly bright patterns"],
            "preferred_fabrics": ["cotton", "linen", "formal blends"],
            "preferred_styles":  ["formal kurta", "trousers", "shirt", "blazer"],
            "accessories":       ["watch", "minimal jewellery", "formal bag"],
            "tip":               "Keep it clean, pressed and well fitted"
        },
        "wedding": {
            "dress_code":        "formal festive",
            "preferred_colors":  ["pastels", "gold", "pink", "ivory", "maroon"],
            "avoid_colors":      ["black", "white"],
            "preferred_fabrics": ["silk", "chiffon", "georgette", "brocade"],
            "preferred_styles":  ["sherwani", "lehenga", "saree", "anarkali"],
            "accessories":       ["heavy jewellery", "clutch", "heels or mojaris"],
            "tip":               "Avoid outshining the bride or groom"
        },
        "casual": {
            "dress_code":        "relaxed and comfortable",
            "preferred_colors":  ["any"],
            "avoid_colors":      ["none"],
            "preferred_fabrics": ["cotton", "denim", "linen"],
            "preferred_styles":  ["jeans", "casual kurta", "t-shirt"],
            "accessories":       ["minimal"],
            "tip":               "Comfort is key"
        },
        "party": {
            "dress_code":        "smart stylish",
            "preferred_colors":  ["bold", "metallic", "jewel tones"],
            "avoid_colors":      ["dull muted tones"],
            "preferred_fabrics": ["silk", "satin", "sequin", "velvet"],
            "preferred_styles":  ["indo-western", "cocktail", "stylish kurta"],
            "accessories":       ["statement jewellery", "clutch", "heels"],
            "tip":               "Make a statement"
        }
    }

    occasion_lower = occasion.lower()
    if occasion_lower in guides:
        return {"occasion": occasion, "guide": guides[occasion_lower]}
    for key in guides:
        if key in occasion_lower:
            return {"occasion": occasion, "guide": guides[key]}
    return {
        "occasion": occasion,
        "guide": {"dress_code": "smart casual", "tip": "When in doubt dress smart"}
    }


if __name__ == "__main__":
    print("Starting Wardrobe Stylist MCP Server...")
    print("Tools: search_wardrobe_tool, get_user_profile_tool, get_occasion_guide_tool")
    mcp.run(transport="stdio")