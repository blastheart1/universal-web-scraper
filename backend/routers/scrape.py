"""
Scraping endpoints router
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, PlainTextResponse, StreamingResponse
from typing import Dict, Any
import asyncio
import uuid
import json

from services.discovery_engine import DiscoveryEngine
from services.maximized_ai_analyzer import MaximizedAIAnalyzer
from services.executor import Executor
from services.aggregator import Aggregator
from utils.schema import ScrapeRequest, ScrapeResponse, JobStatus

router = APIRouter()

# In-memory job storage (use Redis/DB in production)
jobs: Dict[str, Dict[str, Any]] = {}

# Shared aggregator instance for export endpoints
aggregator_instance = Aggregator()

@router.post("/scrape", response_model=ScrapeResponse)
async def initiate_scrape(request: ScrapeRequest, background_tasks: BackgroundTasks):
    """
    Initiate a scraping job
    """
    job_id = str(uuid.uuid4())
    
    # Initialize job status
    jobs[job_id] = {
        "status": "pending",
        "progress": 0,
        "stage": "initializing",
        "data": None,
        "error": None
    }
    
    # Add scraping task to background
    background_tasks.add_task(process_scrape_job, job_id, request)
    
    return ScrapeResponse(
        job_id=job_id,
        status="pending",
        message="Scraping job initiated successfully"
    )

@router.get("/scrape/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """
    Get the status of a scraping job
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    return JobStatus(
        job_id=job_id,
        status=job["status"],
        progress=job["progress"],
        stage=job["stage"],
        data=job["data"],
        error=job["error"]
    )

async def process_scrape_job(job_id: str, request: ScrapeRequest):
    """
    Process a scraping job through the pipeline
    """
    try:
        # Stage 1: Discovery
        jobs[job_id].update({"status": "running", "stage": "discovery", "progress": 10})
        discovery = DiscoveryEngine()
        discovered_data = await discovery.discover(request.url, request.max_depth)
        
        # Stage 2: Maximized AI Analysis (Optimized Rate Limiting + Universal Extraction)
        jobs[job_id].update({"stage": "ai_analysis", "progress": 40})
        analyzer = MaximizedAIAnalyzer()
        ai_result = await analyzer.analyze(
            discovered_data, 
            request.keywords, 
            request.data_format
        )
        
        # Stage 3: Direct Data Processing (No execution needed with batch processing)
        jobs[job_id].update({"stage": "processing", "progress": 60})
        
        # The AI analyzer now returns extracted data directly
        if ai_result.get("status") == "success":
            raw_data = {
                "schema": ai_result.get("schema", {}),
                "data": ai_result.get("data", []),
                "status": "success"
            }
        else:
            raw_data = {
                "schema": {},
                "data": [],
                "status": "error",
                "error": ai_result.get("error", "AI analysis failed")
            }
        
        # Stage 4: Aggregate & Format (using shared aggregator instance)
        jobs[job_id].update({"stage": "aggregation", "progress": 80})
        final_data = await aggregator_instance.aggregate(raw_data, request.data_format)
        
        # Complete
        jobs[job_id].update({
            "status": "completed",
            "stage": "complete",
            "progress": 100,
            "data": final_data
        })
        
    except Exception as e:
        jobs[job_id].update({
            "status": "failed",
            "stage": "error",
            "error": str(e)
        })

@router.get("/results/json")
async def get_results_json():
    """
    Get the latest aggregated dataset in JSON format
    """
    try:
        result = aggregator_instance.export_to_json()
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        return JSONResponse(content=result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/results/csv")
async def get_results_csv():
    """
    Get the latest aggregated dataset in CSV format
    """
    try:
        csv_data = aggregator_instance.export_to_csv()
        
        if not csv_data:
            raise HTTPException(status_code=404, detail="No data available")
        
        return PlainTextResponse(
            content=csv_data,
            media_type="text/csv",
            headers={
                "Content-Disposition": "attachment; filename=scraped_data.csv"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/scrape/{job_id}/stream")
async def stream_job_progress(job_id: str):
    """
    Stream job progress updates via Server-Sent Events (SSE)
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    async def event_generator():
        """Generate SSE events for job progress"""
        last_progress = -1
        last_stage = ""
        
        while True:
            if job_id not in jobs:
                yield f"data: {json.dumps({'error': 'Job not found'})}\n\n"
                break
            
            job = jobs[job_id]
            current_progress = job["progress"]
            current_stage = job["stage"]
            current_status = job["status"]
            
            # Send update if progress or stage changed
            if current_progress != last_progress or current_stage != last_stage:
                event_data = {
                    "job_id": job_id,
                    "status": current_status,
                    "progress": current_progress,
                    "stage": current_stage,
                    "data": job.get("data"),
                    "error": job.get("error")
                }
                yield f"data: {json.dumps(event_data)}\n\n"
                
                last_progress = current_progress
                last_stage = current_stage
            
            # End stream if job completed or failed
            if current_status in ["completed", "failed"]:
                yield f"data: {json.dumps({'status': 'done'})}\n\n"
                break
            
            # Wait before next check
            await asyncio.sleep(0.5)
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

@router.get("/learning/stats")
async def get_learning_stats():
    """Get AI learning statistics and pattern performance"""
    try:
        from services.maximized_ai_analyzer import MaximizedAIAnalyzer
        analyzer = MaximizedAIAnalyzer()
        stats = analyzer.get_usage_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting learning stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get learning stats: {str(e)}")

@router.get("/patterns/export")
async def export_patterns():
    """Export all learned patterns for analysis"""
    try:
        from services.maximized_ai_analyzer import MaximizedAIAnalyzer
        analyzer = MaximizedAIAnalyzer()
        stats = analyzer.get_usage_stats()
        return stats
    except Exception as e:
        logger.error(f"Error exporting patterns: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to export patterns: {str(e)}")

