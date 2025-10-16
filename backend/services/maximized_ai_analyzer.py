"""
Maximized AI Analyzer - Optimized for OpenAI Rate Limits
Maximizes usage without exceeding limits
"""
import asyncio
import json
import logging
from typing import Dict, Any, List, Optional
from services.optimized_rate_limiter import GPT_4_1_MINI_LONG_CONTEXT_LIMITER, OptimizedRateLimiter
from services.keyword_enhanced_extractor import KeywordEnhancedExtractor
from services.fallback_data_cleaner import FallbackDataCleaner

logger = logging.getLogger(__name__)

class MaximizedAIAnalyzer:
    """
    AI Analyzer optimized to maximize OpenAI API usage
    without exceeding rate limits
    """
    
    def __init__(self, model: str = "gpt-4.1-mini", temperature: float = 0.1):
        """
        Initialize Maximized AI Analyzer
        """
        import openai
        import os
        
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")

        self.client = openai.OpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature
        
        # Use optimized rate limiter
        self.rate_limiter = GPT_4_1_MINI_LONG_CONTEXT_LIMITER
        
        # Global quota error tracking
        self.quota_exceeded = False
        self.quota_error_count = 0
        self.max_global_quota_errors = 3
        
        # Enhanced extractors
        self.keyword_extractor = KeywordEnhancedExtractor()
        self.fallback_cleaner = FallbackDataCleaner()
        
        logger.info(f"🚀 Maximized AI Analyzer: Initialized with {model}")
        logger.info(f"🚀 Rate Limits: {self.rate_limiter.config.rpm} RPM, {self.rate_limiter.config.tpm} TPM")
    
    async def analyze(self, discovered_data: Dict[str, Any], keywords: List[str], data_format: str) -> Dict[str, Any]:
        """
        Maximized analysis using optimal batching and rate limiting
        """
        logger.info(f"🚀 Maximized AI Analyzer: Starting analysis for {len(discovered_data.get('pages', {}))} pages")
        
        # Extract pages from discovered data
        pages = discovered_data.get('pages', {})
        if not pages:
            logger.warning("🚀 Maximized AI Analyzer: No pages found in discovered data")
            return {
                "schema": {},
                "data": [],
                "status": "error",
                "error": "No pages discovered"
            }
        
        try:
            # Step 1: Universal Python Extraction (90% of work)
            logger.info("🚀 Step 1: Universal Python Extraction")
            all_extracted_data = []
            
            for url, html in pages.items():
                logger.info(f"🚀 Extracting from: {url}")
                
                # Use universal extractor for each page
                extraction_result = await self._universal_extract_page(url, html, keywords)
                if extraction_result:
                    all_extracted_data.extend(extraction_result)
            
            logger.info(f"🚀 Universal extraction completed: {len(all_extracted_data)} records")
            
            # Step 2: Optimized AI Cleanup and Structuring
            if all_extracted_data:
                logger.info("🧠 Step 2: Optimized AI Cleanup and Structuring")
                cleaned_data = await self._optimized_ai_cleanup(all_extracted_data, keywords)
                
                # Create schema from cleaned data
                schema = self._create_schema_from_data(cleaned_data)
                
                return {
                    "schema": schema,
                    "data": cleaned_data,
                    "status": "success"
                }
            else:
                logger.warning("🚀 Maximized AI Analyzer: No data extracted from universal extraction")
                return {
                    "schema": {},
                    "data": [],
                    "status": "error",
                    "error": "No data extracted from pages"
                }
                
        except Exception as e:
            logger.error(f"🚀 Maximized AI Analyzer: Analysis failed: {e}")
            return {
                "schema": {},
                "data": [],
                "status": "error",
                "error": f"Analysis failed: {str(e)}"
            }
    
    async def _universal_extract_page(self, url: str, html: str, keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Extract data from a single page using keyword-enhanced methods
        """
        try:
            logger.info(f"🔍 Keyword-enhanced extraction from {url} with keywords: {keywords}")
            
            # Method 1: Keyword-enhanced HTML extraction
            html_data = self.keyword_extractor.extract_structured_data_with_keywords(html, url, keywords)
            
            # Method 2: Keyword-enhanced JavaScript extraction
            js_data = self.keyword_extractor.extract_javascript_data_with_keywords(html, url, keywords)
            
            # Method 3: Fallback to basic extraction if no keyword matches
            if not html_data and not js_data:
                logger.info(f"🔍 No keyword matches found, using basic extraction for {url}")
                basic_data = self._basic_extraction_fallback(html, url)
                html_data.extend(basic_data)
            
            # Combine all data
            all_data = html_data + js_data
            
            # Filter by relevance if we have keyword matches
            if keywords and all_data:
                relevant_data = self.keyword_extractor.filter_content_by_relevance(all_data, keywords, threshold=0.2)
                logger.info(f"🔍 Filtered to {len(relevant_data)} relevant records from {len(all_data)} total")
                return relevant_data
            
            logger.info(f"🚀 Keyword-enhanced extraction from {url}: {len(all_data)} records")
            return all_data
            
        except Exception as e:
            logger.warning(f"🚀 Keyword-enhanced extraction failed for {url}: {e}")
            # Fallback to basic extraction
            return self._basic_extraction_fallback(html, url)
    
    def _basic_extraction_fallback(self, html: str, url: str) -> List[Dict[str, Any]]:
        """Basic extraction fallback when keyword extraction fails"""
        try:
            from bs4 import BeautifulSoup
            
            soup = BeautifulSoup(html, 'lxml')
            extracted_data = []
            
            # Basic HTML content extraction
            for element in soup.find_all(['div', 'article', 'section', 'li', 'tr']):
                text = element.get_text().strip()
                if len(text) > 20:  # Only substantial content
                    record = {
                        'url': url,
                        'text': text,
                        'source': 'html_fallback',
                        'relevance_score': 0.1  # Low relevance for fallback
                    }
                    
                    # Extract basic structured information
                    self._extract_structured_info(record, text)
                    extracted_data.append(record)
            
            return extracted_data
            
        except Exception as e:
            logger.warning(f"🚀 Basic extraction fallback failed for {url}: {e}")
            return []
    
    def _extract_structured_info(self, record: Dict[str, Any], text: str):
        """Extract structured information from text"""
        import re
        
        # Extract phone numbers
        phone_match = re.search(r'(\+?[\d\s\-\(\)]{7,})', text)
        if phone_match:
            record['phone'] = phone_match.group(1)
        
        # Extract emails
        email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', text)
        if email_match:
            record['email'] = email_match.group(1)
        
        # Extract addresses
        address_match = re.search(r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)', text)
        if address_match:
            record['address'] = address_match.group(0)
        
        # Extract potential names/titles
        title_element = re.search(r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*', text)
        if title_element:
            record['title'] = title_element.group(0)
    
    def _extract_javascript_data(self, html: str, url: str) -> List[Dict[str, Any]]:
        """Extract JavaScript data using universal patterns"""
        import re
        import json
        
        js_data = []
        
        # Find script tags
        script_pattern = r'<script[^>]*>(.*?)</script>'
        scripts = re.findall(script_pattern, html, re.DOTALL)
        
        for script in scripts:
            # Look for JavaScript variable patterns
            patterns = [
                r'(\w+)\s*=\s*(\[.*?\]|\{.*?\});',
                r'window\.(\w+)\s*=\s*(\[.*?\]|\{.*?\});',
                r'var\s+(\w+)\s*=\s*(\[.*?\]|\{.*?\});',
                r'const\s+(\w+)\s*=\s*(\[.*?\]|\{.*?\});',
                r'let\s+(\w+)\s*=\s*(\[.*?\]|\{.*?\});'
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, script, re.DOTALL)
                for match in matches:
                    try:
                        var_name = match[0] if len(match) > 0 else 'unknown'
                        var_data = match[1] if len(match) > 1 else match[0]
                        
                        # Try to parse as JSON
                        try:
                            parsed = json.loads(var_data)
                            if isinstance(parsed, list):
                                for item in parsed:
                                    if isinstance(item, dict):
                                        item['url'] = url
                                        item['_source'] = f'js_{var_name}'
                                        js_data.append(item)
                            elif isinstance(parsed, dict):
                                parsed['url'] = url
                                parsed['_source'] = f'js_{var_name}'
                                js_data.append(parsed)
                        except:
                            # If not JSON, create a simple record
                            js_data.append({
                                'url': url,
                                'variable_name': var_name,
                                'data_preview': var_data[:200] + "..." if len(var_data) > 200 else var_data,
                                '_source': f'js_{var_name}'
                            })
                    except:
                        continue
        
        return js_data
    
    def _extract_structured_data(self, soup, url: str) -> List[Dict[str, Any]]:
        """Extract structured data (JSON-LD, microdata)"""
        structured_data = []
        
        # Extract JSON-LD
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                json_data = json.loads(script.string)
                if isinstance(json_data, list):
                    for item in json_data:
                        item['url'] = url
                        item['_source'] = 'json_ld'
                        structured_data.append(item)
                else:
                    json_data['url'] = url
                    json_data['_source'] = 'json_ld'
                    structured_data.append(json_data)
            except:
                continue
        
        # Extract microdata
        for element in soup.find_all(attrs={'itemscope': True}):
            record = {'url': url, '_source': 'microdata'}
            for prop in element.find_all(attrs={'itemprop': True}):
                key = prop.get('itemprop')
                value = prop.get('content') or prop.get_text().strip()
                record[key] = value
            if len(record) > 2:  # More than just url and _source
                structured_data.append(record)
        
        return structured_data
    
    async def _optimized_ai_cleanup(self, raw_data: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Optimized AI cleanup that maximizes rate limit usage
        """
        try:
            # Check if quota is already exceeded globally
            if self.quota_exceeded:
                logger.warning(f"🧠 Quota already exceeded globally. Using fallback cleaner.")
                return self.fallback_cleaner.clean_and_structure_data(raw_data, keywords)
            
            # Get current usage stats
            stats = self.rate_limiter.get_usage_stats()
            logger.info(f"📊 Current Usage: {stats['rpm_usage_percent']:.1f}% RPM, {stats['tpm_usage_percent']:.1f}% TPM")
            
            # Determine optimal batch size
            sample_texts = [str(record.get('text', ''))[:500] for record in raw_data[:10]]
            optimal_batch_size = self.rate_limiter.get_optimal_batch_size(sample_texts)
            
            logger.info(f"📊 Optimal batch size: {optimal_batch_size} records")
            
            # Process in optimal batches
            all_cleaned_data = []
            for i in range(0, len(raw_data), optimal_batch_size):
                # Check quota status before each batch
                if self.quota_exceeded:
                    logger.warning(f"🧠 Quota exceeded during processing. Stopping AI cleanup at batch {i//optimal_batch_size + 1}")
                    break
                
                batch = raw_data[i:i + optimal_batch_size]
                
                # Wait for rate limit if needed
                batch_text = str(batch)[:10000]  # Limit for estimation
                estimated_tokens = self.rate_limiter.estimate_tokens(batch_text)
                
                logger.info(f"🧠 Processing batch {i//optimal_batch_size + 1}: {len(batch)} records, ~{estimated_tokens} tokens")
                
                # Wait for rate limit
                await self.rate_limiter.wait_if_needed(estimated_tokens)
                
                # Process batch with AI
                batch_result = await self._process_batch_with_ai(batch, keywords)
                if batch_result:
                    all_cleaned_data.extend(batch_result)
                
                # Small delay between batches to be respectful
                await asyncio.sleep(0.1)
            
            logger.info(f"🧠 AI Cleanup completed: {len(all_cleaned_data)} cleaned records")
            return all_cleaned_data
            
        except Exception as e:
            logger.warning(f"🧠 Optimized AI Cleanup failed: {e}")
            # Fallback: use advanced fallback cleaner
            return self.fallback_cleaner.clean_and_structure_data(raw_data, keywords)
    
    async def _process_batch_with_ai(self, batch: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Process a batch of data with AI with smart retry logic
        """
        max_quota_retries = 3
        quota_retry_count = 0
        
        try:
            # Prepare data for AI processing
            data_sample = batch[:5] if len(batch) > 5 else batch
            data_summary = f"Total records: {len(batch)}, Sample: {len(data_sample)}"
            
            # Create optimized AI prompt
            prompt = f"""
You are a data cleaning and structuring expert. Clean and structure the following extracted data.

Target Keywords: {', '.join(keywords)}

Raw Data Sample:
{json.dumps(data_sample, indent=2)}

Instructions:
1. Clean and standardize the data
2. Extract relevant information based on keywords
3. Structure into consistent format
4. Remove duplicates and invalid entries
5. Return as JSON array of cleaned records

Return ONLY a valid JSON array. Do not include explanations.
"""
            
            # Estimate tokens for rate limiting
            estimated_tokens = self.rate_limiter.estimate_tokens(prompt)
            
            # Retry logic for quota errors
            while quota_retry_count < max_quota_retries:
                try:
                    response = await asyncio.to_thread(
                        self.client.chat.completions.create,
                        model=self.model,
                        messages=[
                            {"role": "system", "content": "You are a data cleaning expert. Return only valid JSON arrays."},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=self.temperature,
                        response_format={"type": "json_object"}
                    )
                    
                    # Success - reset quota retry count
                    quota_retry_count = 0
                    break
                    
                except Exception as e:
                    error_str = str(e).lower()
                    
                    # Check if it's a quota error
                    if 'quota' in error_str or 'insufficient_quota' in error_str:
                        quota_retry_count += 1
                        self.quota_error_count += 1
                        logger.warning(f"🧠 Quota error {quota_retry_count}/{max_quota_retries}: {e}")
                        
                        # Check global quota error count
                        if self.quota_error_count >= self.max_global_quota_errors:
                            self.quota_exceeded = True
                            logger.error(f"🧠 Global quota limit exceeded ({self.quota_error_count} errors). Stopping all AI processing.")
                            return self._basic_cleanup(batch)
                        
                        if quota_retry_count >= max_quota_retries:
                            logger.error(f"🧠 Max quota retries ({max_quota_retries}) exceeded. Falling back to basic cleanup.")
                            return self._basic_cleanup(batch)
                        
                        # Wait before retry (exponential backoff)
                        wait_time = min(2 ** quota_retry_count, 30)  # Max 30 seconds
                        logger.info(f"🧠 Waiting {wait_time}s before retry {quota_retry_count + 1}")
                        await asyncio.sleep(wait_time)
                        continue
                    
                    # For non-quota errors, fail immediately
                    else:
                        logger.warning(f"🧠 Non-quota error: {e}")
                        return self._basic_cleanup(batch)
            
            # Parse AI response
            try:
                content = response.choices[0].message.content.strip()
                ai_result = json.loads(content)
                
                if isinstance(ai_result, dict) and 'records' in ai_result:
                    cleaned_data = ai_result['records']
                elif isinstance(ai_result, list):
                    cleaned_data = ai_result
                else:
                    cleaned_data = [ai_result]
                
                logger.info(f"🧠 AI processed batch: {len(cleaned_data)} cleaned records")
                return cleaned_data
                
            except json.JSONDecodeError as e:
                logger.warning(f"🧠 AI response parsing failed: {e}")
                return self._basic_cleanup(batch)
                
        except Exception as e:
            logger.warning(f"🧠 AI batch processing failed: {e}")
            return self._basic_cleanup(batch)
    
    def _basic_cleanup(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Basic cleanup without AI"""
        cleaned_data = []
        seen = set()
        
        for record in raw_data:
            # Create hashable representation for deduplication
            try:
                record_key = tuple(sorted((k, str(v)) for k, v in record.items()))
                if record_key not in seen:
                    seen.add(record_key)
                    cleaned_data.append(record)
            except:
                cleaned_data.append(record)
        
        return cleaned_data
    
    def _create_schema_from_data(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create schema from cleaned data"""
        if not data:
            return {}
        
        # Analyze all fields in the data
        all_fields = set()
        for record in data:
            all_fields.update(record.keys())
        
        # Create schema
        schema = {
            "title": "Extracted Data Schema",
            "type": "object",
            "properties": {}
        }
        
        for field in all_fields:
            if field not in ['_source', 'url']:  # Skip metadata fields
                schema["properties"][field] = {
                    "type": "string",
                    "description": f"Extracted {field} information"
                }
        
        return schema
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get current usage statistics"""
        return self.rate_limiter.get_usage_stats()
