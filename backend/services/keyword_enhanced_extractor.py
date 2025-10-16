"""
Keyword-Enhanced Universal Extractor
Implements keyword-driven extraction for better precision and efficiency
"""
import re
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from bs4 import BeautifulSoup
from difflib import SequenceMatcher
import unicodedata

logger = logging.getLogger(__name__)

class KeywordEnhancedExtractor:
    """
    Enhanced extractor that uses keywords to focus extraction on relevant content
    """
    
    def __init__(self):
        # Keyword synonyms and related terms
        self.keyword_synonyms = {
            'name': ['name', 'title', 'business', 'company', 'clinic', 'practice', 'center', 'office'],
            'address': ['address', 'location', 'street', 'avenue', 'road', 'place', 'where'],
            'phone': ['phone', 'telephone', 'tel', 'call', 'contact', 'number', 'mobile'],
            'email': ['email', 'e-mail', 'mail', 'contact', 'reach'],
            'services': ['services', 'treatment', 'care', 'specialty', 'expertise', 'what we do'],
            'hours': ['hours', 'time', 'open', 'schedule', 'when', 'availability'],
            'website': ['website', 'site', 'web', 'url', 'link', 'online']
        }
        
        # Context indicators for relevance
        self.context_indicators = [
            'clinic', 'practice', 'center', 'office', 'hospital', 'medical',
            'contact', 'location', 'address', 'phone', 'email', 'services',
            'appointment', 'booking', 'schedule', 'hours', 'availability'
        ]
        
        # Data cleaning patterns
        self.cleaning_patterns = {
            'phone': r'(\+?[\d\s\-\(\)]{7,})',
            'email': r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            'address': r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)',
            'url': r'https?://[^\s<>"{}|\\^`\[\]]+',
            'postal_code': r'\b[A-Za-z]\d[A-Za-z] ?\d[A-Za-z]\d\b'
        }
    
    def calculate_content_relevance(self, text: str, keywords: List[str]) -> float:
        """
        Calculate how relevant content is to the target keywords
        Returns score between 0.0 and 1.0
        """
        if not text or not keywords:
            return 0.0
        
        text_lower = text.lower()
        keyword_lower = [k.lower() for k in keywords]
        
        # Exact keyword matching (40% weight)
        exact_matches = sum(1 for keyword in keyword_lower if keyword in text_lower)
        exact_score = min(exact_matches / len(keyword_lower), 1.0)
        
        # Synonym matching (30% weight)
        synonym_score = self._calculate_synonym_score(text_lower, keyword_lower)
        
        # Context indicator matching (20% weight)
        context_score = self._calculate_context_score(text_lower)
        
        # Length and structure bonus (10% weight)
        structure_score = self._calculate_structure_score(text)
        
        # Combined relevance score
        relevance = (exact_score * 0.4) + (synonym_score * 0.3) + (context_score * 0.2) + (structure_score * 0.1)
        
        return min(relevance, 1.0)
    
    def _calculate_synonym_score(self, text: str, keywords: List[str]) -> float:
        """Calculate score based on keyword synonyms"""
        total_synonyms = 0
        matched_synonyms = 0
        
        for keyword in keywords:
            synonyms = self.keyword_synonyms.get(keyword, [keyword])
            total_synonyms += len(synonyms)
            
            for synonym in synonyms:
                if synonym in text:
                    matched_synonyms += 1
        
        return matched_synonyms / total_synonyms if total_synonyms > 0 else 0.0
    
    def _calculate_context_score(self, text: str) -> float:
        """Calculate score based on context indicators"""
        context_matches = sum(1 for indicator in self.context_indicators if indicator in text)
        return min(context_matches / 5.0, 1.0)  # Normalize to max 1.0
    
    def _calculate_structure_score(self, text: str) -> float:
        """Calculate score based on text structure and quality"""
        # Check for structured data indicators
        structure_indicators = [':', '|', '\n', '\t', '•', '-', '*']
        structure_count = sum(1 for char in structure_indicators if char in text)
        
        # Check for reasonable length (not too short, not too long)
        length_score = 1.0 if 20 <= len(text) <= 500 else 0.5
        
        # Check for mixed case (indicates proper names)
        case_score = 1.0 if any(c.isupper() for c in text) and any(c.islower() for c in text) else 0.5
        
        return (structure_count * 0.3 + length_score * 0.4 + case_score * 0.3) / 2.0
    
    def filter_content_by_relevance(self, content_list: List[Dict[str, Any]], keywords: List[str], threshold: float = 0.3) -> List[Dict[str, Any]]:
        """
        Filter content based on keyword relevance
        """
        relevant_content = []
        
        for content in content_list:
            text = content.get('text', '')
            relevance_score = self.calculate_content_relevance(text, keywords)
            
            if relevance_score >= threshold:
                content['relevance_score'] = relevance_score
                relevant_content.append(content)
        
        # Sort by relevance score (highest first)
        relevant_content.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        logger.info(f"🔍 Filtered {len(relevant_content)} relevant items from {len(content_list)} total (threshold: {threshold})")
        return relevant_content
    
    def extract_structured_data_with_keywords(self, html: str, url: str, keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Extract structured data with keyword focus
        """
        soup = BeautifulSoup(html, 'lxml')
        extracted_data = []
        
        # Extract from different HTML elements
        elements_to_check = [
            ('div', 'class'),
            ('div', 'id'),
            ('article', None),
            ('section', None),
            ('li', None),
            ('tr', None),
            ('td', None),
            ('p', None),
            ('span', 'class')
        ]
        
        for tag_name, attr_name in elements_to_check:
            if attr_name:
                elements = soup.find_all(tag_name, {attr_name: True})
            else:
                elements = soup.find_all(tag_name)
            
            for element in elements:
                text = element.get_text().strip()
                if len(text) < 10:  # Skip very short content
                    continue
                
                # Calculate relevance
                relevance_score = self.calculate_content_relevance(text, keywords)
                
                if relevance_score > 0.2:  # Only process relevant content
                    record = {
                        'url': url,
                        'text': text,
                        'source': f'{tag_name}_{attr_name or "content"}',
                        'relevance_score': relevance_score,
                        'element_tag': tag_name,
                        'element_attrs': dict(element.attrs) if element.attrs else {}
                    }
                    
                    # Extract structured information
                    self._extract_structured_info(record, text, keywords)
                    extracted_data.append(record)
        
        # Filter and sort by relevance
        relevant_data = self.filter_content_by_relevance(extracted_data, keywords, threshold=0.3)
        
        logger.info(f"🔍 Extracted {len(relevant_data)} relevant records from {url}")
        return relevant_data
    
    def _extract_structured_info(self, record: Dict[str, Any], text: str, keywords: List[str]):
        """Extract structured information based on keywords"""
        
        # Extract phone numbers
        phone_match = re.search(self.cleaning_patterns['phone'], text)
        if phone_match:
            record['phone'] = phone_match.group(1).strip()
        
        # Extract emails
        email_match = re.search(self.cleaning_patterns['email'], text)
        if email_match:
            record['email'] = email_match.group(1).strip()
        
        # Extract addresses
        address_match = re.search(self.cleaning_patterns['address'], text)
        if address_match:
            record['address'] = address_match.group(0).strip()
        
        # Extract URLs
        url_match = re.search(self.cleaning_patterns['url'], text)
        if url_match:
            record['website'] = url_match.group(0).strip()
        
        # Extract postal codes
        postal_match = re.search(self.cleaning_patterns['postal_code'], text)
        if postal_match:
            record['postal_code'] = postal_match.group(0).strip()
        
        # Extract potential names/titles (keyword-aware)
        if 'name' in [k.lower() for k in keywords]:
            name_candidates = self._extract_name_candidates(text)
            if name_candidates:
                record['name'] = name_candidates[0]  # Take the best candidate
        
        # Extract services (keyword-aware)
        if 'services' in [k.lower() for k in keywords]:
            services = self._extract_services(text)
            if services:
                record['services'] = services
    
    def _extract_name_candidates(self, text: str) -> List[str]:
        """Extract potential names from text"""
        # Look for capitalized words that could be names
        words = text.split()
        name_candidates = []
        
        for i, word in enumerate(words):
            if word.istitle() and len(word) > 2:
                # Check if it's part of a name phrase
                name_phrase = word
                j = i + 1
                while j < len(words) and words[j].istitle():
                    name_phrase += " " + words[j]
                    j += 1
                
                if len(name_phrase.split()) <= 4:  # Reasonable name length
                    name_candidates.append(name_phrase)
        
        return name_candidates[:3]  # Return top 3 candidates
    
    def _extract_services(self, text: str) -> str:
        """Extract services information"""
        # Look for service-related keywords
        service_keywords = [
            'podiatry', 'foot care', 'orthotics', 'gait analysis', 'diabetic foot care',
            'sports medicine', 'physical therapy', 'rehabilitation', 'treatment',
            'consultation', 'assessment', 'therapy', 'care'
        ]
        
        found_services = []
        text_lower = text.lower()
        
        for service in service_keywords:
            if service in text_lower:
                found_services.append(service.title())
        
        return ', '.join(found_services) if found_services else ''
    
    def extract_javascript_data_with_keywords(self, html: str, url: str, keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Extract JavaScript data with keyword filtering
        """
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
                        
                        # Check if this JavaScript data is relevant to keywords
                        relevance_score = self.calculate_content_relevance(var_data, keywords)
                        
                        if relevance_score > 0.2:  # Only process relevant JS data
                            try:
                                parsed = json.loads(var_data)
                                if isinstance(parsed, list):
                                    for item in parsed:
                                        if isinstance(item, dict):
                                            item['url'] = url
                                            item['_source'] = f'js_{var_name}'
                                            item['relevance_score'] = relevance_score
                                            js_data.append(item)
                                elif isinstance(parsed, dict):
                                    parsed['url'] = url
                                    parsed['_source'] = f'js_{var_name}'
                                    parsed['relevance_score'] = relevance_score
                                    js_data.append(parsed)
                            except:
                                # If not JSON, create a simple record
                                js_data.append({
                                    'url': url,
                                    'variable_name': var_name,
                                    'data_preview': var_data[:200] + "..." if len(var_data) > 200 else var_data,
                                    '_source': f'js_{var_name}',
                                    'relevance_score': relevance_score
                                })
                    except:
                        continue
        
        logger.info(f"🔍 Extracted {len(js_data)} relevant JS records from {url}")
        return js_data
