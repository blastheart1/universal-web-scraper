"""
Cell Cleaner API - Individual cell data cleaning endpoint
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import logging
import time
from services.simple_cell_cleaner import SimpleCellCleaner

logger = logging.getLogger(__name__)

router = APIRouter()

class CellCleanRequest(BaseModel):
    text: str
    column: str

class CellCleanResponse(BaseModel):
    cleaned_text: str
    processing_method: str
    confidence: float

@router.post("/clean-cell", response_model=CellCleanResponse)
async def clean_cell(request: CellCleanRequest):
    """
    Clean individual cell data using AI or Python fallback
    """
    try:
        logger.info(f"Cell Cleaner: Cleaning cell data for column '{request.column}'")
        
        # Use the simple cell cleaner
        cell_cleaner = SimpleCellCleaner()
        result = await cell_cleaner.clean_text(request.text, request.column)
        
        logger.info(f"Cell Cleaner: Cleaning completed using {result['processing_method']}")
        
        return CellCleanResponse(
            cleaned_text=result["cleaned_text"],
            processing_method=result["processing_method"],
            confidence=result["confidence"]
        )
            
    except Exception as e:
        logger.error(f"🧹 Cell Cleaner: Error cleaning cell: {e}")
        raise HTTPException(status_code=500, detail=f"Error cleaning cell data: {str(e)}")

@router.post("/clean-multiple-cells")
async def clean_multiple_cells(cells: list[Dict[str, Any]]):
    """
    Clean multiple cells in batch for efficiency
    """
    try:
        logger.info(f"Cell Cleaner: Batch cleaning {len(cells)} cells")
        
        results = []
        cell_cleaner = SimpleCellCleaner()
        
        for cell in cells:
            try:
                result = await cell_cleaner.clean_text(cell['text'], cell['column'])
                
                results.append({
                    'cell_id': cell.get('cell_id'),
                    'cleaned_text': result['cleaned_text'],
                    'processing_method': result['processing_method'],
                    'confidence': result['confidence']
                })
                
            except Exception as cell_error:
                logger.warning(f"Cell Cleaner: Error cleaning individual cell: {cell_error}")
                results.append({
                    'cell_id': cell.get('cell_id'),
                    'cleaned_text': cell['text'],  # Return original if cleaning fails
                    'processing_method': 'no_processing',
                    'confidence': 0.0
                })
        
        logger.info(f"Cell Cleaner: Batch cleaning completed for {len(results)} cells")
        
        return {
            'results': results,
            'total_processed': len(results),
            'success_count': len([r for r in results if r['confidence'] > 0])
        }
        
    except Exception as e:
        logger.error(f"Cell Cleaner: Error in batch cleaning: {e}")
        raise HTTPException(status_code=500, detail=f"Error in batch cell cleaning: {str(e)}")

@router.get("/usage-stats")
async def get_usage_stats():
    """
    Get usage statistics for the cell cleaner
    """
    try:
        # Create a temporary cleaner instance to get stats
        # In production, you might want to use a singleton or store stats globally
        cleaner = SimpleCellCleaner()
        stats = cleaner.get_usage_stats()
        
        logger.info(f"📊 Cell Cleaner: Usage stats requested - {stats}")
        
        return {
            "usage_stats": stats,
            "timestamp": time.time(),
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"Cell Cleaner: Error getting usage stats: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting usage statistics: {str(e)}")
