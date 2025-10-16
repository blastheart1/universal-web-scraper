"""
Simple Cell Cleaner - Lightweight text processing for individual cells
"""
import os
import openai
import logging
import re
import asyncio
import time
from typing import Optional
from collections import deque

logger = logging.getLogger(__name__)

class SimpleCellCleaner:
    """
    Lightweight cell cleaner that uses OpenAI directly for text processing
    """
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        # Use gpt-4o-mini for best rate limits and cost efficiency
        # Rate limits: 10,000 RPM, 1M TPM (much higher than gpt-4o)
        self.model = "gpt-4o-mini"
        self.max_tokens = 2000  # Increased for large clinic data
        self.temperature = 0.1  # Low temperature for consistent formatting
        
        # Rate limiting for gpt-4o-mini: 10,000 RPM, 1M TPM
        self.request_times = deque()
        self.max_requests_per_minute = 500  # Conservative limit (10,000/20 for safety)
        self.min_interval = 0.1  # Minimum 100ms between requests
        
        # Usage tracking
        self.total_requests = 0
        self.total_tokens_used = 0
        self.total_cost = 0.0
        self.cost_per_1k_tokens = 0.15  # gpt-4o-mini pricing: $0.15 per 1M tokens
    
    async def clean_text(self, text: str, column: str) -> dict:
        """
        Clean a single cell's text content
        """
        try:
            logger.info(f"🧹 Cell Cleaner: Processing column '{column}' (text length: {len(text)} chars)")
            
            # First try basic Python cleaning
            basic_cleaned = self._basic_cleaning(text)
            
            # If text is very messy or long, use AI
            if self._needs_ai_cleaning(text, basic_cleaned):
                logger.info(f"🤖 Cell Cleaner: AI cleaning required for column '{column}' (complex data detected)")
                try:
                    ai_cleaned = await self._ai_cleaning(text, column)
                    logger.info(f"✅ Cell Cleaner: AI cleaning successful for column '{column}'")
                    return {
                        "cleaned_text": ai_cleaned,
                        "processing_method": "ai_cleaning",
                        "confidence": 0.9
                    }
                except Exception as ai_error:
                    logger.warning(f"⚠️ Cell Cleaner: AI cleaning failed for column '{column}', using basic: {ai_error}")
                    return {
                        "cleaned_text": basic_cleaned,
                        "processing_method": "basic_cleaning",
                        "confidence": 0.7
                    }
            else:
                logger.info(f"🔧 Cell Cleaner: Using basic cleaning for column '{column}' (simple data)")
                return {
                    "cleaned_text": basic_cleaned,
                    "processing_method": "basic_cleaning",
                    "confidence": 0.8
                }
                
        except Exception as e:
            logger.error(f"❌ Cell Cleaner: Error processing column '{column}': {e}")
            return {
                "cleaned_text": text.strip(),
                "processing_method": "no_processing",
                "confidence": 0.0
            }
    
    def _basic_cleaning(self, text: str) -> str:
        """Basic Python-based text cleaning"""
        if not text:
            return ""
        
        # Remove extra whitespace
        cleaned = re.sub(r'\s+', ' ', text.strip())
        
        # Remove common HTML artifacts
        cleaned = re.sub(r'[^\w\s\-.,()@:/]', '', cleaned)
        
        # Remove excessive punctuation
        cleaned = re.sub(r'[.]{3,}', '...', cleaned)
        
        return cleaned
    
    def _needs_ai_cleaning(self, original: str, basic_cleaned: str) -> bool:
        """Determine if text needs AI cleaning"""
        # Use AI if:
        # 1. Text is very long (>500 chars) - clinic data is typically large
        # 2. Contains lots of formatting issues
        # 3. Has multiple lines that need structuring
        # 4. Contains structured data patterns
        
        if len(original) > 500:  # Increased threshold for clinic data
            return True
        
        if '\n' in original and len(original.split('\n')) > 5:  # More lines
            return True
        
        if original.count('  ') > 10:  # Lots of formatting issues
            return True
        
        # Check for structured data patterns
        if self._contains_structured_data(original):
            return True
        
        return False
    
    async def _ai_cleaning(self, text: str, column: str) -> str:
        """AI-based text cleaning with intelligent formatting and rate limiting"""
        
        # Apply rate limiting
        await self._rate_limit()
        
        # Check if text contains structured data that should be formatted as table
        is_structured = self._contains_structured_data(text)
        logger.info(f"📊 Cell Cleaner: Data analysis for column '{column}' - Structured: {is_structured}")
        
        if is_structured:
            prompt = f"""Clean and structure this text data from column '{column}'. This appears to contain structured information.

{text}

Please:
1. Extract all structured information (names, addresses, phone numbers, emails, dates, etc.)
2. Identify the data type (business listings, contact info, product data, etc.)
3. Format as a clean table with appropriate columns based on the data type
4. Remove unnecessary formatting and boilerplate
5. Keep all important details but make it readable

Format the output as a markdown table if there are multiple records, or as structured text if it's a single record. Use appropriate column headers based on the data type."""

        else:
            prompt = f"""Clean and structure this text data from column '{column}':

{text}

Please:
1. Remove unnecessary formatting and boilerplate
2. Extract key information clearly  
3. Structure the data in a readable format
4. Keep all important details but make it concise

Return only the cleaned text, no explanations."""

        # Log request details
        input_tokens = len(prompt.split())  # Rough estimate
        logger.info(f"🚀 Cell Cleaner: Sending AI request for column '{column}' (estimated input tokens: {input_tokens})")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a data cleaning expert. Clean and structure text data efficiently. If the data contains structured information (business listings, contact info, product data, etc.), format it as a table with appropriate columns. Be smart about identifying data types and creating relevant column headers."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens  # Use configured max tokens
            )
            
            # Extract usage information
            usage = response.usage
            prompt_tokens = usage.prompt_tokens
            completion_tokens = usage.completion_tokens
            total_tokens = usage.total_tokens
            
            # Calculate cost
            cost = (total_tokens / 1000000) * self.cost_per_1k_tokens  # Convert to cost per 1M tokens
            
            # Update tracking
            self.total_requests += 1
            self.total_tokens_used += total_tokens
            self.total_cost += cost
            
            # Log detailed usage
            logger.info(f"💰 Cell Cleaner: AI request completed for column '{column}'")
            logger.info(f"   📊 Tokens - Prompt: {prompt_tokens}, Completion: {completion_tokens}, Total: {total_tokens}")
            logger.info(f"   💵 Cost: ${cost:.6f} (Total session: ${self.total_cost:.6f})")
            logger.info(f"   📈 Session stats - Requests: {self.total_requests}, Total tokens: {self.total_tokens_used}")
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.warning(f"❌ Cell Cleaner: AI cleaning failed for column '{column}': {e}")
            # Fallback to basic cleaning
            return self._basic_cleaning(text)
    
    async def _rate_limit(self):
        """Apply rate limiting to prevent API overload"""
        current_time = time.time()
        
        # Remove requests older than 1 minute
        while self.request_times and current_time - self.request_times[0] > 60:
            self.request_times.popleft()
        
        # Check if we're at the limit
        if len(self.request_times) >= self.max_requests_per_minute:
            sleep_time = 60 - (current_time - self.request_times[0])
            if sleep_time > 0:
                logger.info(f"Rate limit reached, sleeping for {sleep_time:.2f} seconds")
                await asyncio.sleep(sleep_time)
        
        # Ensure minimum interval between requests
        if self.request_times:
            time_since_last = current_time - self.request_times[-1]
            if time_since_last < self.min_interval:
                sleep_time = self.min_interval - time_since_last
                await asyncio.sleep(sleep_time)
        
        # Record this request
        self.request_times.append(time.time())
    
    def get_usage_stats(self) -> dict:
        """Get current usage statistics"""
        return {
            "total_requests": self.total_requests,
            "total_tokens_used": self.total_tokens_used,
            "total_cost": self.total_cost,
            "average_tokens_per_request": self.total_tokens_used / max(self.total_requests, 1),
            "average_cost_per_request": self.total_cost / max(self.total_requests, 1),
            "model": self.model,
            "cost_per_1k_tokens": self.cost_per_1k_tokens
        }
    
    def _contains_structured_data(self, text: str) -> bool:
        """Check if text contains structured data that should be formatted as table"""
        # Universal patterns for structured data
        patterns = [
            # Contact information
            r'\b\d{2,3}\s?\d{3,4}\s?\d{3,4}\b',  # Phone numbers
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email addresses
            
            # Addresses (various formats)
            r'\d+[A-Za-z]?\/?\d*[A-Za-z]?[^,]*,\s*[A-Za-z\s]+(?:QLD|NSW|VIC|SA|WA|TAS|NT|ACT|NSW|VIC|QLD|SA|WA|TAS|NT)',  # Australian addresses
            r'\d+\s+[A-Za-z\s]+(?:St|Street|Ave|Avenue|Rd|Road|Dr|Drive|Blvd|Boulevard)',  # US addresses
            
            # Business/Organization patterns
            r'\b[A-Z][a-z]+\s+(?:Podiatry|Clinic|Medical|Health|Care|Centre|Center|Hospital|Group|Services|Solutions)\b',  # Business names
            r'\b[A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b',  # Multi-word names
            
            # Action/Interactive elements
            r'(?:Book here|Call now|View map|Learn more|Read more|Contact us|Get started)',  # Action buttons
            r'(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)',  # Days of week (hours)
            
            # Lists and counts
            r'\d+\s+(?:clinics?|locations?|offices?|branches?|stores?|items?|products?|services?)',  # Counts with categories
            
            # Structured data indicators
            r'\|',  # Pipe separators (common in tables)
            r'\n\s*\n',  # Multiple line breaks (list-like structure)
            r'(?:Name|Address|Phone|Email|Website|Hours|Location|Contact)',  # Common column headers
        ]
        
        matches = 0
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                matches += 1
        
        # Also check for list-like structure
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        if len(lines) > 3:  # Multiple lines suggest structured data
            matches += 1
        
        # If we find multiple patterns or have list-like structure, it's likely structured data
        return matches >= 2
