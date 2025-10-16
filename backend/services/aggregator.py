"""
Aggregator - Aggregates and formats scraped data into desired output format
Simplified version without pandas for compatibility
"""
import json
from typing import Dict, Any, List
from io import StringIO
import logging

logger = logging.getLogger(__name__)

class Aggregator:
    def __init__(self):
        # Store aggregated data in memory (use database in production)
        self.latest_dataset = None
        self.latest_metadata = {}
    
    async def aggregate(
        self, 
        raw_data: Dict[str, Any], 
        output_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Aggregate and format scraped data from executor
        Cleans duplicates and missing values
        raw_data structure: {"schema": {...}, "data": {...}, "status": "success"}
        """
        # Extract data from executor result
        logger.info(f"🔧 Aggregator: Starting aggregation with format {output_format}")
        logger.info(f"🔧 Aggregator: Raw data keys: {list(raw_data.keys())}")
        
        data = raw_data.get("data", {})
        schema = raw_data.get("schema", {})
        status = raw_data.get("status", "unknown")
        
        logger.info(f"🔧 Aggregator: Status = {status}")
        logger.info(f"🔧 Aggregator: Data type = {type(data)}")
        logger.info(f"🔧 Aggregator: Schema type = {type(schema)}")
        
        if status != "success":
            error_msg = raw_data.get("error", "Unknown error")
            logger.error(f"🔧 Aggregator: Status not success, error: {error_msg}")
            return {
                "format": output_format,
                "data": None,
                "error": error_msg,
                "status": status
            }
        
        # Convert to list of records for cleaning
        try:
            logger.info(f"🔧 Aggregator: Converting data to records...")
            records = self._data_to_records(data, schema)
            logger.info(f"🔧 Aggregator: Created {len(records)} records")
            
            # Clean data
            logger.info(f"🔧 Aggregator: Cleaning data...")
            records_cleaned = self._clean_data(records)
            logger.info(f"🔧 Aggregator: Cleaned to {len(records_cleaned)} records")
            
            # Store as latest dataset
            self.latest_dataset = records_cleaned
            self.latest_metadata = {
                "schema": schema,
                "total_rows": len(records_cleaned),
                "columns": list(schema.keys()) if isinstance(schema, dict) else [],
                "format": output_format
            }
            
            # Format according to output format
            if output_format.lower() == "json":
                formatted_data = self._format_as_json(records_cleaned, schema)
            elif output_format.lower() == "csv":
                formatted_data = self._format_as_csv(records_cleaned)
            elif output_format.lower() == "table":
                formatted_data = self._format_as_table(records_cleaned)
            else:
                formatted_data = self._format_as_json(records_cleaned, schema)
            
            return {
                "format": output_format,
                "data": formatted_data,
                "schema": schema,
                "total_items": len(records_cleaned),
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"Error in aggregation: {str(e)}")
            return {
                "format": output_format,
                "data": None,
                "error": f"Aggregation failed: {str(e)}",
                "status": "error"
            }
    
    def _data_to_records(self, data: Any, schema: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Convert extracted data to list of records
        """
        # Handle case where data is already a list of records
        if isinstance(data, list):
            logger.info(f"🔧 Aggregator: Data is already a list of {len(data)} records")
            return data
        
        # Handle case where data is a dictionary
        if isinstance(data, dict):
            # Check if any field is a list (multiple rows)
            max_length = 1
            for value in data.values():
                if isinstance(value, list):
                    max_length = max(max_length, len(value))
            
            # Build rows
            records = []
            for i in range(max_length):
                record = {}
                for key, value in data.items():
                    if isinstance(value, list):
                        record[key] = value[i] if i < len(value) else None
                    else:
                        record[key] = value if i == 0 else None
                records.append(record)
            
            return records
        
        # Fallback: return empty list
        logger.warning(f"🔧 Aggregator: Unexpected data type: {type(data)}")
        return []
    
    def _clean_data(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Clean data:
        - Remove duplicate rows
        - Handle missing values
        - Strip whitespace from strings
        """
        if not records:
            return records
        
        # Strip whitespace from string values
        for record in records:
            for key, value in record.items():
                if isinstance(value, str):
                    record[key] = value.strip()
        
        # Remove duplicate rows
        seen = set()
        cleaned_records = []
        for record in records:
            # Create a hashable representation for nested dicts
            try:
                record_tuple = tuple(sorted((k, str(v)) for k, v in record.items()))
                if record_tuple not in seen:
                    seen.add(record_tuple)
                    cleaned_records.append(record)
            except Exception as e:
                # If we can't hash the record, just add it
                logger.warning(f"Could not hash record for deduplication: {e}")
                cleaned_records.append(record)
        
        # Log cleaning stats
        duplicates_removed = len(records) - len(cleaned_records)
        if duplicates_removed > 0:
            logger.info(f"Removed {duplicates_removed} duplicate rows")
        
        # Handle missing values
        for record in cleaned_records:
            for key, value in record.items():
                if value is None or value == "":
                    record[key] = ""  # Fill with empty string
        
        # Remove records where all values are empty
        final_records = []
        for record in cleaned_records:
            if any(value for value in record.values() if value):
                final_records.append(record)
        
        return final_records
    
    def _format_as_json(self, records: List[Dict[str, Any]], schema: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Format records as JSON array (list of records)
        """
        # Return the records directly as a list for the frontend
        return records
    
    def _format_as_csv(self, records: List[Dict[str, Any]]) -> str:
        """
        Format records as CSV string
        """
        if not records:
            return ""
        
        # Get headers
        headers = list(records[0].keys())
        
        # Build CSV
        csv_lines = [",".join(headers)]
        for record in records:
            row = []
            for header in headers:
                value = record.get(header, "")
                # Escape commas and quotes
                if "," in str(value) or '"' in str(value):
                    value = f'"{str(value).replace('"', '""')}"'
                row.append(str(value))
            csv_lines.append(",".join(row))
        
        return "\n".join(csv_lines)
    
    def _format_as_table(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Format records as table rows (list of dicts)
        """
        return records
    
    # Export utilities
    def export_to_json(self) -> Dict[str, Any]:
        """
        Export latest aggregated dataset as JSON
        """
        if self.latest_dataset is None:
            return {
                "error": "No data available",
                "records": [],
                "metadata": {}
            }
        
        return {
            "records": self.latest_dataset,
            "metadata": {
                "total_records": len(self.latest_dataset),
                "columns": self.latest_metadata.get("columns", []),
                "schema": self.latest_metadata.get("schema", {})
            }
        }
    
    def export_to_csv(self) -> str:
        """
        Export latest aggregated dataset as CSV string
        """
        if self.latest_dataset is None:
            return ""
        
        return self._format_as_csv(self.latest_dataset)