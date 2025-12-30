# OmniQuery Deployment Guide (Free Tier)

This guide details how to deploy OmniQuery using only free-tier services, without AWS or Nginx, while maintaining all functionality.

## 🚀 Deployment Overview

| Component | Service | Free Tier Details | Alternative |
|-----------|---------|-------------------|-------------|
| Backend | Railway.app | 500 hours/month | Render.com, Fly.io |
| Database | Supabase | 500MB PostgreSQL DB | Neon.tech (1GB) |
| File Storage | Cloudinary | 25GB storage, 25GB bandwidth | Firebase Storage |
| Frontend | Vercel | Unlimited sites, 100GB bandwidth | Netlify |

## 📦 Backend Deployment (FastAPI)

### Option 1: Railway.app

1. Sign up for [Railway.app](https://railway.app/)
2. Connect your GitHub repository
3. Configure environment variables:
   ```
   DATABASE_URL=postgresql://user:password@host/db
   SECRET_KEY=your-secret-key
   CLOUDINARY_CLOUD_NAME=your-cloud-name
   CLOUDINARY_API_KEY=your-api-key
   CLOUDINARY_API_SECRET=your-api-secret
   ```
4. Set the start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Deploy the service

### Option 2: Render.com

1. Sign up for [Render.com](https://render.com/)
2. Create a new Web Service
3. Connect your GitHub repository
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Add environment variables (same as above)
7. Deploy the service

## 🗄️ Database Setup (Free PostgreSQL)

### Option 1: Supabase

1. Sign up for [Supabase](https://supabase.com/)
2. Create a new project
3. Get your PostgreSQL connection string (Settings → Database)
4. Run migrations using Alembic:
   ```bash
   export DATABASE_URL=your-connection-string
   alembic upgrade head
   ```

### Option 2: Neon.tech

1. Sign up for [Neon.tech](https://neon.tech/)
2. Create a new project
3. Get your connection string
4. Run migrations as above

## 🖼️ File Storage Setup (Cloudinary)

1. Sign up for [Cloudinary](https://cloudinary.com/)
2. Create a new account (free tier)
3. Get your cloud name, API key, and API secret from the dashboard
4. Create an upload preset for automatic processing:
   - Go to Settings → Upload
   - Create a new upload preset
   - Configure image/file transformations if needed

## Integration in FastAPI

```python
# app/services/cloudinary_service.py
import cloudinary
import cloudinary.uploader
from fastapi import UploadFile, HTTPException

class CloudinaryService:
    def __init__(self, cloud_name, api_key, api_secret):
        cloudinary.config(
            cloud_name=cloud_name,
            api_key=api_key,
            api_secret=api_secret
        )
    
    async def upload_file(self, file: UploadFile) -> dict:
        try:
            # Check file size and type
            contents = await file.read()
            if len(contents) > 10 * 1024 * 1024:  # 10MB limit
                raise HTTPException(status_code=400, detail="File too large")
            
            # Upload to Cloudinary
            result = cloudinary.uploader.upload(
                contents,
                folder="omniquery",
                resource_type="auto"
            )
            
            return {
                "public_id": result["public_id"],
                "url": result["secure_url"],
                "format": result["format"],
                "resource_type": result["resource_type"]
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
```

## 🔄 CrewAI and LangChain Integration

With this free-tier setup, you can still use CrewAI and LangChain. Here's how to configure them:

```python
# app/agents/crew_setup.py
from crewai import Agent, Task, Crew
from langchain.llms import OpenAI

# Create the main AI agents
summarizer_agent = Agent(
    name="SummarizerAgent",
    goal="Create concise summaries",
    backstory="Expert at summarizing content",
    verbose=True,
    llm=OpenAI(temperature=0.7, model="gpt-3.5-turbo")
)

file_processor_agent = Agent(
    name="FileProcessorAgent",
    goal="Extract and process text from files",
    backstory="Specialized in processing document contents",
    verbose=True,
    llm=OpenAI(temperature=0.5, model="gpt-3.5-turbo")
)

# Configure tasks
summarize_task = Task(
    description="Create a concise summary of the document",
    agent=summarizer_agent,
    expected_output="A 2-paragraph summary"
)

process_file_task = Task(
    description="Extract text and key information from the file",
    agent=file_processor_agent
)

# Create the crew
document_crew = Crew(
    agents=[summarizer_agent, file_processor_agent],
    tasks=[process_file_task, summarize_task],
    verbose=True
)

# Execute the crew's tasks
result = document_crew.kickoff()
```

## 🚪 Frontend Deployment (Vercel)

1. Sign up for [Vercel](https://vercel.com/)
2. Connect your GitHub repository
3. Configure environment variables:
   ```
   NEXT_PUBLIC_API_URL=https://your-backend-url
   NEXT_PUBLIC_WS_URL=wss://your-backend-url
   ```
4. Deploy the site

## 🔒 Setting Up Authentication

### JWT Authentication

```python
# app/auth/jwt.py
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

SECRET_KEY = "your-secret-key"  # Store in environment variables
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
```

### OAuth with Google and GitHub

```python
# app/auth/oauth.py
from fastapi import APIRouter, Depends, HTTPException, status
from authlib.integrations.starlette_client import OAuth
from starlette.requests import Request
from starlette.responses import RedirectResponse

oauth = OAuth()
oauth.register(
    name="google",
    client_id="GOOGLE_CLIENT_ID",
    client_secret="GOOGLE_CLIENT_SECRET",
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"}
)

oauth.register(
    name="github",
    client_id="GITHUB_CLIENT_ID",
    client_secret="GITHUB_CLIENT_SECRET",
    access_token_url="https://github.com/login/oauth/access_token",
    access_token_params=None,
    authorize_url="https://github.com/login/oauth/authorize",
    authorize_params=None,
    api_base_url="https://api.github.com/",
    client_kwargs={"scope": "user:email"}
)

router = APIRouter()

@router.get("/login/google")
async def login_google(request: Request):
    redirect_uri = request.url_for("auth_google")
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/auth/google")
async def auth_google(request: Request):
    token = await oauth.google.authorize_access_token(request)
    user = await oauth.google.parse_id_token(request, token)
    # Create or get user from database
    # Generate JWT token
    return {"token": create_access_token(data={"sub": user.email})}
```

## 📊 Monitoring and Logging (Free Options)

1. **Application Logging** with Loguru:
   ```python
   from loguru import logger
   
   logger.add("logs/app.log", rotation="1 day", retention="7 days")
   ```

2. **Error Notifications** with SendGrid (free tier):
   ```python
   # app/services/notification_service.py
   import sendgrid
   from sendgrid.helpers.mail import Mail
   
   class NotificationService:
       def __init__(self, api_key, sender_email):
           self.client = sendgrid.SendGridAPIClient(api_key=api_key)
           self.sender_email = sender_email
       
       def send_error_notification(self, subject, error_details, recipient_email):
           message = Mail(
               from_email=self.sender_email,
               to_emails=recipient_email,
               subject=subject,
               plain_text_content=error_details
           )
           
           try:
               response = self.client.send(message)
               return response.status_code
           except Exception as e:
               logger.error(f"Failed to send notification: {str(e)}")
               return None
   ```

## 🔄 Backup Strategy (Free Tier)

1. **Database Backup**:
   - Neon.tech offers automatic daily backups on free tier
   - Supabase allows manual backups

2. **Application Data**:
   - Create a scheduled GitHub Action to export critical data
   - Example workflow:
   
   ```yaml
   # .github/workflows/backup.yml
   name: Database Backup
   
   on:
     schedule:
       - cron: '0 0 * * *'  # Daily at midnight
   
   jobs:
     backup:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v2
         - name: Set up Python
           uses: actions/setup-python@v2
           with:
             python-version: '3.10'
         - name: Install dependencies
           run: |
             pip install -r requirements.txt
         - name: Run backup script
           env:
             DATABASE_URL: ${{ secrets.DATABASE_URL }}
           run: python scripts/backup_db.py
         - name: Commit backup
           run: |
             git config --local user.email "action@github.com"
             git config --local user.name "GitHub Action"
             git add backups/
             git commit -m "Automated backup $(date +'%Y-%m-%d')" || echo "No changes to commit"
             git push
   ```

## 🚀 Scaling Considerations

While staying on free tiers, you can scale by:

1. **Optimizing Database Queries**:
   - Use proper indexing
   - Implement query caching
   - Paginate results

2. **Implementing Rate Limiting**:
   ```python
   from fastapi import FastAPI, Request, Response
   import time
   
   app = FastAPI()
   
   # Simple in-memory rate limiter (replace with Redis in production)
   rate_limit_data = {}
   
   @app.middleware("http")
   async def rate_limit_middleware(request: Request, call_next):
       client_ip = request.client.host
       current_time = time.time()
       
       # Clear old entries (sliding 1-minute window)
       if client_ip in rate_limit_data:
           rate_limit_data[client_ip] = [t for t in rate_limit_data[client_ip] if current_time - t < 60]
       else:
           rate_limit_data[client_ip] = []
       
       # Check rate limit (100 requests per minute)
       if len(rate_limit_data[client_ip]) >= 100:
           return Response(status_code=429, content="Rate limit exceeded")
       
       # Add request timestamp
       rate_limit_data[client_ip].append(current_time)
       
       # Process request
       response = await call_next(request)
       return response
   ```

3. **Using Cloudinary Image Transformations**:
   - Optimize images on-the-fly
   - Resize for different devices
   - Apply quality compression

## 🚀 Conclusion

This deployment strategy ensures OmniQuery can run completely on free-tier services while maintaining all functionality, including CrewAI agents and LangChain integration. The architecture is designed to be scalable and can be upgraded to paid tiers when needed without significant changes to the codebase. 