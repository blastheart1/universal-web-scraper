"""
Fallback Data Cleaner - Advanced data cleaning without AI
Uses multiple Python libraries for robust data cleaning and structuring
"""
import re
import json
import logging
from typing import Dict, List, Any, Optional, Set, Tuple
from collections import Counter, defaultdict
import unicodedata
import string
from difflib import SequenceMatcher
import phonenumbers
from phonenumbers import carrier, geocoder, timezone
import email_validator
from email_validator import validate_email, EmailNotValidError
import usaddress
from usaddress import tag, RepeatedLabelError
import dateutil.parser
from dateutil import parser as date_parser
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
# import spacy
# from spacy import displacy
# import pandas as pd  # Disabled due to numpy compatibility issues
from fuzzywuzzy import fuzz, process
import Levenshtein

logger = logging.getLogger(__name__)

class FallbackDataCleaner:
    """
    Advanced data cleaning without AI - uses multiple Python libraries
    """
    
    def __init__(self):
        # Initialize NLP components
        self._init_nlp_components()
        
        # Data quality patterns
        self.quality_patterns = {
            'phone': r'(\+?[\d\s\-\(\)]{7,})',
            'email': r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            'address': r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)',
            'url': r'https?://[^\s<>"{}|\\^`\[\]]+',
            'postal_code': r'\b[A-Za-z]\d[A-Za-z] ?\d[A-Za-z]\d\b',
            'date': r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            'time': r'\b\d{1,2}:\d{2}(?:\s?[AP]M)?\b'
        }
        
        # Common business terms
        self.business_terms = {
            'medical': ['clinic', 'practice', 'hospital', 'medical center', 'health center'],
            'services': ['services', 'treatments', 'procedures', 'care', 'therapy'],
            'contact': ['contact', 'reach', 'call', 'phone', 'email', 'address'],
            'hours': ['hours', 'open', 'closed', 'schedule', 'time', 'availability']
        }
        
        # Data validation rules
        self.validation_rules = {
            'phone': self._validate_phone,
            'email': self._validate_email,
            'address': self._validate_address,
            'name': self._validate_name,
            'date': self._validate_date
        }
    
    def _init_nlp_components(self):
        """Initialize NLP components with error handling"""
        try:
            # Download required NLTK data
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            
            self.stop_words = set(stopwords.words('english'))
            self.stemmer = PorterStemmer()
            
            # spaCy disabled for compatibility
            self.nlp = None
                
        except Exception as e:
            logger.warning(f"NLP initialization failed: {e}")
            self.stop_words = set()
            self.stemmer = None
            self.nlp = None
    
    def clean_and_structure_data(self, raw_data: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Clean and structure data using advanced Python libraries
        Enhanced with intelligent pattern extraction and data reconstruction
        """
        logger.info(f"🧹 Fallback Cleaner: Processing {len(raw_data)} records with enhanced Python processing")
        
        # Step 1: Intelligent data extraction from raw content
        extracted_data = self._intelligent_data_extraction(raw_data, keywords)
        
        # Step 2: Advanced cleaning with pattern recognition
        cleaned_data = self._advanced_cleaning_with_patterns(extracted_data)
        
        # Step 3: Smart deduplication with fuzzy matching
        deduplicated_data = self._smart_deduplication(cleaned_data)
        
        # Step 4: Data validation and enrichment
        validated_data = self._validate_and_enrich(deduplicated_data)
        
        # Step 5: Intelligent structuring based on keywords
        structured_data = self._intelligent_structuring(validated_data, keywords)
        
        # Step 6: Data reconstruction and gap filling
        reconstructed_data = self._reconstruct_missing_data(structured_data)
        
        # Step 7: Quality scoring and ranking
        final_data = self._add_quality_scores(reconstructed_data)
        
        logger.info(f"🧹 Fallback Cleaner: Enhanced processing complete - {len(final_data)} high-quality records")
        return final_data
    
    def _basic_cleaning(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Basic data cleaning operations"""
        cleaned_data = []
        
        for record in data:
            cleaned_record = {}
            
            for key, value in record.items():
                if isinstance(value, str):
                    # Remove extra whitespace
                    cleaned_value = ' '.join(value.split())
                    
                    # Remove special characters but keep essential ones
                    cleaned_value = re.sub(r'[^\w\s@.-]', '', cleaned_value)
                    
                    # Normalize unicode
                    cleaned_value = unicodedata.normalize('NFKD', cleaned_value)
                    
                    # Only keep non-empty values
                    if cleaned_value.strip():
                        cleaned_record[key] = cleaned_value.strip()
                else:
                    cleaned_record[key] = value
            
            if cleaned_record:  # Only add non-empty records
                cleaned_data.append(cleaned_record)
        
        return cleaned_data
    
    def _advanced_deduplication(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Advanced deduplication using fuzzy matching"""
        if not data:
            return data
        
        unique_records = []
        seen_hashes = set()
        
        for record in data:
            # Create multiple hash representations for fuzzy matching
            record_hashes = self._create_record_hashes(record)
            
            # Check if this record is similar to any existing record
            is_duplicate = False
            for existing_hash in seen_hashes:
                similarity = self._calculate_similarity(record_hashes, existing_hash)
                if similarity > 0.8:  # 80% similarity threshold
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_records.append(record)
                seen_hashes.add(tuple(record_hashes))
        
        logger.info(f"🧹 Deduplication: {len(data)} -> {len(unique_records)} records")
        return unique_records
    
    def _create_record_hashes(self, record: Dict[str, Any]) -> List[str]:
        """Create hash representations of a record for comparison"""
        hashes = []
        
        # Create hash from all text content
        all_text = ' '.join(str(v) for v in record.values() if isinstance(v, str))
        hashes.append(self._text_hash(all_text))
        
        # Create hash from key fields only
        key_fields = ['name', 'address', 'phone', 'email']
        key_text = ' '.join(str(record.get(k, '')) for k in key_fields)
        hashes.append(self._text_hash(key_text))
        
        return hashes
    
    def _text_hash(self, text: str) -> str:
        """Create a normalized hash of text for comparison"""
        # Normalize text
        normalized = text.lower().strip()
        normalized = re.sub(r'\s+', ' ', normalized)  # Normalize whitespace
        normalized = re.sub(r'[^\w\s]', '', normalized)  # Remove punctuation
        
        # Sort words for consistent hashing
        words = sorted(normalized.split())
        return ' '.join(words)
    
    def _calculate_similarity(self, hashes1: List[str], hashes2: List[str]) -> float:
        """Calculate similarity between two hash sets"""
        if not hashes1 or not hashes2:
            return 0.0
        
        similarities = []
        for h1 in hashes1:
            for h2 in hashes2:
                similarity = fuzz.ratio(h1, h2) / 100.0
                similarities.append(similarity)
        
        return max(similarities) if similarities else 0.0
    
    def _validate_and_enrich(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate and enrich data using specialized libraries"""
        enriched_data = []
        
        for record in data:
            enriched_record = record.copy()
            
            # Validate and enrich phone numbers
            if 'phone' in record:
                enriched_record['phone'] = self._enrich_phone(record['phone'])
            
            # Validate and enrich emails
            if 'email' in record:
                enriched_record['email'] = self._enrich_email(record['email'])
            
            # Validate and enrich addresses
            if 'address' in record:
                enriched_record['address'] = self._enrich_address(record['address'])
            
            # Extract and validate names
            if 'name' in record:
                enriched_record['name'] = self._enrich_name(record['name'])
            
            # Extract business type from text
            business_type = self._extract_business_type(record.get('text', ''))
            if business_type:
                enriched_record['business_type'] = business_type
            
            enriched_data.append(enriched_record)
        
        return enriched_data
    
    def _enrich_phone(self, phone: str) -> str:
        """Enrich phone number with validation and formatting"""
        try:
            # Parse phone number
            parsed_number = phonenumbers.parse(phone, None)
            
            if phonenumbers.is_valid_number(parsed_number):
                # Format as international
                formatted = phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
                
                # Add carrier and location info
                carrier_name = carrier.name_for_number(parsed_number, "en")
                location = geocoder.description_for_number(parsed_number, "en")
                
                return {
                    'formatted': formatted,
                    'carrier': carrier_name,
                    'location': location,
                    'original': phone
                }
        except:
            pass
        
        return phone  # Return original if parsing fails
    
    def _enrich_email(self, email: str) -> str:
        """Enrich email with validation"""
        try:
            validated_email = validate_email(email)
            return validated_email.email
        except EmailNotValidError:
            return email  # Return original if validation fails
    
    def _enrich_address(self, address: str) -> Dict[str, str]:
        """Enrich address with structured parsing"""
        try:
            tagged_address, address_type = tag(address)
            
            return {
                'original': address,
                'structured': tagged_address,
                'type': address_type
            }
        except RepeatedLabelError:
            return {'original': address, 'structured': {}, 'type': 'unparseable'}
        except:
            return {'original': address, 'structured': {}, 'type': 'error'}
    
    def _enrich_name(self, name: str) -> str:
        """Clean and standardize name"""
        # Remove extra whitespace and normalize case
        cleaned = ' '.join(name.split())
        
        # Title case for proper names
        words = cleaned.split()
        title_words = []
        
        for word in words:
            if word.lower() in ['of', 'the', 'and', 'or', 'in', 'on', 'at', 'to', 'for']:
                title_words.append(word.lower())
            else:
                title_words.append(word.title())
        
        return ' '.join(title_words)
    
    def _extract_business_type(self, text: str) -> Optional[str]:
        """Extract business type from text"""
        text_lower = text.lower()
        
        business_types = {
            'medical': ['clinic', 'practice', 'hospital', 'medical', 'health', 'doctor', 'physician'],
            'dental': ['dental', 'dentist', 'orthodontist', 'oral'],
            'legal': ['law', 'attorney', 'lawyer', 'legal', 'firm'],
            'financial': ['bank', 'financial', 'investment', 'accounting', 'tax'],
            'retail': ['store', 'shop', 'retail', 'market', 'mall'],
            'restaurant': ['restaurant', 'cafe', 'food', 'dining', 'kitchen']
        }
        
        for business_type, keywords in business_types.items():
            if any(keyword in text_lower for keyword in keywords):
                return business_type
        
        return None
    
    def _structure_and_standardize(self, data: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
        """Structure and standardize data based on keywords"""
        structured_data = []
        
        for record in data:
            structured_record = {
                'url': record.get('url', ''),
                'source': record.get('source', 'unknown'),
                'relevance_score': record.get('relevance_score', 0.0),
                'quality_score': 0.0  # Will be calculated later
            }
            
            # Map fields based on keywords
            field_mapping = {
                'name': ['name', 'title', 'business', 'company'],
                'address': ['address', 'location', 'street'],
                'phone': ['phone', 'telephone', 'tel'],
                'email': ['email', 'e-mail', 'mail'],
                'services': ['services', 'treatment', 'care'],
                'hours': ['hours', 'time', 'schedule'],
                'website': ['website', 'url', 'site']
            }
            
            for target_field, source_fields in field_mapping.items():
                if target_field in keywords:
                    # Find the best matching field
                    best_value = None
                    best_score = 0
                    
                    for source_field in source_fields:
                        if source_field in record:
                            value = record[source_field]
                            if isinstance(value, str) and value.strip():
                                # Calculate field relevance score
                                score = self._calculate_field_relevance(value, target_field)
                                if score > best_score:
                                    best_value = value
                                    best_score = score
                    
                    if best_value:
                        structured_record[target_field] = best_value
            
            # Add any additional fields that might be useful
            for key, value in record.items():
                if key not in structured_record and isinstance(value, str) and value.strip():
                    structured_record[f'extra_{key}'] = value
            
            structured_data.append(structured_record)
        
        return structured_data
    
    def _calculate_field_relevance(self, value: str, target_field: str) -> float:
        """Calculate how relevant a field value is to the target field"""
        value_lower = value.lower()
        
        relevance_patterns = {
            'name': [r'\b[A-Z][a-z]+\s+[A-Z][a-z]+', r'\b(?:Dr\.|Mr\.|Ms\.|Mrs\.)', r'\b(?:Clinic|Practice|Center|Office)'],
            'address': [r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd)', r'\b(?:Suite|Unit|Apt|Apartment)'],
            'phone': [r'\+?[\d\s\-\(\)]{7,}', r'\b(?:Phone|Tel|Call)'],
            'email': [r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'],
            'services': [r'\b(?:Podiatry|Foot Care|Orthotics|Treatment|Therapy|Care)'],
            'hours': [r'\b(?:Open|Closed|Hours|Time|Schedule)', r'\d{1,2}:\d{2}'],
            'website': [r'https?://[^\s]+', r'\b(?:Website|Site|Online)']
        }
        
        patterns = relevance_patterns.get(target_field, [])
        matches = sum(1 for pattern in patterns if re.search(pattern, value_lower))
        
        return min(matches / len(patterns), 1.0) if patterns else 0.5
    
    def _add_quality_scores(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Add quality scores to records"""
        for record in data:
            quality_score = self._calculate_quality_score(record)
            record['quality_score'] = quality_score
        
        # Sort by quality score (highest first)
        data.sort(key=lambda x: x.get('quality_score', 0), reverse=True)
        
        return data
    
    def _calculate_quality_score(self, record: Dict[str, Any]) -> float:
        """Calculate quality score for a record"""
        score = 0.0
        max_score = 0.0
        
        # Check for essential fields
        essential_fields = ['name', 'address', 'phone', 'email']
        for field in essential_fields:
            max_score += 1.0
            if field in record and record[field]:
                score += 1.0
        
        # Check for data completeness
        total_fields = len([v for v in record.values() if isinstance(v, str) and v.strip()])
        max_score += 1.0
        if total_fields >= 3:
            score += 1.0
        
        # Check for data validity
        validity_score = 0.0
        if 'phone' in record:
            validity_score += 0.3 if self._validate_phone(record['phone']) else 0.0
        if 'email' in record:
            validity_score += 0.3 if self._validate_email(record['email']) else 0.0
        if 'address' in record:
            validity_score += 0.4 if self._validate_address(record['address']) else 0.0
        
        score += validity_score
        max_score += 1.0
        
        return score / max_score if max_score > 0 else 0.0
    
    def _validate_phone(self, phone: str) -> bool:
        """Validate phone number"""
        try:
            parsed = phonenumbers.parse(phone, None)
            return phonenumbers.is_valid_number(parsed)
        except:
            return False
    
    def _validate_email(self, email: str) -> bool:
        """Validate email address"""
        try:
            validate_email(email)
            return True
        except EmailNotValidError:
            return False
    
    def _validate_address(self, address: str) -> bool:
        """Validate address"""
        # Basic address validation
        return len(address.split()) >= 3 and any(char.isdigit() for char in address)
    
    def _validate_name(self, name: str) -> bool:
        """Validate name"""
        # Basic name validation
        return len(name.split()) >= 2 and all(word.isalpha() for word in name.split())
    
    def _validate_date(self, date_str: str) -> bool:
        """Validate date"""
        try:
            date_parser.parse(date_str)
            return True
        except:
            return False
    
    def _intelligent_data_extraction(self, raw_data: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Intelligently extract data from raw content using pattern recognition
        """
        extracted_data = []
        
        for record in raw_data:
            # Extract all text content
            all_text = self._extract_all_text_content(record)
            
            # Use regex patterns to extract structured data
            extracted_fields = {}
            
            for field_type, pattern in self.quality_patterns.items():
                matches = re.findall(pattern, all_text, re.IGNORECASE)
                if matches:
                    # Clean and deduplicate matches
                    cleaned_matches = [self._clean_extracted_value(match) for match in matches]
                    unique_matches = list(set(cleaned_matches))
                    extracted_fields[field_type] = unique_matches[0] if len(unique_matches) == 1 else unique_matches
            
            # Extract business information using keyword matching
            business_info = self._extract_business_information(all_text, keywords)
            extracted_fields.update(business_info)
            
            # Create enhanced record
            enhanced_record = {
                'url': record.get('url', ''),
                'source': record.get('source', 'python_extraction'),
                'extracted_fields': extracted_fields,
                'raw_text': all_text,
                'extraction_confidence': self._calculate_extraction_confidence(extracted_fields, keywords)
            }
            
            extracted_data.append(enhanced_record)
        
        logger.info(f"🧹 Intelligent Extraction: Extracted data from {len(extracted_data)} records")
        return extracted_data
    
    def _extract_all_text_content(self, record: Dict[str, Any]) -> str:
        """Extract all text content from a record"""
        text_parts = []
        
        for key, value in record.items():
            if isinstance(value, str) and value.strip():
                text_parts.append(value.strip())
            elif isinstance(value, (list, dict)):
                # Handle nested structures
                nested_text = self._extract_text_from_nested(value)
                if nested_text:
                    text_parts.append(nested_text)
        
        return ' '.join(text_parts)
    
    def _extract_text_from_nested(self, data: Any) -> str:
        """Extract text from nested data structures"""
        if isinstance(data, list):
            return ' '.join(str(item) for item in data if isinstance(item, str))
        elif isinstance(data, dict):
            return ' '.join(str(v) for v in data.values() if isinstance(v, str))
        else:
            return str(data) if data else ''
    
    def _clean_extracted_value(self, value: str) -> str:
        """Clean extracted values"""
        # Remove extra whitespace
        cleaned = ' '.join(value.split())
        
        # Remove common prefixes/suffixes
        cleaned = re.sub(r'^(?:Phone|Tel|Email|Address|Name):\s*', '', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'\s*[,\-]\s*$', '', cleaned)
        
        return cleaned.strip()
    
    def _extract_business_information(self, text: str, keywords: List[str]) -> Dict[str, Any]:
        """Extract business information using keyword matching and context analysis"""
        business_info = {}
        text_lower = text.lower()
        
        # Extract business name patterns
        name_patterns = [
            r'(?:Dr\.|Mr\.|Ms\.|Mrs\.)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*',
            r'[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Clinic|Practice|Center|Office|Hospital)',
            r'[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Medical|Health|Care|Services)'
        ]
        
        for pattern in name_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                business_info['name'] = matches[0]
                break
        
        # Extract services based on keywords
        services = []
        for keyword in keywords:
            if keyword.lower() in text_lower:
                # Find context around the keyword
                context = self._extract_context_around_keyword(text, keyword)
                if context:
                    services.append(context)
        
        if services:
            business_info['services'] = '; '.join(services[:3])  # Limit to 3 services
        
        # Extract hours/availability
        hours_patterns = [
            r'(?:Open|Hours?|Available)\s*:?\s*([^.]*)',
            r'(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)[^.]*',
            r'\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)'
        ]
        
        for pattern in hours_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                business_info['hours'] = matches[0]
                break
        
        return business_info
    
    def _extract_context_around_keyword(self, text: str, keyword: str, context_length: int = 50) -> str:
        """Extract context around a keyword"""
        keyword_lower = keyword.lower()
        text_lower = text.lower()
        
        # Find keyword position
        pos = text_lower.find(keyword_lower)
        if pos == -1:
            return ''
        
        # Extract context before and after
        start = max(0, pos - context_length)
        end = min(len(text), pos + len(keyword) + context_length)
        
        context = text[start:end].strip()
        
        # Clean up context
        context = re.sub(r'\s+', ' ', context)
        return context
    
    def _calculate_extraction_confidence(self, extracted_fields: Dict[str, Any], keywords: List[str]) -> float:
        """Calculate confidence in extracted data"""
        if not extracted_fields:
            return 0.0
        
        # Base score for having any extracted fields
        base_score = min(len(extracted_fields) / 5.0, 1.0)
        
        # Bonus for keyword matches
        keyword_matches = sum(1 for keyword in keywords if any(keyword.lower() in str(value).lower() for value in extracted_fields.values()))
        keyword_bonus = min(keyword_matches / len(keywords), 1.0) * 0.3
        
        # Bonus for essential fields
        essential_fields = ['name', 'phone', 'email', 'address']
        essential_bonus = sum(0.1 for field in essential_fields if field in extracted_fields)
        
        return min(base_score + keyword_bonus + essential_bonus, 1.0)
    
    def _advanced_cleaning_with_patterns(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Advanced cleaning with pattern recognition and data normalization"""
        cleaned_data = []
        
        for record in data:
            cleaned_record = record.copy()
            
            # Clean extracted fields
            if 'extracted_fields' in record:
                cleaned_fields = {}
                for field, value in record['extracted_fields'].items():
                    if isinstance(value, str):
                        cleaned_value = self._normalize_field_value(field, value)
                        if cleaned_value:
                            cleaned_fields[field] = cleaned_value
                    elif isinstance(value, list):
                        cleaned_list = [self._normalize_field_value(field, v) for v in value if isinstance(v, str)]
                        cleaned_list = [v for v in cleaned_list if v]  # Remove empty values
                        if cleaned_list:
                            cleaned_fields[field] = cleaned_list[0] if len(cleaned_list) == 1 else cleaned_list
                
                cleaned_record['extracted_fields'] = cleaned_fields
            
            # Clean raw text
            if 'raw_text' in record:
                cleaned_record['raw_text'] = self._normalize_text(record['raw_text'])
            
            cleaned_data.append(cleaned_record)
        
        return cleaned_data
    
    def _normalize_field_value(self, field_type: str, value: str) -> str:
        """Normalize field values based on type"""
        if not value or not isinstance(value, str):
            return ''
        
        # Remove extra whitespace
        normalized = ' '.join(value.split())
        
        # Field-specific normalization
        if field_type == 'phone':
            # Extract only digits and format
            digits = re.sub(r'\D', '', normalized)
            if len(digits) >= 7:
                return digits
        elif field_type == 'email':
            # Clean email format
            email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', normalized)
            if email_match:
                return email_match.group().lower()
        elif field_type == 'address':
            # Clean address format
            return re.sub(r'\s+', ' ', normalized).strip()
        elif field_type == 'name':
            # Title case for names
            return normalized.title()
        
        return normalized
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text content"""
        if not text:
            return ''
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep essential punctuation
        normalized = re.sub(r'[^\w\s@.-]', ' ', normalized)
        
        # Normalize unicode
        normalized = unicodedata.normalize('NFKD', normalized)
        
        return normalized.strip()
    
    def _smart_deduplication(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Smart deduplication using multiple similarity metrics"""
        if not data:
            return data
        
        unique_records = []
        seen_signatures = set()
        
        for record in data:
            # Create multiple signatures for comparison
            signatures = self._create_record_signatures(record)
            
            # Check similarity with existing records
            is_duplicate = False
            for existing_signatures in seen_signatures:
                similarity = self._calculate_signature_similarity(signatures, existing_signatures)
                if similarity > 0.85:  # 85% similarity threshold
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_records.append(record)
                seen_signatures.add(tuple(signatures))
        
        logger.info(f"🧹 Smart Deduplication: {len(data)} -> {len(unique_records)} records")
        return unique_records
    
    def _create_record_signatures(self, record: Dict[str, Any]) -> List[str]:
        """Create multiple signatures for a record"""
        signatures = []
        
        # Signature 1: All text content
        all_text = self._extract_all_text_content(record)
        signatures.append(self._create_text_signature(all_text))
        
        # Signature 2: Key fields only
        key_fields = ['name', 'phone', 'email', 'address']
        key_text = ' '.join(str(record.get('extracted_fields', {}).get(field, '')) for field in key_fields)
        signatures.append(self._create_text_signature(key_text))
        
        # Signature 3: Business name and phone (most unique combination)
        name = record.get('extracted_fields', {}).get('name', '')
        phone = record.get('extracted_fields', {}).get('phone', '')
        name_phone = f"{name} {phone}".strip()
        signatures.append(self._create_text_signature(name_phone))
        
        return signatures
    
    def _create_text_signature(self, text: str) -> str:
        """Create a normalized signature from text"""
        if not text:
            return ''
        
        # Normalize text
        normalized = text.lower().strip()
        normalized = re.sub(r'\s+', ' ', normalized)
        normalized = re.sub(r'[^\w\s]', '', normalized)
        
        # Sort words for consistent signatures
        words = sorted(normalized.split())
        return ' '.join(words)
    
    def _calculate_signature_similarity(self, sig1: List[str], sig2: List[str]) -> float:
        """Calculate similarity between two signature sets"""
        if not sig1 or not sig2:
            return 0.0
        
        similarities = []
        for s1 in sig1:
            for s2 in sig2:
                if s1 and s2:
                    similarity = fuzz.ratio(s1, s2) / 100.0
                    similarities.append(similarity)
        
        return max(similarities) if similarities else 0.0
    
    def _intelligent_structuring(self, data: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
        """Intelligently structure data based on keywords and context"""
        structured_data = []
        
        for record in data:
            structured_record = {
                'url': record.get('url', ''),
                'source': record.get('source', 'python_processing'),
                'confidence': record.get('extraction_confidence', 0.0)
            }
            
            # Extract and structure fields
            extracted_fields = record.get('extracted_fields', {})
            
            # Map extracted fields to standard structure
            field_mapping = {
                'name': ['name', 'business', 'clinic', 'practice'],
                'address': ['address', 'location', 'street'],
                'phone': ['phone', 'telephone', 'tel'],
                'email': ['email', 'e-mail', 'mail'],
                'services': ['services', 'treatment', 'care', 'therapy'],
                'hours': ['hours', 'time', 'schedule', 'availability'],
                'website': ['website', 'url', 'site', 'web']
            }
            
            for target_field, source_fields in field_mapping.items():
                best_value = None
                best_score = 0
                
                for source_field in source_fields:
                    if source_field in extracted_fields:
                        value = extracted_fields[source_field]
                        if isinstance(value, str) and value.strip():
                            score = self._calculate_field_relevance(value, target_field)
                            if score > best_score:
                                best_value = value
                                best_score = score
                
                if best_value:
                    structured_record[target_field] = best_value
            
            # Add keyword-specific fields
            for keyword in keywords:
                if keyword.lower() not in [field.lower() for field in structured_record.keys()]:
                    # Try to find this keyword in the data
                    keyword_value = self._find_keyword_value(record, keyword)
                    if keyword_value:
                        structured_record[keyword.lower()] = keyword_value
            
            # Add metadata
            structured_record['processing_method'] = 'python_fallback'
            structured_record['data_quality'] = self._assess_data_quality(structured_record)
            
            structured_data.append(structured_record)
        
        return structured_data
    
    def _find_keyword_value(self, record: Dict[str, Any], keyword: str) -> Optional[str]:
        """Find value for a specific keyword in the record"""
        # Search in extracted fields
        extracted_fields = record.get('extracted_fields', {})
        for field, value in extracted_fields.items():
            if keyword.lower() in field.lower() and isinstance(value, str) and value.strip():
                return value
        
        # Search in raw text
        raw_text = record.get('raw_text', '')
        if keyword.lower() in raw_text.lower():
            # Extract context around keyword
            context = self._extract_context_around_keyword(raw_text, keyword, 30)
            if context:
                return context
        
        return None
    
    def _assess_data_quality(self, record: Dict[str, Any]) -> str:
        """Assess the quality of structured data"""
        essential_fields = ['name', 'phone', 'email', 'address']
        present_fields = sum(1 for field in essential_fields if field in record and record[field])
        
        if present_fields >= 4:
            return 'high'
        elif present_fields >= 2:
            return 'medium'
        else:
            return 'low'
    
    def _reconstruct_missing_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Reconstruct missing data using pattern inference and context analysis"""
        reconstructed_data = []
        
        for record in data:
            reconstructed_record = record.copy()
            
            # Try to infer missing fields from existing data
            if 'name' not in record and 'url' in record:
                # Try to extract name from URL
                url_name = self._extract_name_from_url(record['url'])
                if url_name:
                    reconstructed_record['name'] = url_name
            
            if 'phone' not in record and 'raw_text' in record:
                # Try to extract phone from raw text
                phone = self._extract_phone_from_text(record.get('raw_text', ''))
                if phone:
                    reconstructed_record['phone'] = phone
            
            if 'email' not in record and 'raw_text' in record:
                # Try to extract email from raw text
                email = self._extract_email_from_text(record.get('raw_text', ''))
                if email:
                    reconstructed_record['email'] = email
            
            # Add confidence score for reconstructed data
            original_fields = len([k for k, v in record.items() if isinstance(v, str) and v.strip()])
            reconstructed_fields = len([k for k, v in reconstructed_record.items() if isinstance(v, str) and v.strip()])
            
            if reconstructed_fields > original_fields:
                reconstructed_record['reconstructed'] = True
                reconstructed_record['reconstruction_confidence'] = (reconstructed_fields - original_fields) / original_fields if original_fields > 0 else 0.5
            
            reconstructed_data.append(reconstructed_record)
        
        return reconstructed_data
    
    def _extract_name_from_url(self, url: str) -> Optional[str]:
        """Extract business name from URL"""
        try:
            # Extract domain name
            domain = url.split('/')[2] if '://' in url else url.split('/')[0]
            domain = domain.split('.')[0]  # Remove TLD
            
            # Clean up domain name
            name = domain.replace('-', ' ').replace('_', ' ')
            name = ' '.join(word.title() for word in name.split())
            
            return name if len(name) > 2 else None
        except:
            return None
    
    def _extract_phone_from_text(self, text: str) -> Optional[str]:
        """Extract phone number from text"""
        phone_patterns = [
            r'\+?[\d\s\-\(\)]{7,}',
            r'\(\d{3}\)\s*\d{3}-\d{4}',
            r'\d{3}-\d{3}-\d{4}',
            r'\d{3}\.\d{3}\.\d{4}'
        ]
        
        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                # Clean and validate phone number
                phone = re.sub(r'\D', '', matches[0])
                if len(phone) >= 7:
                    return matches[0]
        
        return None
    
    def _extract_email_from_text(self, text: str) -> Optional[str]:
        """Extract email from text"""
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None
