"""
Deployment and Configuration Guide

This document covers deployment options for the Connect agent system,
including service mode, batch processing, and web UI hosting.

## Local Development

### Prerequisites
- Python 3.10+
- Node.js 16+ (for web UI)
- pip and npm package managers

### Setup

1. Clone the repository and navigate to the project root.

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install Node dependencies:
   ```bash
   cd web
   npm install
   cd ..
   ```

### Running Components

#### CLI Mode
```bash
# Single run
python -m src.agent.loop --run-once

# Daemon mode
python -m src.agent.loop --daemon --poll 60

# Batch processing
python -m src.agent.loop --batch-dir ./input_texts

# Peer feedback
python -m src.agent.loop --peer-feedback --input-file feedback_input.txt
```

#### API Service
```bash
# Start the FastAPI server
python -m uvicorn src.service.api:app --reload --port 8000
```

#### Web UI
```bash
# In the web directory
cd web
npm start  # Starts on http://localhost:3000
```

## Production Deployment

### Docker Deployment

Create a `Dockerfile` in the project root:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ src/
COPY config.json .

# Expose API port
EXPOSE 8000

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV CONNECT_API_KEY=${CONNECT_API_KEY}

# Run the API service
CMD ["uvicorn", "src.service.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t connect-agent .
docker run -p 8000:8000 -e CONNECT_API_KEY=your-key connect-agent
```

### Azure App Service

1. Create an App Service plan:
   ```bash
   az appservice plan create --name connect-plan --resource-group your-rg --sku B1 --is-linux
   ```

2. Create a web app:
   ```bash
   az webapp create --resource-group your-rg --plan connect-plan --name connect-agent-app --runtime "PYTHON|3.10"
   ```

3. Configure deployment from Git or container registry.

4. Set environment variables via Azure Portal or CLI:
   ```bash
   az webapp config appsettings set --resource-group your-rg --name connect-agent-app \
     --settings CONNECT_API_KEY=your-key NOTION_API_KEY=notion-key
   ```

### Environment Configuration

Required environment variables:

```bash
# API Configuration
CONNECT_API_KEY=your-secure-api-key              # Required for API authentication
CONNECT_SSO_ENABLED=false                         # Optional: enable SSO
CONNECT_SSO_HEADER=X-User-ID                     # Optional: SSO header name

# Sync Services
NOTION_API_KEY=your-notion-key                   # Optional: for Notion sync
NOTION_DATABASE_ID=your-notion-db-id             # Optional
AIRTABLE_API_KEY=your-airtable-key               # Optional: for Airtable sync
AIRTABLE_BASE_ID=your-airtable-base-id           # Optional

# Agent Configuration
AGENT_CONFIG_PATH=./config.json                  # Path to config file
```

### Web UI Deployment

Build the React app for production:

```bash
cd web
npm run build
```

Deploy the `build/` directory to a static hosting service:
- Azure Static Web Apps
- AWS S3 + CloudFront
- GitHub Pages
- Netlify
- Vercel

Configure the API endpoint in the production build via environment variables or build-time configuration.

### API Documentation

Once the service is running, access the API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Monitoring and Logging

### Application Insights Integration

Add to your service startup:

```python
from azure.monitor.opentelemetry import configure_azure_monitor

configure_azure_monitor()
```

### Logging Configuration

The agent logs processed items to `data/processed_log.json` and summaries to `data/summary_log.json`.

Check the log files for:
- Processed items tracking
- Sync operation results
- API request/response logs

## Security Best Practices

1. **API Keys**: Store in Azure Key Vault, not in code
   ```bash
   az keyvault create --name connect-vault --resource-group your-rg
   az keyvault secret set --vault-name connect-vault --name api-key --value your-key
   ```

2. **CORS Configuration**: Configure CORS for web UI
   ```python
   from fastapi.middleware.cors import CORSMiddleware
   
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["https://your-domain.com"],
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```

3. **HTTPS Only**: Ensure all communications use HTTPS in production

4. **Rate Limiting**: Consider adding rate limiting for API endpoints
   ```python
   from slowapi import Limiter
   limiter = Limiter(key_func=get_remote_address)
   ```

## Scaling Considerations

For high-volume batch processing:

1. **Background Tasks**: Use Celery or similar for async processing
2. **Database**: Switch to PostgreSQL or similar for production tracking
3. **Caching**: Add Redis for frequently accessed data
4. **Load Balancing**: Use Azure Load Balancer or API Management

## Troubleshooting

### API Connection Issues

Check if the API service is running:
```bash
curl http://localhost:8000/health
```

### Authentication Failures

Verify the API key:
```bash
curl -H "X-API-Key: your-key" http://localhost:8000/user/me
```

### Sync Service Errors

Check environment variables and credentials:
```bash
# Notion
echo $NOTION_API_KEY
echo $NOTION_DATABASE_ID

# Airtable
echo $AIRTABLE_API_KEY
echo $AIRTABLE_BASE_ID
```

## Support

For issues or questions:
1. Check the README.md for general usage
2. Review example files in the `examples/` directory
3. Check the test files in `tests/` for usage patterns
4. Run tests to verify your setup: `pytest tests/`
"""