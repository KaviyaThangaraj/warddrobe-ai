# Wardrobe AI - Your Personal AI Fashion Stylist

An AI-powered personal wardrobe assistant that analyzes your clothing, understands your body type and style preferences, and recommends outfits for any occasion. Built with Google Gemini for vision + text AI, ChromaDB for semantic search, and exposed as an MCP server so you can chat with your wardrobe through Claude.

## What It Does

1. **Analyzes your photo** to detect skin tone, body type, face shape, and determine which colors/silhouettes suit you best
2. **Scans each clothing item** you upload using AI vision to extract type, color, fabric, pattern, occasion, and more
3. **Scores how well each item fits you** by cross-referencing the clothing analysis with your body measurements and style preferences
4. **Stores everything as vector embeddings** in ChromaDB for fast semantic search
5. **Lets you ask natural language questions** like _"What should I wear for Diwali?"_ through the MCP server integrated with Claude

## Architecture

```
                  ┌──────────────┐
                  │  Your Photo  │
                  └──────┬───────┘
                         ▼
              ┌─────────────────────┐
              │  Gemini Vision API  │
              │  (analyze profile)  │
              └──────────┬──────────┘
                         ▼
               ┌───────────────────┐
               │   User Profile    │
               │ (body type, skin  │
               │  tone, preferences│
               └────────┬──────────┘
                        │
   ┌────────────────┐   │   ┌────────────────────┐
   │ Clothing Image │   │   │  Occasion Guides   │
   └───────┬────────┘   │   │ (Diwali, wedding,  │
           ▼            │   │  office, party...)  │
  ┌─────────────────┐   │   └─────────┬──────────┘
  │ Gemini Vision   │   │             │
  │ (extract tags)  │   │             │
  └────────┬────────┘   │             │
           ▼            ▼             │
  ┌──────────────────────────┐        │
  │  Fit Analyzer (Gemini)   │        │
  │  score + color match +   │        │
  │  silhouette verdict      │        │
  └───────────┬──────────────┘        │
              ▼                       │
  ┌──────────────────────────┐        │
  │  ChromaDB Vector Store   │        │
  │  (embeddings + metadata) │        │
  └───────────┬──────────────┘        │
              ▼                       ▼
  ┌──────────────────────────────────────┐
  │         MCP Server (Claude)          │
  │  "What should I wear for Diwali?"    │
  └──────────────────────────────────────┘
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| AI Vision & Text | Google Gemini 2.5 Flash |
| Embeddings | Gemini Embedding Preview |
| Vector Database | ChromaDB |
| API | FastAPI |
| AI Chat Interface | MCP (Model Context Protocol) + Claude |
| Language | Python 3.10+ |

## Project Structure

```
wardrobe-ai/
├── api.py                          # FastAPI REST endpoints
├── models.py                       # Pydantic request/response models
├── user_profile.py                 # Profile CRUD operations
├── upload/
│   ├── vision/
│   │   ├── analyze_profile_photo.py   # Analyze user photo → features
│   │   ├── dress_analyzer.py          # Analyze clothing image → tags
│   │   └── fit_analyzer.py            # Score clothing fit for user
│   ├── db/
│   │   └── store.py                   # ChromaDB storage + embeddings
│   └── test/                          # Test scripts for each module
├── retrieval/
│   └── retriever.py                   # Semantic wardrobe search
├── mcp/
│   └── mcp_server.py                 # MCP server for Claude integration
├── data/
│   ├── uploads/                       # Clothing images
│   ├── photo/                         # User profile photo
│   └── user_profile.json             # User profile data
├── requirements.txt
├── pyproject.toml
└── .env.example
```

## Setup - Step by Step

### Step 1: Clone the repo

```bash
git clone https://github.com/kaviyathangaraj/wardrobe-ai.git
cd wardrobe-ai
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate   # macOS/Linux
# venv\Scripts\activate    # Windows
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
pip install -e .
```

### Step 4: Get a Gemini API key

1. Go to [Google AI Studio](https://aistudio.google.com/apikey)
2. Create a new API key
3. Create your `.env` file:

```bash
cp .env.example .env
```

4. Paste your key in `.env`:

```
GEMINI_API_KEY=your_key_here
```

### Step 5: Create your profile

```bash
python upload/test/test_profile.py
```

This creates a default profile at `data/user_profile.json`. Edit it with your measurements and preferences:

```json
{
  "measurements": {
    "height": "170cm",
    "weight": "65kg",
    "body_type": "rectangle",
    "skin_tone": "medium",
    "waist": "32 inches",
    "hip": "36 inches",
    "shoulder": "16 inches"
  },
  "preferences": {
    "avoid": ["bodycon", "crop top"],
    "favorite_colors": ["navy", "olive", "maroon"],
    "style": "smart casual"
  }
}
```

### Step 6: Upload your photo for AI analysis

Use the API to upload your photo and auto-detect your features (skin tone, body type, best colors, etc.):

```bash
uvicorn api:app --reload
```

Then in another terminal:

```bash
curl -X POST http://localhost:8000/upload/image \
  -F "image=@data/photo/my_photo.jpg"
```

### Step 7: Add clothing to your wardrobe

Place your clothing images in `data/uploads/`, then run:

```bash
python upload/test/test_store.py
```

This will:
- Analyze each image with Gemini Vision (extract type, color, fabric, etc.)
- Score how well each item fits your profile
- Store everything as vector embeddings in ChromaDB

### Step 8: Search your wardrobe

```bash
python retrieval/test_retriever.py
```

This runs semantic search queries like _"Diwali festive outfit"_ and _"something casual for summer"_ against your wardrobe.

### Step 9: Chat with your wardrobe via Claude (MCP)

Add the MCP server to your Claude configuration:

```json
{
  "mcpServers": {
    "wardrobe-stylist": {
      "command": "python",
      "args": ["mcp/mcp_server.py"],
      "cwd": "/path/to/wardrobe-ai"
    }
  }
}
```

Now you can ask Claude:

> _"Suggest an outfit for Diwali from my wardrobe"_
>
> _"What should I wear to the office tomorrow?"_
>
> _"Find me something casual for a summer brunch"_

Claude will search your actual wardrobe, check your profile, and give personalized suggestions based on your body type, skin tone, and style preferences.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/users/me` | Get user profile |
| `POST` | `/user` | Create default profile |
| `PUT` | `/user` | Update measurements/preferences |
| `POST` | `/upload/image` | Upload photo for AI feature detection |

## MCP Tools (for Claude)

| Tool | Description |
|------|-------------|
| `search_wardrobe_tool` | Semantic search across your clothing items |
| `get_user_profile_tool` | Fetch your measurements, features, and preferences |
| `get_occasion_guide_tool` | Get dress code rules for occasions (Diwali, wedding, office, etc.) |

## How It Works Under the Hood

1. **Vision Analysis**: Each clothing image is sent to Gemini 2.5 Flash, which returns structured JSON with type, color, fabric, pattern, occasion, season, and fit details.

2. **Fit Scoring**: The fit analyzer sends both the clothing tags and your full profile (body measurements + AI-detected features + style preferences) to Gemini, which returns a fit score (1-10), color match rating, silhouette verdict, and a styling tip.

3. **Vector Storage**: A text description is generated for each item combining all tags and fit analysis. This is embedded using Gemini's embedding model and stored in ChromaDB with cosine similarity.

4. **Retrieval**: When you search, your query is embedded and compared against all stored items. Results are ranked by a weighted score: 60% semantic similarity + 40% fit score.

5. **MCP Integration**: The MCP server exposes three tools that Claude can call. Claude combines wardrobe search results, your profile, and occasion-specific dress codes to generate personalized outfit suggestions.

