"""
Documentation Search MCP Server
A Context7-style server that indexes documentation and provides search capabilities
"""

from pathlib import Path
from fastmcp import FastMCP

# Import minsearch for documentation indexing and search
try:
    import minsearch
except ImportError:
    print("ERROR: minsearch is required but not installed.")
    print("Install it with: pip install minsearch")
    print("Or with uv: uv pip install minsearch")
    exit(1)

# Create the FastMCP server instance
# This is the core object that handles MCP protocol communication
mcp = FastMCP("Documentation Search Server")

# Global variable to hold the search index
# We build this once at startup and reuse it for all searches
# This is a performance optimization - building the index is expensive,
# but searching through it once built is very fast
SEARCH_INDEX = None
DOCS_INDEXED = False


def initialize_search_index():
    """
    Initialize the MinSearch index with documentation files.
    
    This function runs once when the server starts. It walks through
    the docs directory recursively, reads all markdown files, and
    builds a search index using MinSearch's TF-IDF algorithm.
    
    The index allows us to quickly find the most relevant documents
    for any search query without re-reading files on every search.
    """
    global SEARCH_INDEX, DOCS_INDEXED
    
    # Prevent re-indexing if already done
    if DOCS_INDEXED:
        print("Search index already initialized")
        return
    
    print("Initializing documentation search index...")
    print("-" * 60)
    
    # Path to the docs directory
    # This should point to where your documentation files are stored
    docs_path = Path(__file__).parent / "docs"
    
    if not docs_path.exists():
        print(f"ERROR: Documentation path not found: {docs_path}")
        print("Make sure the docs directory exists in the same folder as main.py")
        return
    
    # Read all markdown files recursively
    # rglob('*.md*') finds files with extensions like .md, .mdx, .markdown
    # at any depth in the directory tree
    documents = []
    
    for file_path in docs_path.rglob("*.md*"):
        try:
            # Read the file content with UTF-8 encoding
            # UTF-8 handles international characters and special symbols
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Calculate the relative path from the docs directory
            # This gives us paths like "servers/context.mdx" instead of full absolute paths
            # Relative paths are more readable and portable
            relative_path = file_path.relative_to(docs_path)
            
            # Store the document with the fields MinSearch will index
            # content: the actual text content of the documentation
            # filename: the relative path which helps users know which file was found
            documents.append({
                'content': content,
                'filename': str(relative_path)
            })
            
            print(f"  ✓ Indexed: {relative_path}")
            
        except UnicodeDecodeError:
            # Some files might have encoding issues - skip them gracefully
            print(f"  ✗ Skipped {file_path.name}: encoding error")
        except Exception as e:
            # Catch any other errors but continue processing other files
            print(f"  ✗ Error reading {file_path.name}: {e}")
    
    if not documents:
        print("WARNING: No documents found to index")
        print("Check that your docs directory contains .md or .mdx files")
        return
    
    # Create the MinSearch index
    # text_fields: which fields to search in (both content and filename)
    # keyword_fields: fields for exact matching (we don't need this)
    print(f"\nBuilding search index from {len(documents)} documents...")
    
    SEARCH_INDEX = minsearch.Index(
        text_fields=['content', 'filename'],
        keyword_fields=[]
    )
    
    # Fit the index with our documents
    # This is where MinSearch builds its TF-IDF model
    # It analyzes word frequencies and calculates relevance scores
    SEARCH_INDEX.fit(documents)
    
    DOCS_INDEXED = True
    print(f"✓ Search index ready with {len(documents)} documents")
    print("-" * 60)


@mcp.tool
def search(query: str, num_results: int = 5) -> dict:
    """
    Search through documentation to find relevant information.
    
    This tool uses MinSearch with TF-IDF scoring to find and rank
    documents by relevance to your search query. It's designed to
    help AI assistants quickly find the right documentation to
    answer questions.
    
    Args:
        query: The search query (e.g., "how to install" or "demo examples")
        num_results: Number of results to return (default: 5, max: 10)
        
    Returns:
        Dictionary containing:
        - query: the search query used
        - num_results: how many results were found
        - results: list of matching documents with rank, filename, and preview
        
    Example:
        search("installation guide", num_results=3)
        
    The results are ranked by relevance, with the most relevant
    document first. Each result includes a preview of the content
    to help determine if it's useful without reading the entire file.
    """
    global SEARCH_INDEX, DOCS_INDEXED
    
    # Initialize the index if it hasn't been built yet
    # This handles the case where someone calls the tool before
    # the server fully initialized
    if not DOCS_INDEXED or SEARCH_INDEX is None:
        initialize_search_index()
        
        if not DOCS_INDEXED:
            return {
                "error": "Search index not available. Documentation may not be loaded.",
                "query": query
            }
    
    # Validate and constrain num_results to reasonable bounds
    # This prevents someone from asking for thousands of results
    if num_results < 1:
        num_results = 1
    elif num_results > 10:
        num_results = 10
    
    try:
        # Perform the search using MinSearch
        # The search method uses TF-IDF scoring to rank documents
        # Documents with rare query terms score higher than those with common terms
        results = SEARCH_INDEX.search(
            query=query,
            filter_dict={},    # No filtering by specific field values
            boost_dict={},     # No artificial boosting of certain fields
            num_results=num_results
        )
        
        # Format results for better readability
        # We provide a preview rather than full content because:
        # 1. Full content might be very long
        # 2. The AI can ask for more detail if needed
        # 3. Previews are faster to process
        formatted_results = []
        
        for i, doc in enumerate(results, 1):
            # Extract first 300 characters as preview
            # Remove newlines to make it more compact
            # Add ellipsis if content is longer
            content_preview = doc['content'][:300].replace('\n', ' ').strip()
            if len(doc['content']) > 300:
                content_preview += "..."
            
            formatted_results.append({
                "rank": i,
                "filename": doc['filename'],
                "preview": content_preview,
                "full_content_length": len(doc['content'])
            })
        
        return {
            "query": query,
            "num_results": len(formatted_results),
            "results": formatted_results,
            "note": "Preview shows first 300 characters. Search returns documents ranked by relevance using TF-IDF scoring."
        }
        
    except Exception as e:
        # Return error information but don't crash the server
        return {
            "error": f"Search error: {str(e)}",
            "query": query
        }


def main():
    """
    Main entry point for the documentation search server.
    
    This function:
    1. Initializes the search index by reading all documentation files
    2. Starts the MCP server to listen for tool calls
    
    The server runs indefinitely, responding to search requests
    from MCP clients like Claude Desktop or other AI assistants.
    """
    print("=" * 60)
    print("Documentation Search MCP Server")
    print("=" * 60)
    print()
    
    # Build the search index before starting the server
    # This ensures the index is ready when the first search request arrives
    initialize_search_index()
    
    print()
    print("Starting MCP server...")
    print("Waiting for search requests from MCP clients...")
    print()
    
    # Start the FastMCP server
    # This begins listening for MCP protocol messages over STDIO
    # The server will respond to requests to list available tools
    # and will execute the search tool when called
    mcp.run()


if __name__ == "__main__":
    main()
