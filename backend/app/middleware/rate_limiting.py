from fastapi import Request, Response, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from loguru import logger
import time
import asyncio
from collections import defaultdict

class RateLimitingMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        # Requests per IP per day (resets every 24 hours)
        self.request_counts = defaultdict(int)
        self.reset_time = time.time() + 86400  # 24 hours in seconds
        
        # Free tier limits (can be moved to configuration)
        self.free_tier_limit = 100  # 100 API calls per day
        
        # Start a background task to reset counters daily
        asyncio.create_task(self._reset_counters_daily())
    
    async def _reset_counters_daily(self):
        while True:
            # Sleep until reset time
            current_time = time.time()
            
            if current_time >= self.reset_time:
                # Reset counters
                self.request_counts = defaultdict(int)
                self.reset_time = current_time + 86400  # 24 hours
                logger.info("Rate limiting counters have been reset")
            
            # Sleep for 1 hour before checking again
            await asyncio.sleep(3600)
    
    async def dispatch(self, request: Request, call_next):
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"
        
        # Check if path should be rate-limited (exclude some paths if needed)
        path = request.url.path
        exclude_paths = ["/api/auth/login", "/api/auth/register", "/health", "/"]
        
        if path not in exclude_paths:
            # Increment request count for this IP
            self.request_counts[client_ip] += 1
            
            # Check if user has exceeded their limit
            if self.request_counts[client_ip] > self.free_tier_limit:
                # Get API key from header if available (for premium users)
                api_key = request.headers.get("Authorization")
                
                if not api_key or not self._is_valid_premium_key(api_key):
                    # User has exceeded free tier limit and is not a premium user
                    logger.warning(f"Rate limit exceeded for IP: {client_ip}, path: {path}")
                    
                    return Response(
                        content='{"detail":"You have exceeded the free tier API call limit. Please consider upgrading to premium."}',
                        status_code=429,
                        media_type="application/json"
                    )
        
        # If not rate-limited, process the request normally
        response = await call_next(request)
        return response
    
    def _is_valid_premium_key(self, api_key):
        # In a real implementation, this would check against a database
        # For now, we'll return False for simplicity
        return False 