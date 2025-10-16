"""
Universal Data Extractor - Enhanced with Playwright, js2py, and requests-html
Extracts data from ANY website using multiple strategies
"""
import asyncio
import json
import re
import logging
from typing import Dict, Any, List, Optional
from bs4 import BeautifulSoup
import httpx
from playwright.async_api import async_playwright
# import js2py  # Temporarily disabled due to compatibility issues
from requests_html import HTMLSession
import lxml.html

logger = logging.getLogger(__name__)

class UniversalExtractor:
    """
    Universal data extractor that works on ANY website
    Uses multiple strategies to extract maximum data
    """
    
    def __init__(self):
        self.session = HTMLSession()
        self.playwright = None
        self.browser = None
        
    async def __aenter__(self):
        """Async context manager entry"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=True)
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    async def extract_all_data(self, url: str, keywords: List[str]) -> Dict[str, Any]:
        """
        Extract data using ALL available strategies
        Returns comprehensive data from multiple sources
        """
        logger.info(f"🚀 Universal Extractor: Starting comprehensive extraction for {url}")
        
        results = {
            'url': url,
            'keywords': keywords,
            'extraction_methods': {},
            'total_records': 0,
            'data_sources': [],
            'extracted_data': []
        }
        
        try:
            # Strategy 1: Static HTML extraction
            logger.info("📄 Strategy 1: Static HTML extraction")
            html_data = await self._extract_static_html(url)
            if html_data:
                results['extraction_methods']['static_html'] = len(html_data)
                results['extracted_data'].extend(html_data)
                results['data_sources'].append('static_html')
            
            # Strategy 2: Dynamic content with Playwright
            logger.info("🎭 Strategy 2: Dynamic content with Playwright")
            playwright_data = await self._extract_with_playwright(url)
            if playwright_data:
                results['extraction_methods']['playwright'] = len(playwright_data)
                results['extracted_data'].extend(playwright_data)
                results['data_sources'].append('playwright')
            
            # Strategy 3: JavaScript execution with js2py
            logger.info("⚡ Strategy 3: JavaScript execution with js2py")
            js_data = await self._extract_js_data(url)
            if js_data:
                results['extraction_methods']['javascript'] = len(js_data)
                results['extracted_data'].extend(js_data)
                results['data_sources'].append('javascript')
            
            # Strategy 4: requests-html with JavaScript rendering
            logger.info("🌐 Strategy 4: requests-html with JS rendering")
            requests_html_data = await self._extract_with_requests_html(url)
            if requests_html_data:
                results['extraction_methods']['requests_html'] = len(requests_html_data)
                results['extracted_data'].extend(requests_html_data)
                results['data_sources'].append('requests_html')
            
            # Strategy 5: API endpoint discovery
            logger.info("🔍 Strategy 5: API endpoint discovery")
            api_data = await self._discover_api_endpoints(url)
            if api_data:
                results['extraction_methods']['api_endpoints'] = len(api_data)
                results['extracted_data'].extend(api_data)
                results['data_sources'].append('api_endpoints')
            
            # Strategy 6: Structured data extraction
            logger.info("📊 Strategy 6: Structured data extraction")
            structured_data = await self._extract_structured_data(url)
            if structured_data:
                results['extraction_methods']['structured_data'] = len(structured_data)
                results['extracted_data'].extend(structured_data)
                results['data_sources'].append('structured_data')
            
            # Clean and deduplicate data
            results['extracted_data'] = self._clean_and_deduplicate(results['extracted_data'])
            results['total_records'] = len(results['extracted_data'])
            
            logger.info(f"🎯 Universal Extractor: Extracted {results['total_records']} records using {len(results['data_sources'])} methods")
            
            return results
            
        except Exception as e:
            logger.error(f"🚨 Universal Extractor: Error during extraction: {e}")
            return results
    
    async def _extract_static_html(self, url: str) -> List[Dict[str, Any]]:
        """Extract data from static HTML using BeautifulSoup"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                html = response.text
                
            soup = BeautifulSoup(html, 'lxml')
            data = []
            
            # Extract common data patterns
            # Business listings
            for listing in soup.find_all(['div', 'article', 'section'], class_=re.compile(r'(listing|item|card|business|clinic|store)', re.I)):
                record = self._extract_record_from_element(listing)
                if record:
                    data.append(record)
            
            # Table data
            for table in soup.find_all('table'):
                for row in table.find_all('tr'):
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        record = {}
                        for i, cell in enumerate(cells):
                            record[f'field_{i}'] = cell.get_text().strip()
                        if record:
                            data.append(record)
            
            logger.info(f"📄 Static HTML: Extracted {len(data)} records")
            return data
            
        except Exception as e:
            logger.warning(f"📄 Static HTML extraction failed: {e}")
            return []
    
    async def _extract_with_playwright(self, url: str) -> List[Dict[str, Any]]:
        """Extract data using Playwright for dynamic content"""
        try:
            if not self.browser:
                return []
                
            page = await self.browser.new_page()
            await page.goto(url)
            
            # Wait for dynamic content to load
            try:
                await page.wait_for_selector('body', timeout=10000)
                await asyncio.sleep(2)  # Additional wait for dynamic content
            except:
                pass
            
            # Extract data after JavaScript execution
            html = page.content()
            soup = BeautifulSoup(html, 'lxml')
            data = []
            
            # Look for dynamically loaded content
            for element in soup.find_all(['div', 'article', 'section'], class_=re.compile(r'(listing|item|card|business|clinic|store|product)', re.I)):
                record = self._extract_record_from_element(element)
                if record:
                    data.append(record)
            
            # Extract from JavaScript variables
            js_data = self._extract_js_variables_from_html(html)
            data.extend(js_data)
            
            await page.close()
            logger.info(f"🎭 Playwright: Extracted {len(data)} records")
            return data
            
        except Exception as e:
            logger.warning(f"🎭 Playwright extraction failed: {e}")
            return []
    
    async def _extract_js_data(self, url: str) -> List[Dict[str, Any]]:
        """Extract data using js2py for JavaScript execution"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                html = response.text
            
            # Extract JavaScript variables
            js_data = self._extract_js_variables_from_html(html)
            
            # Enhanced JavaScript variable extraction (without js2py)
            try:
                # Find script tags with data
                soup = BeautifulSoup(html, 'lxml')
                scripts = soup.find_all('script', type='text/javascript')
                
                for script in scripts:
                    if script.string:
                        # Extract JavaScript variables using regex patterns
                        js_vars = self._extract_js_variables_from_html(script.string)
                        js_data.extend(js_vars)
                            
            except Exception as e:
                logger.warning(f"⚡ JavaScript extraction failed: {e}")
            
            logger.info(f"⚡ JavaScript: Extracted {len(js_data)} records")
            return js_data
            
        except Exception as e:
            logger.warning(f"⚡ JavaScript extraction failed: {e}")
            return []
    
    async def _extract_with_requests_html(self, url: str) -> List[Dict[str, Any]]:
        """Extract data using requests-html with JavaScript rendering"""
        try:
            r = self.session.get(url)
            r.html.render(timeout=20)
            
            data = []
            soup = BeautifulSoup(r.html.html, 'lxml')
            
            # Extract data after JavaScript rendering
            for element in soup.find_all(['div', 'article', 'section'], class_=re.compile(r'(listing|item|card|business|clinic|store|product)', re.I)):
                record = self._extract_record_from_element(element)
                if record:
                    data.append(record)
            
            logger.info(f"🌐 requests-html: Extracted {len(data)} records")
            return data
            
        except Exception as e:
            logger.warning(f"🌐 requests-html extraction failed: {e}")
            return []
    
    async def _discover_api_endpoints(self, url: str) -> List[Dict[str, Any]]:
        """Discover and extract data from API endpoints"""
        try:
            if not self.browser:
                return []
                
            page = await self.browser.new_page()
            
            # Monitor network requests
            api_data = []
            
            def handle_response(response):
                try:
                    if response.url != url and any(ext in response.url for ext in ['.json', '/api/', '/data/']):
                        if response.status == 200:
                            try:
                                data = response.json()
                                if isinstance(data, list):
                                    api_data.extend(data)
                                elif isinstance(data, dict):
                                    api_data.append(data)
                            except:
                                pass
                except:
                    pass
            
            page.on("response", handle_response)
            await page.goto(url)
            await page.wait_for_load_state("networkidle")
            await page.close()
            
            logger.info(f"🔍 API Discovery: Found {len(api_data)} records from API endpoints")
            return api_data
            
        except Exception as e:
            logger.warning(f"🔍 API discovery failed: {e}")
            return []
    
    async def _extract_structured_data(self, url: str) -> List[Dict[str, Any]]:
        """Extract structured data (JSON-LD, microdata)"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                html = response.text
            
            soup = BeautifulSoup(html, 'lxml')
            data = []
            
            # Extract JSON-LD
            for script in soup.find_all('script', type='application/ld+json'):
                try:
                    json_data = json.loads(script.string)
                    if isinstance(json_data, list):
                        data.extend(json_data)
                    else:
                        data.append(json_data)
                except:
                    continue
            
            # Extract microdata
            for element in soup.find_all(attrs={'itemscope': True}):
                record = {}
                for prop in element.find_all(attrs={'itemprop': True}):
                    key = prop.get('itemprop')
                    value = prop.get('content') or prop.get_text().strip()
                    record[key] = value
                if record:
                    data.append(record)
            
            logger.info(f"📊 Structured Data: Extracted {len(data)} records")
            return data
            
        except Exception as e:
            logger.warning(f"📊 Structured data extraction failed: {e}")
            return []
    
    def _extract_record_from_element(self, element) -> Optional[Dict[str, Any]]:
        """Extract a record from an HTML element"""
        try:
            record = {}
            
            # Extract text content
            text = element.get_text().strip()
            if len(text) < 10:  # Skip elements with too little content
                return None
            
            # Extract common fields
            record['text'] = text
            
            # Extract links
            links = element.find_all('a', href=True)
            if links:
                record['links'] = [link['href'] for link in links]
            
            # Extract phone numbers
            phone_match = re.search(r'(\+?[\d\s\-\(\)]{7,})', text)
            if phone_match:
                record['phone'] = phone_match.group(1)
            
            # Extract emails
            email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', text)
            if email_match:
                record['email'] = email_match.group(1)
            
            # Extract addresses (simple pattern)
            address_patterns = [
                r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)',
                r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)[^,]*,\s*[A-Za-z\s]+,\s*[A-Z]{2}\s*\d{5}'
            ]
            
            for pattern in address_patterns:
                address_match = re.search(pattern, text)
                if address_match:
                    record['address'] = address_match.group(0)
                    break
            
            # Extract titles/names (usually in headings or strong tags)
            title_element = element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'strong', 'b'])
            if title_element:
                record['title'] = title_element.get_text().strip()
            
            return record if len(record) > 1 else None
            
        except Exception as e:
            logger.warning(f"Element extraction failed: {e}")
            return None
    
    def _extract_js_variables_from_html(self, html: str) -> List[Dict[str, Any]]:
        """Extract JavaScript variables from HTML"""
        data = []
        
        # Common JavaScript variable patterns
        patterns = [
            r'window\.(\w+)\s*=\s*(\[.*?\]|\{.*?\});',
            r'var\s+(\w+)\s*=\s*(\[.*?\]|\{.*?\});',
            r'const\s+(\w+)\s*=\s*(\[.*?\]|\{.*?\});',
            r'let\s+(\w+)\s*=\s*(\[.*?\]|\{.*?\});',
            r'(\w+)\.(\w+)\s*=\s*(\[.*?\]|\{.*?\});'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, html, re.DOTALL)
            for match in matches:
                try:
                    var_name = match[0] if len(match) > 0 else 'unknown'
                    var_data = match[1] if len(match) > 1 else match[0]
                    
                    # Try to parse as JSON
                    try:
                        parsed_data = json.loads(var_data)
                        if isinstance(parsed_data, list):
                            for item in parsed_data:
                                if isinstance(item, dict):
                                    item['_source'] = f'js_variable_{var_name}'
                                    data.append(item)
                        elif isinstance(parsed_data, dict):
                            parsed_data['_source'] = f'js_variable_{var_name}'
                            data.append(parsed_data)
                    except:
                        # If not JSON, try to extract structured data
                        structured_data = self._extract_structured_from_js(var_data)
                        for item in structured_data:
                            item['_source'] = f'js_variable_{var_name}'
                            data.append(item)
                except:
                    continue
        
        return data
    
    def _extract_structured_from_js(self, js_string: str) -> List[Dict[str, Any]]:
        """Extract structured data from JavaScript string"""
        data = []
        
        # Look for object patterns
        object_pattern = r'\{[^{}]*\}'
        objects = re.findall(object_pattern, js_string)
        
        for obj_str in objects:
            try:
                # Try to clean and parse
                cleaned = obj_str.replace("'", '"').replace('\\', '')
                parsed = json.loads(cleaned)
                if isinstance(parsed, dict):
                    data.append(parsed)
            except:
                continue
        
        return data
    
    def _process_js_variable(self, var_data: Any, var_name: str) -> List[Dict[str, Any]]:
        """Process JavaScript variable data"""
        data = []
        
        if isinstance(var_data, list):
            for item in var_data:
                if isinstance(item, dict):
                    item['_source'] = f'js_execution_{var_name}'
                    data.append(item)
        elif isinstance(var_data, dict):
            var_data['_source'] = f'js_execution_{var_name}'
            data.append(var_data)
        
        return data
    
    def _clean_and_deduplicate(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Clean and deduplicate extracted data"""
        if not data:
            return []
        
        # Remove duplicates based on content similarity
        seen = set()
        cleaned_data = []
        
        for record in data:
            # Create a hashable representation
            record_key = tuple(sorted(record.items()))
            if record_key not in seen:
                seen.add(record_key)
                cleaned_data.append(record)
        
        return cleaned_data
