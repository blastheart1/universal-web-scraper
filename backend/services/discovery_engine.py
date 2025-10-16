"""
Discovery Engine - Crawls and parses websites
Uses httpx for async HTTP requests and BeautifulSoup for parsing
"""
import asyncio
import httpx
from bs4 import BeautifulSoup
from typing import Dict, List, Set, Any
from urllib.parse import urljoin, urlparse
import logging

logger = logging.getLogger(__name__)

class DiscoveryEngine:
    def __init__(self, timeout: int = 30, max_concurrent: int = 5):
        self.timeout = timeout
        self.max_concurrent = max_concurrent
        self.visited_urls: Set[str] = set()
        
    async def discover(self, start_url: str, max_depth: int = 2) -> Dict[str, Any]:
        """
        Discover and analyze website structure
        """
        discovered_data = {
            "pages": {},  # Changed to dict to store URL -> HTML content
            "structure": {},
            "content_types": set(),
            "metadata": {}
        }
        
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            await self._crawl_recursive(
                client, 
                start_url, 
                start_url, 
                discovered_data, 
                depth=0, 
                max_depth=max_depth
            )
        
        # Convert sets to lists for JSON serialization
        discovered_data["content_types"] = list(discovered_data["content_types"])
        
        return discovered_data
    
    async def _crawl_recursive(
        self, 
        client: httpx.AsyncClient, 
        url: str, 
        base_url: str,
        discovered_data: Dict,
        depth: int,
        max_depth: int
    ):
        """
        Recursively crawl pages up to max_depth
        """
        if depth > max_depth or url in self.visited_urls:
            return
        
        # Check if URL is within the same domain
        if not self._is_same_domain(url, base_url):
            return
        
        self.visited_urls.add(url)
        
        try:
            response = await client.get(url)
            response.raise_for_status()
            
            # Parse the page
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Store HTML content for AI analysis
            discovered_data["pages"][url] = response.text
            
            # Extract page information for structure analysis
            page_info = self._extract_page_info(soup, url)
            
            # Track content types
            discovered_data["content_types"].update(page_info["content_types"])
            
            logger.info(f"🔍 Discovery: Stored HTML content for {url} ({len(response.text)} chars)")
            
            # Extract links for further crawling
            if depth < max_depth:
                links = self._extract_links(soup, url)
                
                # Limit concurrent requests
                semaphore = asyncio.Semaphore(self.max_concurrent)
                
                async def crawl_with_limit(link):
                    async with semaphore:
                        await self._crawl_recursive(
                            client, link, base_url, discovered_data, depth + 1, max_depth
                        )
                
                # Crawl links concurrently
                tasks = [crawl_with_limit(link) for link in links[:10]]  # Limit links per page
                await asyncio.gather(*tasks, return_exceptions=True)
                
        except Exception as e:
            logger.error(f"Error crawling {url}: {str(e)}")
    
    def _extract_page_info(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """
        Extract structured information from a page
        """
        # Get title
        title = soup.find('title')
        title_text = title.get_text(strip=True) if title else ""
        
        # Get meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        description = meta_desc.get('content', '') if meta_desc else ""
        
        # Identify content types present
        content_types = set()
        if soup.find_all('table'):
            content_types.add('table')
        if soup.find_all('article'):
            content_types.add('article')
        if soup.find_all(['ul', 'ol']):
            content_types.add('list')
        if soup.find_all('form'):
            content_types.add('form')
        
        # Extract headings structure
        headings = []
        for heading in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            headings.append({
                "level": heading.name,
                "text": heading.get_text(strip=True)
            })
        
        # Extract main content sections
        main_content = soup.find('main') or soup.find('article') or soup.find('body')
        paragraphs = []
        if main_content:
            paragraphs = [p.get_text(strip=True) for p in main_content.find_all('p')[:5]]
        
        return {
            "url": url,
            "title": title_text,
            "description": description,
            "content_types": list(content_types),
            "headings": headings,
            "sample_content": paragraphs
        }
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """
        Extract and normalize all links from the page
        """
        links = []
        for anchor in soup.find_all('a', href=True):
            href = anchor['href']
            full_url = urljoin(base_url, href)
            
            # Only include http/https links
            if full_url.startswith(('http://', 'https://')):
                links.append(full_url)
        
        return list(set(links))  # Remove duplicates
    
    def _is_same_domain(self, url1: str, url2: str) -> bool:
        """
        Check if two URLs belong to the same domain
        """
        domain1 = urlparse(url1).netloc
        domain2 = urlparse(url2).netloc
        return domain1 == domain2

