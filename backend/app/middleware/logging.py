import time
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from loguru import logger
import json
import uuid

class LoggingMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Log request details
        await self._log_request(request, request_id)
        
        # Process the request and get the response
        start_time = time.time()
        try:
            response = await call_next(request)
            process_time = time.time() - start_time
            
            # Log response details
            await self._log_response(request, response, process_time, request_id)
            
            return response
        except Exception as e:
            process_time = time.time() - start_time
            logger.error(f"Request {request_id} failed: {str(e)}")
            raise e
    
    async def _log_request(self, request: Request, request_id: str):
        # Extract useful information from the request
        headers = dict(request.headers)
        
        # If you want to log request body, be aware of privacy concerns
        # Uncomment this with caution:
        # body = await request.body()
        # body_str = body.decode('utf-8') if body else ""
        
        client = request.client.host if request.client else "unknown"
        
        log_data = {
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "query_params": str(request.query_params),
            "client_ip": client,
            "user_agent": headers.get("user-agent", "unknown"),
        }
        
        logger.info(f"Request received: {json.dumps(log_data)}")
    
    async def _log_response(self, request: Request, response: Response, process_time: float, request_id: str):
        log_data = {
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "process_time_ms": round(process_time * 1000, 2),
        }
        
        log_message = f"Response sent: {json.dumps(log_data)}"
        
        if 200 <= response.status_code < 400:
            logger.info(log_message)
        elif 400 <= response.status_code < 500:
            logger.warning(log_message)
        else:
            logger.error(log_message) 