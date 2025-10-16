"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Any, Dict

class ScrapeRequest(BaseModel):
    """Request schema for initiating a scrape job"""
    url: str = Field(..., description="Target website URL")
    keywords: List[str] = Field(
        default=[], 
        description="Keywords to filter or focus scraping"
    )
    data_format: str = Field(
        default="json",
        description="Desired output format (json, csv, table)"
    )
    max_depth: int = Field(
        default=2,
        ge=1,
        le=5,
        description="Maximum crawl depth (1-5)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://example.com",
                "keywords": ["product", "price"],
                "data_format": "json",
                "max_depth": 2
            }
        }

class ScrapeResponse(BaseModel):
    """Response schema for scrape job initiation"""
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Current job status")
    message: str = Field(..., description="Status message")

class JobStatus(BaseModel):
    """Schema for job status queries"""
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Job status (pending, running, completed, failed)")
    progress: int = Field(..., ge=0, le=100, description="Progress percentage")
    stage: str = Field(..., description="Current processing stage")
    data: Optional[Dict[str, Any]] = Field(None, description="Scraped data (if completed)")
    error: Optional[str] = Field(None, description="Error message (if failed)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "123e4567-e89b-12d3-a456-426614174000",
                "status": "running",
                "progress": 60,
                "stage": "execution",
                "data": None,
                "error": None
            }
        }

