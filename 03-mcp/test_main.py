"""
Interactive test script for main.py documentation search
Allows you to enter search queries and see results in real-time
"""

from main import search
import json

# Access the underlying function from the MCP tool wrapper
search_fn = search.fn

print("=" * 60)
print("Interactive Documentation Search Tester")
print("=" * 60)
print()
print("This tool lets you test the documentation search interactively.")
print("The search index will be built when you run your first search.")
print()
print("Commands:")
print("  - Enter any text to search the documentation")
print("  - Type 'quit' or 'exit' to stop")
print("  - Press Ctrl+C to exit anytime")
print()
print("=" * 60)
print()

# Keep track of whether we've run the first search
# This lets us provide different messaging for the first query
# since that's when the index gets built
first_search = True

# Main interactive loop
# This continues until the user types 'quit', 'exit', or presses Ctrl+C
while True:
    try:
        # Prompt the user for a search query
        # The input() function displays the prompt and waits for user input
        # strip() removes any leading/trailing whitespace
        query = input("Enter search query: ").strip()
        
        # Check if the user wants to exit
        # We check lowercase versions so 'Quit', 'QUIT', 'quit' all work
        if query.lower() in ['quit', 'exit', 'q']:
            print("\nExiting search tester. Goodbye!")
            break
        
        # Skip empty queries
        # This handles the case where user just presses Enter
        if not query:
            print("Please enter a search query or 'quit' to exit.\n")
            continue
        
        # Provide feedback during the first search
        # The first search triggers index initialization which can take a moment
        if first_search:
            print("\nBuilding search index (this happens once)...")
            print("-" * 60)
            first_search = False
        
        # Perform the search
        # We ask for 5 results by default but you could make this configurable too
        result = search_fn(query, num_results=5)
        
        print()
        print("-" * 60)
        
        # Handle error cases
        # These might occur if the index couldn't be built or if search fails
        if "error" in result:
            print(f"ERROR: {result['error']}")
            print("-" * 60)
            print()
            continue
        
        # Display the search results in a readable format
        print(f"Query: '{result['query']}'")
        print(f"Found {result['num_results']} results")
        print()
        
        if result['results']:
            # Iterate through results and display each one
            for doc in result['results']:
                # Show rank, filename, and preview
                print(f"{doc['rank']}. {doc['filename']}")
                
                # Truncate preview to 150 characters for better readability
                # in the terminal (full preview might be 300 chars)
                preview = doc['preview'][:150]
                if len(doc['preview']) > 150:
                    preview += "..."
                    
                print(f"   Preview: {preview}")
                print(f"   Full content: {doc['full_content_length']} characters")
                print()
        else:
            # This shouldn't normally happen since MinSearch usually returns something
            # but it's good practice to handle edge cases
            print("No results found for this query.")
            print()
        
        print("-" * 60)
        print()
        
    except KeyboardInterrupt:
        # Handle Ctrl+C gracefully
        # This is better than letting the program crash with a stack trace
        print("\n\nInterrupted by user. Exiting...")
        break
        
    except Exception as e:
        # Catch any unexpected errors and display them
        # This prevents the script from crashing and lets the user continue
        print(f"\nUnexpected error: {e}")
        print("Please try another search or type 'quit' to exit.\n")


print()
print("=" * 60)
print("Session ended")
print("=" * 60)
