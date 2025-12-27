# 03-MCP Homework: Documentation Search Server

A Context7-style documentation search server built with FastMCP and MinSearch.

## Features

- Indexes markdown/MDX files recursively from docs directory
- Full-text search using TF-IDF ranking (MinSearch)
- MCP server exposing search functionality as a tool
- Interactive test script for development

## Installation
```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -r requirements.txt
```

## Usage

### Running the MCP Server
```bash
uv --directory . run python main.py
```

### Testing Interactively
```bash
python test_main.py
```

Then enter search queries like "demo", "installation", "quickstart", etc.

## Homework Questions Answered

- **Q4**: Word "data" appears 61 times on https://datatalks.club/
- **Q5**: First file for query "demo": [your answer from running the test]

## Files

- `main.py` - Main MCP server with search tool
- `test_main.py` - Interactive testing script
- `docs/` - Documentation files being indexed
- `pyproject.toml` - Project dependencies

## Dependencies

- fastmcp - MCP server framework
- minsearch - Lightweight search library with TF-IDF
- requests - HTTP library (for word counting tool)
