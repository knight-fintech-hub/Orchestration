# 🎯 Quine AI - Complete System Architecture & Deployment Guide

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER BROWSER                             │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    React Frontend                         │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │  │
│  │  │  Login Page  │  │  Chat Page   │  │ Signup Page  │   │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │  │
│  └────────────┬────────────────────────────────────────────┘  │
│               │ HTTP/WebSocket                                  │
└───────────────┼──────────────────────────────────────────────┘
                │
        ┌───────▼────────┐
        │  CORS Enabled  │
        │  API Gateway   │
        └───────┬────────┘
                │
┌───────────────▼──────────────────────────────────────────────────┐
│                    FastAPI Backend                               │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              HTTP Endpoints                             │   │
│  │  • /ttt/chat                (Chat)                      │   │
│  │  • /ttt/chat/stream         (Streaming)                │   │
│  │  • /ttt/sessions            (Session Mgmt)             │   │
│  │  • /extract/text            (Text Processing)          │   │
│  │  • /extract/audio           (Speech-to-Text)           │   │
│  │  • /tts/speak               (Text-to-Speech)           │   │
│  │  • /pipeline/voice          (Full Voice Pipeline)      │   │
│  │  • /health                  (Health Check)             │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │           Services & Orchestration                       │   │
│  │  • TTT Orchestrator (Text-to-Text)                      │   │
│  │  • LLM Adapter (Chain-of-Thought Routing)               │   │
│  │  • STT Adapter (Speech-to-Text)                         │   │
│  │  • TTS Adapter (Text-to-Speech)                         │   │
│  │  • Session Repository (Conversation History)            │   │
│  │  • GPU Manager (Model Management)                       │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Data Layer                                  │   │
│  │  • Session Storage                                       │   │
│  │  • Conversation History                                  │   │
│  │  • Message Persistence                                   │   │
│  └──────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
```

## Data Flow

### Chat Message Flow

```
User Input (Chat.jsx)
    ↓
sendMessageStream() [chatStore.js]
    ↓
axios.post('/ttt/chat/stream')
    ↓
Backend: ttt_chat_stream() [api.py]
    ↓
ttt.chat_stream() [ttt_orchestrator.py]
    ↓
Chain-of-Thought Processing
    ├─ Context Analysis
    ├─ Route Selection
    ├─ LLM Processing
    └─ Response Generation
    ↓
Server-Sent Events (SSE)
    ↓
EventSource stream in Frontend
    ↓
Real-time token display
    ↓
Message stored in session history
```

### Authentication Flow

```
Login Form Input
    ↓
useAuthStore.login()
    ↓
Token Generated (base64)
    ↓
localStorage.setItem('auth_token', token)
    ↓
Protected Routes Check Token
    ↓
Axios Interceptor Adds Header: Authorization: Bearer <token>
    ↓
API Request with Auth Header
    ↓
Backend Validates Token
    ↓
Response or 401 Unauthorized
```

## State Management

### Frontend State (Zustand)

```javascript
// Auth Store
{
  user: { email, id },
  token: "...",
  isLoading: boolean,
  error: string
}

// Chat Store
{
  sessions: [],
  currentChatId: string,
  messages: [],
  isLoading: boolean,
  isStreaming: boolean,
  error: string
}
```

### Backend State (Session Repository)

```python
{
  chat_id: str,
  user_id: str,
  created_at: datetime,
  updated_at: datetime,
  messages: [
    {
      role: "user" | "assistant",
      content: str,
      timestamp: datetime
    }
  ]
}
```

## Deployment Options

### 1. Local Development
```bash
# Terminal 1
python -m q1.api

# Terminal 2
cd frontend && npm run dev
```
- Fast iteration
- Full debugging
- Hot reload

### 2. Docker Compose (Recommended)
```bash
docker-compose up
```
- Single command setup
- Isolated environments
- Production-like setup

### 3. Kubernetes
```bash
# Create namespace
kubectl create namespace quine

# Deploy backend
kubectl apply -f k8s/backend.yaml -n quine

# Deploy frontend
kubectl apply -f k8s/frontend.yaml -n quine

# Expose services
kubectl port-forward svc/frontend 3000:3000 -n quine
kubectl port-forward svc/backend 8000:8000 -n quine
```

### 4. Cloud Deployment

#### Heroku
```bash
# Backend
heroku create quine-backend
git push heroku main

# Frontend  
vercel --prod
```

#### AWS
- Backend: Elastic Container Service (ECS)
- Frontend: CloudFront + S3
- Database: DynamoDB or RDS

#### GCP
- Backend: Cloud Run
- Frontend: Cloud Storage + CDN

#### Azure
- Backend: Container Instances
- Frontend: Static Web Apps

## Environment Configuration

### Frontend (.env)
```bash
VITE_API_BASE=http://localhost:8000
VITE_API_TIMEOUT=30000
VITE_APP_NAME=Quine AI
VITE_ENABLE_STREAMING=true
```

### Backend (config.py)
```python
API_HOST = "0.0.0.0"
API_PORT = 8000
API_WORKERS = 4
DEBUG = False
LOG_LEVEL = "INFO"

# Model Configuration
DEFAULT_MODEL = "qwen-text-to-text"
MAX_TOKENS = 512
TEMPERATURE = 0.7

# GPU Configuration
USE_GPU = torch.cuda.is_available()
GPU_MEMORY_FRACTION = 0.8
```

## Performance Optimization

### Frontend
1. **Code Splitting**: Lazy load pages
2. **Bundle Size**: Tree-shake unused code
3. **Caching**: Cache static assets (1 year)
4. **Compression**: Gzip responses
5. **Streaming**: Real-time message display
6. **Pagination**: Lazy load sessions

### Backend
1. **Model Caching**: Keep model in GPU memory
2. **Batch Processing**: Process multiple messages
3. **Connection Pooling**: Reuse database connections
4. **Async I/O**: Non-blocking operations
5. **Rate Limiting**: Prevent abuse
6. **Monitoring**: Track performance metrics

## Security Hardening

### Current State (Demo)
```
Frontend Auth: localStorage token
Backend Auth: No validation
API: CORS open to all origins
HTTPS: Not configured
```

### Production Checklist
- [ ] HTTP-only cookies for auth
- [ ] HTTPS/TLS encryption
- [ ] CORS whitelist specific origins
- [ ] CSRF token validation
- [ ] Rate limiting per IP/user
- [ ] Input sanitization
- [ ] SQL injection prevention
- [ ] XSS protection headers
- [ ] Security headers (CSP, HSTS)
- [ ] API key rotation
- [ ] Audit logging
- [ ] DDoS protection

## Monitoring & Logging

### Frontend Monitoring
```javascript
// Error tracking
window.addEventListener('error', (e) => {
  logger.error(e.message, e.stack);
});

// Performance tracking
performance.mark('message-sent');
performance.mark('response-received');
performance.measure('response-time', 'message-sent', 'response-received');
```

### Backend Monitoring
```python
# Logging setup
logger.info(f"Chat: {message[:100]}")
logger.error(f"Error: {error}")

# Metrics
- Request count
- Response time
- Error rate
- GPU memory usage
- Active sessions
```

### Alerting
- Monitor error rates
- Track response times
- Watch resource usage
- Set up notifications

## Troubleshooting Guide

### Common Issues & Solutions

#### Issue: CORS Error
```
Error: Access to XMLHttpRequest blocked by CORS
```
**Solution**:
1. Check backend CORSMiddleware is enabled
2. Verify VITE_API_BASE matches backend URL
3. Check browser Network tab for preflight requests

#### Issue: WebSocket Connection Failed
**Solution**:
1. Ensure backend is using EventSource (HTTP, not WebSocket)
2. Check browser console for specific error
3. Verify VITE_API_BASE in .env

#### Issue: Token Expiration
**Solution**:
1. Implement token refresh mechanism
2. Clear localStorage and re-login
3. Check token validity in browser DevTools

#### Issue: Streaming Not Working
**Solution**:
1. Verify backend supports Server-Sent Events
2. Check response headers: `Content-Type: text/event-stream`
3. Verify data format: `data: <content>\n\n`

## Maintenance

### Regular Tasks
- Update dependencies: `npm update`
- Security patches: Review advisories
- Log rotation: Archive old logs
- Database cleanup: Remove old sessions
- Monitoring: Review metrics

### Scaling Strategy
1. **Vertical**: Increase server resources
2. **Horizontal**: Load balance multiple instances
3. **Caching**: Redis for session management
4. **Database**: Optimize queries
5. **CDN**: Cache static assets globally

## Backup & Recovery

### Data Backup
```bash
# Backup session data
tar -czf sessions.tar.gz data/sessions/

# Backup database
mysqldump -u user -p database > backup.sql

# S3 backup
aws s3 sync ./data s3://bucket/backup/
```

### Recovery Procedure
1. Stop services
2. Restore from backup
3. Validate data integrity
4. Restart services
5. Test functionality

## CI/CD Pipeline

### GitHub Actions Example
```yaml
name: Deploy
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - run: npm install
      - run: npm test
      
  deploy:
    runs-on: ubuntu-latest
    needs: test
    steps:
      - uses: actions/checkout@v3
      - run: npm run build
      - run: docker build -t quine .
      - run: docker push gcr.io/project/quine
```

## Cost Estimation

### Infrastructure Costs
- Small setup: $5-10/month (Heroku, Vercel)
- Medium setup: $50-100/month (AWS)
- Large setup: $500+/month (Enterprise)

### Considerations
- Compute capacity
- Storage requirements
- Data transfer
- API calls
- Model inference costs

---

**Architecture Document Version 1.0**
Last Updated: 2026-05-01
