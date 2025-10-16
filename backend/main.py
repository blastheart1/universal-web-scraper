"""
FastAPI entry point for Universal Website Scraper
"""
import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import scrape, cell_cleaner
import logging

# Load environment variables from .env file
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Universal Website Scraper API",
    description="AI-powered web scraping service",
    version="1.0.0"
)

# Configure CORS with environment variable support
frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
allowed_origins = [origin.strip() for origin in frontend_url.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    logger.info("🚀 Starting Universal Website Scraper API v1.0.0")
    logger.info(f"📡 CORS enabled for: {allowed_origins}")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("🛑 Shutting down gracefully")

# Include routers
app.include_router(scrape.router, prefix="/api", tags=["scraping"])
app.include_router(cell_cleaner.router, prefix="/api", tags=["cell-cleaning"])

@app.get("/")
async def root():
    return {
        "message": "Universal Website Scraper API",
        "status": "active",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

