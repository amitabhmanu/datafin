# DataFin Deployment Guide

This guide covers deploying the DataFin project to various environments.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Git
- Access to OpenAI/Anthropic API

### 1. Clone and Setup
```bash
git clone <your-repository-url>
cd dataFin
```

### 2. Environment Setup
```bash
# Copy environment template
cp env_complete.txt .env

# Edit .env with your API keys
# Required: OPENAI_API_KEY
# Optional: ANTHROPIC_API_KEY
```

### 3. Install Dependencies
```bash
# Python dependencies
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend dependencies
cd frontend
npm install
cd ..
```

## 🏠 Local Development

### Start Backend
```bash
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 5001
```

### Start Frontend
```bash
cd frontend
npm start
```

### Access URLs
- Frontend: http://localhost:3000
- Backend API: http://localhost:5001
- API Docs: http://localhost:5001/docs

## 🐳 Docker Deployment

### Docker Compose
```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Individual Containers
```bash
# Backend
docker build -t datafin-backend ./backend
docker run -p 5001:5001 datafin-backend

# Frontend
docker build -t datafin-frontend ./frontend
docker run -p 3000:3000 datafin-frontend
```

## ☁️ Cloud Deployment

### Heroku

#### Backend
```bash
# Create Heroku app
heroku create your-datafin-backend

# Set environment variables
heroku config:set OPENAI_API_KEY=your_key
heroku config:set ANTHROPIC_API_KEY=your_key

# Deploy
git push heroku main
```

#### Frontend
```bash
# Build frontend
cd frontend
npm run build

# Deploy to Heroku or use static hosting
```

### AWS

#### Backend (ECS/Fargate)
```bash
# Build Docker image
docker build -t datafin-backend ./backend

# Push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin your-account.dkr.ecr.us-east-1.amazonaws.com
docker tag datafin-backend:latest your-account.dkr.ecr.us-east-1.amazonaws.com/datafin-backend:latest
docker push your-account.dkr.ecr.us-east-1.amazonaws.com/datafin-backend:latest

# Deploy to ECS
aws ecs update-service --cluster your-cluster --service datafin-service --force-new-deployment
```

#### Frontend (S3 + CloudFront)
```bash
# Build frontend
cd frontend
npm run build

# Sync to S3
aws s3 sync build/ s3://your-bucket-name --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation --distribution-id your-distribution-id --paths "/*"
```

### Google Cloud Platform

#### Backend (Cloud Run)
```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/your-project/datafin-backend ./backend

# Deploy to Cloud Run
gcloud run deploy datafin-backend \
  --image gcr.io/your-project/datafin-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

#### Frontend (Firebase Hosting)
```bash
# Install Firebase CLI
npm install -g firebase-tools

# Initialize Firebase
firebase init hosting

# Build and deploy
cd frontend
npm run build
firebase deploy
```

## 🔧 Production Configuration

### Environment Variables
```bash
# Production settings
NODE_ENV=production
BACKEND_PORT=5001
FRONTEND_PORT=3000
BACKEND_HOST=0.0.0.0

# Security
CORS_ORIGINS=https://yourdomain.com
SECRET_KEY=your-secret-key

# Database
DATABASE_URL=your-database-url

# File Storage
UPLOAD_DIR=/app/uploads
MAX_FILE_SIZE=52428800
```

### SSL/HTTPS
```bash
# For production, always use HTTPS
# Set up SSL certificates (Let's Encrypt, etc.)
# Configure reverse proxy (Nginx, Apache)
```

### Reverse Proxy (Nginx)
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    # Frontend
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    # Backend API
    location /api/ {
        proxy_pass http://localhost:5001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    # WebSocket
    location /ws/ {
        proxy_pass http://localhost:5001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## 📊 Monitoring & Logging

### Health Checks
```bash
# Backend health
curl http://localhost:5001/api/health

# Frontend health
curl http://localhost:3000
```

### Logs
```bash
# Backend logs
docker-compose logs -f backend

# Frontend logs
docker-compose logs -f frontend

# Application logs
tail -f logs/app.log
```

### Metrics
```bash
# Enable Prometheus metrics
# Add monitoring endpoints
# Set up alerting
```

## 🔒 Security Considerations

### API Keys
- Never commit API keys to Git
- Use environment variables
- Rotate keys regularly
- Use least privilege access

### File Uploads
- Validate file types
- Limit file sizes
- Scan for malware
- Store files securely

### Database
- Use connection pooling
- Implement proper indexing
- Regular backups
- Monitor performance

### Network
- Use HTTPS in production
- Configure CORS properly
- Rate limiting
- DDoS protection

## 🚨 Troubleshooting

### Common Issues

1. **Port Conflicts**
   ```bash
   # Check what's using the port
   netstat -tulpn | grep :5001
   lsof -i :5001
   ```

2. **Permission Issues**
   ```bash
   # Fix file permissions
   chmod -R 755 uploads/
   chown -R www-data:www-data uploads/
   ```

3. **Memory Issues**
   ```bash
   # Monitor memory usage
   free -h
   docker stats
   ```

4. **Database Issues**
   ```bash
   # Check database connection
   python -c "import sqlite3; sqlite3.connect('data/datafin.db')"
   ```

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
export DEBUG=true

# Start with debug
uvicorn app:app --reload --log-level debug
```

## 📈 Scaling

### Horizontal Scaling
- Load balancer
- Multiple backend instances
- Database clustering
- CDN for static assets

### Vertical Scaling
- Increase server resources
- Optimize database queries
- Implement caching
- Use async processing

## 🔄 CI/CD Pipeline

### GitHub Actions Example
```yaml
name: Deploy
on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to production
        run: |
          # Your deployment commands
```

## 📚 Additional Resources

- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [React Deployment](https://create-react-app.dev/docs/deployment/)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [Security Checklist](https://owasp.org/www-project-top-ten/)

---

**Happy Deploying! 🚀**
