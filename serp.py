import os
import argparse
from serpapi import GoogleSearch
from urllib.parse import urlparse

# Global variable to store all fetched results
all_results = []
RESULT_FILE_PATH = "all_results.txt"
def fetch_and_print_page(query, num_per_page, offset):
    """
    Fetches, prints, and stores a single page of articles from Google Scholar.

    Args:
        query (str): The search query.
        num_per_page (int): The number of papers to fetch for this page (max 20).
        offset (int): The starting point of the results for this page.
    
    Returns:
        int: The number of organic results found on the page.
    """
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        print("Error: SERPAPI_API_KEY environment variable not set.")
        return 0

    # Parameters for the Google Scholar search
    params = {
        "engine": "google_scholar",
        "q": query,
        "api_key": api_key,
        "num": num_per_page,
        "start": offset
    }

    print(f"--> Fetching page with {num_per_page} papers for '{query}', starting at result {offset}...")

    # Create a search object and get the results
    search = GoogleSearch(params)
    results = search.get_dict()

    # Extract the organic results
    organic_results = results.get("organic_results", [])

    if not organic_results:
        print("--> No more organic results found.")
        return 0

    # Process and store the details for each paper
    for i, result in enumerate(organic_results):
        title = result.get("title")
        publication_info = result.get("publication_info", {}).get("summary")
        snippet = result.get("snippet")
        link = result.get("link")
        origin = None

        if link:
            try:
                # Extract the domain (e.g., 'nature.com') from the link
                origin = urlparse(link).netloc
            except Exception as e:
                print(f"Could not parse origin from link: {link}, error: {e}")

        paper_data = {
            "title": title,
            "publication_info": publication_info,
            "snippet": snippet,
            "link": link,
            "origin": origin
        }
        all_results.append(paper_data)
        
        # Print the fetched information
        print(f"\n--- Paper {offset + i + 1} ---")
        print(f"Title: {title}")
        print(f"Publication Info: {publication_info}")
        print(f"Origin: {origin}")
        if snippet:
            print(f"Snippet: {snippet}")
        print("-" * (len(str(title)) + 8))
    
    print()
    return len(organic_results)

def filter_by_origin(origin_to_filter):
    """
    Filters the globally stored results by their origin domain.

    Args:
        origin_to_filter (str): The domain to filter by (e.g., 'nature.com').
    
    Returns:
        list: A list of papers matching the specified origin.
    """
    print(f"\n--- Filtering results for origin: {origin_to_filter} ---")
    filtered_list = [
        paper for paper in all_results 
        if paper.get("origin") and origin_to_filter in paper.get("origin")
    ]
    return filtered_list

def main():
    """
    Main function to parse arguments and control the fetching process.
    """
    parser = argparse.ArgumentParser(description="Fetch Google Scholar articles using SerpApi.")
    parser.add_argument("query", type=str, help="The search query (e.g., 'DNA synthesis').")
    parser.add_argument("--num", type=int, default=10, help="Total number of papers to fetch.")
    parser.add_argument("--start", type=int, default=0, help="The starting result offset.")
    
    args = parser.parse_args()

    total_to_fetch = args.num
    current_offset = args.start
    total_fetched = 0
    
    print(f"Attempting to fetch a total of {total_to_fetch} papers for query: '{args.query}'\n")

    while total_fetched < total_to_fetch:
        # Determine how many papers to fetch in this API call (max 20)
        papers_this_run = min(20, total_to_fetch - total_fetched)
        
        # Fetch a page of results
        fetched_on_page = fetch_and_print_page(args.query, papers_this_run, current_offset)
        
        if fetched_on_page == 0:
            # Stop if no more results are returned from the API
            print("Halting search as no more results were returned.")
            break
            
        total_fetched += fetched_on_page
        current_offset += fetched_on_page

    print(f"\nFinished. Total papers fetched: {total_fetched}.")
    print(f"Total results stored in 'all_results' global variable: {len(all_results)}")
    # Save all results to a file
    with open(RESULT_FILE_PATH, "w", encoding="utf-8") as f:
        for paper in all_results:
            f.write(f"{paper}\n")
    

    # Example of how you could use the filter function (currently not called by default)
    # if all_results:
    #     nature_papers = filter_by_origin("nature.com")
    #     print(f"\nFound {len(nature_papers)} papers from nature.com:")
    #     for paper in nature_papers:
    #         print(f"- {paper['title']}")


if __name__ == "__main__":
    main()
