# Wardrobe AI - Your Personal AI Fashion Stylist

An AI-powered wardrobe assistant that analyzes your clothing items using computer vision, understands your body profile and style preferences, and provides personalized outfit recommendations using RAG (Retrieval-Augmented Generation). Exposed as an MCP server, it integrates directly with Claude to act as your personal stylist.

## How It Works

```
                    +-------------------+
                    |  Wardrobe Images  |
                    |  (JPG/PNG/WEBP)   |
                    +--------+----------+
                             |
                    Gemini 2.5 Flash (Vision)
                    Extracts: type, color, fabric,
                    occasion, pattern, fit, style
                             |
                             v
+----------------+   +------+-------+   +------------------+
| User Profile   |-->|   Chunker    |-->| Gemini Embedding |
| (measurements, |   | (LangChain)  |   | (text-embedding) |
|  preferences,  |   +--------------+   +--------+---------+
|  features)     |                               |
+----------------+                               v
                                        +--------+---------+
                                        |    ChromaDB      |
                                        |  Vector Store    |
                                        |  (cosine sim)    |
                                        +--------+---------+
                                                 |
                                                 v
                                        +--------+---------+
                                        |   MCP Server     |
                                        |  (FastMCP/stdio) |
                                        +--------+---------+
                                                 |
                                          Claude Desktop /
                                          Claude Code
                                                 |
                                                 v
                                        "What should I wear
                                         for Diwali?"
```

## Features

- **Vision-based clothing analysis** - Gemini 2.5 Flash analyzes each wardrobe image and extracts structured metadata (type, color, fabric, occasion, season, pattern, fit)
- **Personalized user profile** - Stores body measurements, skin tone, style preferences, best colors, recommended necklines and silhouettes
- **RAG pipeline** - Clothing metadata and user profile are chunked, embedded, and stored in ChromaDB for semantic retrieval
- **Occasion-aware styling** - Built-in dress code guides for Diwali, Holi, weddings, office, parties, and casual wear
- **MCP server integration** - Exposes 3 tools that Claude can call to search your wardrobe, fetch your profile, and get occasion-specific styling rules

## Project Structure

```
wardobe-ai/
├── src/
│   ├── mcp/
│   │   └── mcp_server.py          # MCP server with 3 tools for Claude
│   ├── retrieval/
│   │   └── RagRetreiver.py        # Semantic search over ChromaDB
│   ├── GeminiClient.py            # Google Gemini API client
│   ├── EmbeddingManager.py        # Text embedding using Gemini
│   ├── VectorStore.py             # ChromaDB vector store wrapper
│   ├── Chunker.py                 # LangChain text splitter
│   ├── wardrobeloader.py          # Vision-based clothing image analyzer
│   ├── dataloader.py              # User profile JSON loader
│   └── RAG_Upload.py              # End-to-end pipeline: load, chunk, embed, store
├── data/
│   ├── user/
│   │   └── user_profile.json      # User measurements, preferences, features
│   ├── wardrobe/                   # Clothing images (JPG/PNG/WEBP)
│   └── chroma_db/                  # Persisted vector store (auto-generated)
├── .env                            # GEMINI_API_KEY
├── pyproject.toml
└── requirements.txt
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Vision/LLM | Google Gemini 2.5 Flash |
| Embeddings | Gemini Embedding (gemini-embedding-2-preview) |
| Vector Store | ChromaDB (persistent, cosine similarity) |
| Document Processing | LangChain (loaders, text splitters) |
| MCP Server | FastMCP (stdio transport) |
| AI Assistant | Claude (via MCP protocol) |
| Language | Python 3.10+ |

## Setup

### Prerequisites

- Python 3.10 - 3.12
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- A Google AI Studio API key ([get one here](https://aistudio.google.com/apikey))
- Claude Code or Claude Desktop (for MCP integration)

### Installation

```bash
# Clone the repository
git clone https://github.com/kaviyathangaraj/wardobe-ai.git
cd wardobe-ai

# Create virtual environment and install dependencies
uv sync
# or
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your_api_key_here
```

### Add Your Data

1. **Wardrobe images** - Place your clothing photos in `data/wardrobe/` (supports `.jpg`, `.jpeg`, `.png`, `.webp`)

2. **User profile** - Edit `data/user/user_profile.json` with your measurements and preferences:

```json
{
  "measurements": {
    "height": "162cm",
    "weight": "62kg",
    "body_type": "rectangle",
    "skin_tone": "medium"
  },
  "preferences": {
    "avoid": ["bodycon", "crop top"],
    "favorite_colors": ["navy", "olive", "maroon"],
    "style": "smart casual"
  }
}
```

## Usage

### Step 1: Build the Vector Store

This analyzes all wardrobe images using Gemini Vision, generates embeddings, and stores everything in ChromaDB:

```bash
cd wardobe-ai
PYTHONPATH=src python src/RAG_Upload.py
```

You should see output like:

```
split into 16
Chromadb collection initialized
Successfully added 16 documents to vector store
Retrieved 5 documents (after filtering)
```

### Step 2: Connect to Claude via MCP

Register the MCP server with Claude Code:

```bash
claude mcp add wardrobe-stylist \
  -s local \
  -e "GEMINI_API_KEY=your_api_key_here" \
  -e "PYTHONPATH=/path/to/wardobe-ai/src" \
  -- /path/to/wardobe-ai/.venv/bin/python /path/to/wardobe-ai/src/mcp/mcp_server.py
```

Verify the server is connected:

```bash
claude mcp list
```

### Step 3: Ask Claude for Outfit Advice

Start a conversation with Claude and ask:

- *"What should I wear for Diwali?"*
- *"Suggest an office outfit from my wardrobe"*
- *"What's the best party outfit considering my skin tone?"*

Claude will use the 3 MCP tools to:
1. Look up occasion-specific dress code rules
2. Search your wardrobe for matching items using semantic similarity
3. Fetch your profile to personalize suggestions based on your body type, skin tone, and preferences

## MCP Tools

The server exposes 3 tools to Claude:

| Tool | Description |
|------|-------------|
| `search_wardrobe_tool` | Semantic search over your wardrobe using natural language queries. Returns matching clothing items ranked by relevance. |
| `get_user_profile_tool` | Returns your measurements, detected features (skin tone, body type, best colors), and style preferences. |
| `get_occasion_guide_tool` | Returns dress code rules for a given occasion - preferred colors, fabrics, styles, and accessories. Supports: Diwali, Holi, wedding, office, party, casual. |

## Example Output

Query: *"Give me best outfit for Diwali"*

```json
[
  {
    "id": "doc_319bfdb9_14",
    "content": "\"pattern\": \"embroidered\", \"fit\": \"fitted\", \"notes\": \"Traditional Indian attire with intricate gold...",
    "metadata": {
      "source": "data/wardrobe/images.jpeg"
    },
    "similarity_score": 0.685,
    "rank": 1
  }
]
```

## How the RAG Pipeline Works

1. **Image Analysis** - Each clothing image is sent to Gemini 2.5 Flash with a structured prompt. The model returns JSON with type, color, fabric, occasion, season, pattern, fit, and styling notes.

2. **Document Loading** - Image analysis results and user profile data are converted into LangChain `Document` objects.

3. **Chunking** - Documents are split into smaller chunks (100 characters) using `RecursiveCharacterTextSplitter` for granular retrieval.

4. **Embedding** - Each chunk is embedded using `gemini-embedding-2-preview`, producing dense vectors that capture semantic meaning.

5. **Storage** - Embeddings are stored in ChromaDB with cosine similarity indexing for fast nearest-neighbor search.

6. **Retrieval** - When you ask a question, the query is embedded and compared against stored vectors. The top-k most similar chunks are returned with similarity scores.

7. **MCP Serving** - The retrieval pipeline is wrapped in MCP tools that Claude calls automatically during conversations.

## License

MIT
