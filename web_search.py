"""
Web Search Utilities for Research Agent

This module provides tools to search the web for real-time information.
Uses DuckDuckGo (no API key needed, free, and privacy-focused).
"""

from ddgs import DDGS
from typing import List, Dict
import time

class WebSearcher:
    """
    Handles web searches for the Research Agent.
    
    Uses DuckDuckGo search (free, no API key required).
    """
    
    def __init__(self):
        self.max_results = 5
    
    def search(self, query: str, max_results: int = None) -> List[Dict]:
        """
        Search the web for information.
        
        Args:
            query (str): Search query
            max_results (int): Maximum number of results (default: 5)
        
        Returns:
            List[Dict]: Search results with title, snippet, and link
        
        Example:
            results = searcher.search("quantum computing basics")
            for result in results:
                print(result['title'])
                print(result['snippet'])
        """
        try:
            max_results = max_results or self.max_results
            
            print(f"   🌐 Searching web: '{query}'")
            
            # Perform search with updated API
            results = []
            with DDGS() as ddgs:
                search_results = list(ddgs.text(query, max_results=max_results))
                
                for r in search_results:
                    results.append({
                        'title': r.get('title', 'No title'),
                        'snippet': r.get('body', 'No description'),
                        'link': r.get('href', ''),
                        'source': self._extract_domain(r.get('href', ''))
                    })
            
            print(f"   ✓ Found {len(results)} results")
            return results
            
        except Exception as e:
            print(f"   ⚠️ Search error: {e}")
            return []
    
    def search_multiple(self, queries: List[str]) -> Dict[str, List[Dict]]:
        """
        Search for multiple queries.
        
        Args:
            queries (List[str]): List of search queries
        
        Returns:
            Dict[str, List[Dict]]: Results for each query
        """
        all_results = {}
        
        for query in queries:
            results = self.search(query)
            all_results[query] = results
            time.sleep(1)  # Be respectful to the search engine
        
        return all_results
    
    def format_results(self, results: List[Dict]) -> str:
        """
        Format search results for LLM consumption.
        
        Args:
            results (List[Dict]): Search results
        
        Returns:
            str: Formatted text
        """
        if not results:
            return "No search results found."
        
        formatted = []
        for i, result in enumerate(results, 1):
            formatted.append(f"\n[Result {i}]")
            formatted.append(f"Title: {result['title']}")
            formatted.append(f"Source: {result['source']}")
            formatted.append(f"Content: {result['snippet']}")
            formatted.append(f"URL: {result['link']}")
        
        return '\n'.join(formatted)
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain name from URL."""
        try:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc
            return domain.replace('www.', '')
        except:
            return 'Unknown'
    
    def create_search_queries(self, plan: str, user_query: str) -> List[str]:
        """
        Generate search queries from the plan.
        
        Args:
            plan (str): The execution plan
            user_query (str): Original user query
        
        Returns:
            List[str]: Search queries to execute
        """
        queries = []
        
        # Add the main query
        queries.append(user_query)
        
        # Extract research focus topics from plan
        lines = plan.split('\n')
        in_research = False
        
        for line in lines:
            line = line.strip()
            
            if 'RESEARCH FOCUS:' in line:
                in_research = True
            elif in_research and line.startswith('-'):
                topic = line[1:].strip()
                if topic and len(topic) > 3:
                    queries.append(topic)
            elif in_research and line and not line.startswith('-'):
                in_research = False
        
        # Limit to 3-4 queries to avoid overload
        return queries[:4]


# Global instance
web_searcher = WebSearcher()


if __name__ == "__main__":
    """Demo: How to use web search"""
    print("=" * 60)
    print("Web Search Demo")
    print("=" * 60)
    
    # Test search
    query = "what is machine learning"
    print(f"\n🔍 Searching for: {query}")
    print("-" * 60)
    
    searcher = WebSearcher()
    results = searcher.search(query, max_results=3)
    
    if results:
        print("\n📋 Search Results:")
        print("=" * 60)
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result['title']}")
            print(f"   Source: {result['source']}")
            print(f"   {result['snippet'][:150]}...")
            print(f"   URL: {result['link']}")
    
    # Test multiple queries
    print("\n" + "=" * 60)
    print("Testing Multiple Queries")
    print("=" * 60)
    
    queries = ["quantum computing basics", "neural networks explained"]
    all_results = searcher.search_multiple(queries)
    
    for query, results in all_results.items():
        print(f"\n📌 {query}: {len(results)} results")
    
    print("\n✅ Web search is working!")
    print("🎯 Now the Research Agent can search the web!")
