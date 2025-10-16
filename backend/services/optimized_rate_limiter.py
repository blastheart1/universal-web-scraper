"""
Optimized Rate Limiter for OpenAI API
Maximizes usage without exceeding limits
"""
import asyncio
import time
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class RateLimitConfig:
    """Rate limit configuration for different OpenAI models"""
    rpm: int = 200  # Requests per minute
    tpm: int = 40000  # Tokens per minute
    max_tokens_per_request: int = 4000  # Max tokens per request
    burst_limit: int = 10  # Burst requests allowed
    recovery_time: float = 60.0  # Time to recover from burst

class OptimizedRateLimiter:
    """
    Advanced rate limiter that maximizes OpenAI API usage
    without exceeding limits
    """
    
    def __init__(self, config: RateLimitConfig = None):
        self.config = config or RateLimitConfig()
        
        # Request tracking
        self.request_times: List[float] = []
        self.token_usage: List[int] = []
        
        # Burst tracking
        self.burst_requests: int = 0
        self.last_burst_reset: float = time.time()
        
        # Performance metrics
        self.total_requests: int = 0
        self.total_tokens: int = 0
        self.rate_limit_hits: int = 0
        
        logger.info(f"🚀 Optimized Rate Limiter: RPM={self.config.rpm}, TPM={self.config.tpm}")
    
    async def wait_if_needed(self, estimated_tokens: int = 1000) -> bool:
        """
        Wait if necessary to avoid rate limits
        Returns True if waited, False if no wait needed
        """
        now = time.time()
        
        # Clean old entries (older than 1 minute)
        self._clean_old_entries(now)
        
        # Check if we can make a request
        can_request, wait_time = self._can_make_request(now, estimated_tokens)
        
        if not can_request:
            logger.info(f"⏳ Rate limit: waiting {wait_time:.2f}s (RPM: {len(self.request_times)}/{self.config.rpm}, TPM: {sum(self.token_usage)}/{self.config.tpm})")
            await asyncio.sleep(wait_time)
            return True
        
        # Record this request
        self._record_request(now, estimated_tokens)
        return False
    
    def _clean_old_entries(self, now: float):
        """Remove entries older than 1 minute"""
        cutoff = now - 60.0
        
        # Clean request times
        self.request_times = [t for t in self.request_times if t > cutoff]
        
        # Clean token usage
        self.token_usage = [t for t in self.token_usage if t > cutoff]
    
    def _can_make_request(self, now: float, estimated_tokens: int) -> tuple[bool, float]:
        """
        Check if we can make a request
        Returns (can_request, wait_time)
        """
        # Check RPM limit
        if len(self.request_times) >= self.config.rpm:
            oldest_request = min(self.request_times)
            wait_time = 60.0 - (now - oldest_request)
            return False, max(0, wait_time)
        
        # Check TPM limit
        current_tpm = sum(self.token_usage)
        if current_tpm + estimated_tokens > self.config.tpm:
            # Calculate when we can make the request
            if self.token_usage:
                oldest_token_time = min(self.token_usage)
                wait_time = 60.0 - (now - oldest_token_time)
                return False, max(0, wait_time)
            else:
                return False, 1.0
        
        # Check burst limit
        if self.burst_requests >= self.config.burst_limit:
            time_since_burst_reset = now - self.last_burst_reset
            if time_since_burst_reset < self.config.recovery_time:
                wait_time = self.config.recovery_time - time_since_burst_reset
                return False, wait_time
        
        return True, 0.0
    
    def _record_request(self, now: float, tokens: int):
        """Record a successful request"""
        self.request_times.append(now)
        self.token_usage.append(tokens)
        
        # Update burst tracking
        if now - self.last_burst_reset > self.config.recovery_time:
            self.burst_requests = 0
            self.last_burst_reset = now
        
        self.burst_requests += 1
        
        # Update metrics
        self.total_requests += 1
        self.total_tokens += tokens
    
    def get_usage_stats(self) -> Dict[str, any]:
        """Get current usage statistics"""
        now = time.time()
        self._clean_old_entries(now)
        
        return {
            "current_rpm": len(self.request_times),
            "current_tpm": sum(self.token_usage),
            "rpm_limit": self.config.rpm,
            "tpm_limit": self.config.tpm,
            "rpm_usage_percent": (len(self.request_times) / self.config.rpm) * 100,
            "tpm_usage_percent": (sum(self.token_usage) / self.config.tpm) * 100,
            "total_requests": self.total_requests,
            "total_tokens": self.total_tokens,
            "rate_limit_hits": self.rate_limit_hits,
            "burst_requests": self.burst_requests,
            "can_burst": self.burst_requests < self.config.burst_limit
        }
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate token count for text
        Rough estimation: 1 token ≈ 4 characters for English text
        """
        return len(text) // 4
    
    def get_optimal_batch_size(self, sample_texts: List[str]) -> int:
        """
        Calculate optimal batch size based on current usage
        """
        if not sample_texts:
            return 1
        
        # Estimate tokens for sample
        sample_tokens = sum(self.estimate_tokens(text) for text in sample_texts[:5])
        avg_tokens_per_item = sample_tokens / min(5, len(sample_texts))
        
        # Calculate how many items we can fit in one request
        available_tokens = self.config.tpm - sum(self.token_usage)
        max_items_per_request = min(
            available_tokens // (avg_tokens_per_item + 100),  # +100 for overhead
            self.config.max_tokens_per_request // (avg_tokens_per_item + 100)
        )
        
        return max(1, min(max_items_per_request, len(sample_texts)))
    
    def should_batch_requests(self, num_requests: int) -> bool:
        """
        Determine if we should batch requests to maximize efficiency
        """
        if num_requests <= 1:
            return False
        
        # If we're close to RPM limit, batch to save requests
        current_rpm = len(self.request_times)
        if current_rpm >= self.config.rpm * 0.8:  # 80% of limit
            return True
        
        # If we have token capacity, batch to maximize throughput
        current_tpm = sum(self.token_usage)
        if current_tpm < self.config.tpm * 0.5:  # Less than 50% of limit
            return True
        
        return False

# Pre-configured rate limiters for different models based on official OpenAI limits

# gpt-4.1-mini (long context) - 400,000 TPM, 200 RPM, 4,000,000 TPD
GPT_4_1_MINI_LONG_CONTEXT_LIMITER = OptimizedRateLimiter(RateLimitConfig(
    rpm=200,  # Official limit
    tpm=400000,  # Official limit - 400k tokens per minute
    max_tokens_per_request=200000,  # Large context window
    burst_limit=20,  # Allow more burst for high TPM
    recovery_time=30.0
))

# gpt-4.1-mini (standard) - 200,000 TPM, 500 RPM, 2,000,000 TPD
GPT_4_1_MINI_LIMITER = OptimizedRateLimiter(RateLimitConfig(
    rpm=500,  # Official limit
    tpm=200000,  # Official limit - 200k tokens per minute
    max_tokens_per_request=100000,  # Large context window
    burst_limit=30,  # Allow more burst for high RPM
    recovery_time=20.0
))

# gpt-4o-mini - 200,000 TPM, 500 RPM, 2,000,000 TPD
GPT_4O_MINI_LIMITER = OptimizedRateLimiter(RateLimitConfig(
    rpm=500,  # Official limit
    tpm=200000,  # Official limit
    max_tokens_per_request=100000,
    burst_limit=30,
    recovery_time=20.0
))

# gpt-4o - 30,000 TPM, 500 RPM, 90,000 TPD
GPT_4O_LIMITER = OptimizedRateLimiter(RateLimitConfig(
    rpm=500,  # Official limit
    tpm=30000,  # Official limit - much lower TPM
    max_tokens_per_request=8000,  # Smaller context window
    burst_limit=15,
    recovery_time=30.0
))

# Default limiter - use gpt-4.1-mini long context for maximum efficiency
DEFAULT_LIMITER = GPT_4_1_MINI_LONG_CONTEXT_LIMITER
