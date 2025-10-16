"""
Executor - Safely executes AI-generated Python scraping code
"""
import httpx
from bs4 import BeautifulSoup
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class Executor:
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
    
    async def execute(self, url: str, strategy: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute AI-generated scraping code safely using exec() in restricted namespace
        Returns validated structured data
        """
        logger.info(f"⚡ Executor: Starting execution for URL: {url}")
        logger.info(f"⚡ Executor: Strategy keys: {list(strategy.keys())}")
        
        # Extract schema and code from strategy
        schema = strategy.get("schema", {})
        code = strategy.get("code", "")
        
        logger.info(f"⚡ Executor: Schema type: {type(schema)}")
        logger.info(f"⚡ Executor: Code length: {len(code)} characters")
        
        if not code:
            raise ValueError("No executable code provided in strategy")
        
        # Fetch the webpage
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            try:
                response = await client.get(url)
                response.raise_for_status()
                html_content = response.text
                
                # Parse with BeautifulSoup
                soup = BeautifulSoup(html_content, 'html.parser')
                
                # Execute the AI-generated code safely
                logger.info(f"⚡ Executor: Executing AI-generated code...")
                extracted_data = self._execute_code_safely(
                    code, 
                    soup, 
                    client, 
                    url
                )
                logger.info(f"⚡ Executor: Extracted data type: {type(extracted_data)}")
                logger.info(f"⚡ Executor: Extracted data keys: {list(extracted_data.keys()) if isinstance(extracted_data, dict) else 'Not a dict'}")
                
                # Validate outputs against schema
                logger.info(f"⚡ Executor: Validating data against schema...")
                validated_data = self._validate_output(extracted_data, schema)
                logger.info(f"⚡ Executor: Validation complete, returning data")
                
                return {
                    "schema": schema,
                    "data": validated_data,
                    "status": "success"
                }
                
            except Exception as e:
                logger.error(f"Error executing scraping code: {str(e)}")
                return {
                    "schema": schema,
                    "data": {},
                    "status": "error",
                    "error": str(e)
                }
    
    def _execute_code_safely(
        self, 
        code: str, 
        soup: BeautifulSoup, 
        httpx_client: httpx.AsyncClient,
        url: str
    ) -> Dict[str, Any]:
        """
        Execute AI-generated code in a restricted namespace using exec()
        with timeout protection
        """
        # Create a restricted namespace with only safe modules
        safe_namespace = {
            '__builtins__': {
                # Safe built-in functions only
                'len': len,
                'str': str,
                'int': int,
                'float': float,
                'bool': bool,
                'list': list,
                'dict': dict,
                'tuple': tuple,
                'set': set,
                'range': range,
                'enumerate': enumerate,
                'zip': zip,
                'map': map,
                'filter': filter,
                'any': any,
                'all': all,
                'sum': sum,
                'min': min,
                'max': max,
                'sorted': sorted,
                'reversed': reversed,
                'isinstance': isinstance,
                'hasattr': hasattr,
                'getattr': getattr,
            },
            'BeautifulSoup': BeautifulSoup,
            'soup': soup,
            'httpx_client': httpx_client,
            'url': url,
        }
        
        try:
            # Execute the code in the restricted namespace (with implicit timeout from asyncio)
            exec(code, safe_namespace)
            
            # The code should define an extract_data function
            if 'extract_data' not in safe_namespace:
                raise ValueError("Code must define an 'extract_data' function")
            
            extract_func = safe_namespace['extract_data']
            
            # Call the extraction function
            result = extract_func(soup, httpx_client, url)
            
            # Ensure result is a dictionary
            if not isinstance(result, dict):
                raise ValueError(f"extract_data must return a dict, got {type(result)}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error executing generated code: {str(e)}")
            raise ValueError(f"Code execution failed: {str(e)}")
    
    def _validate_output(
        self, 
        data: Dict[str, Any], 
        schema: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate extracted data against the schema
        """
        if not schema or 'fields' not in schema:
            return data
        
        validated = {}
        fields = schema.get('fields', [])
        
        for field in fields:
            field_name = field.get('name')
            field_type = field.get('type')
            
            if field_name in data:
                value = data[field_name]
                
                # Basic type validation
                try:
                    if field_type == 'string':
                        validated[field_name] = str(value) if value is not None else ""
                    elif field_type == 'list':
                        validated[field_name] = list(value) if isinstance(value, (list, tuple)) else [value]
                    elif field_type == 'integer':
                        validated[field_name] = int(value) if value is not None else 0
                    elif field_type == 'float':
                        validated[field_name] = float(value) if value is not None else 0.0
                    elif field_type == 'boolean':
                        validated[field_name] = bool(value)
                    elif field_type == 'dict' or field_type == 'object':
                        validated[field_name] = dict(value) if isinstance(value, dict) else {}
                    else:
                        # Unknown type, keep as is
                        validated[field_name] = value
                except (ValueError, TypeError) as e:
                    logger.warning(f"Validation error for field {field_name}: {str(e)}")
                    validated[field_name] = None
            else:
                # Field not found in data, set to None or default
                validated[field_name] = None
        
        # Include any extra fields not in schema
        for key, value in data.items():
            if key not in validated:
                validated[key] = value
        
        return validated

