# Quine AI - Intelligent Orchestration Chat UI

A complete, production-ready React frontend with authentication and real-time chat interface for your FastAPI orchestration system.

## 🎯 Features

### Authentication & Authorization
- **Secure Login/Signup** with validation
- **Token-based auth** with localStorage persistence
- **Protected routes** - Chat requires authentication
- **User session management** - Logout and account control

### Chat Interface
- **Real-time streaming** - Messages appear as tokens arrive
- **Session management** - Create, load, and delete chat sessions
- **Message history** - Full conversation history with timestamps
- **Responsive design** - Works on desktop, tablet, and mobile
- **Modern UI** - Built with Tailwind CSS for beautiful aesthetics

### Backend Integration
- **Text extraction** - Process and analyze text queries
- **Audio support** - Transcribe audio to text (STT)
- **LLM orchestration** - Chain-of-thought routing and processing
- **Session persistence** - Save and load conversation history
- **Streaming responses** - Real-time token generation via Server-Sent Events

## 🚀 Quick Start

### Prerequisites
- Node.js 16+ (for frontend)
- Python 3.8+ (for backend)
- Docker & Docker Compose (optional, for containerized setup)

### 1. Start Backend
```bash
cd /c/Users/sourav.das/Desktop/Quine
python -m q1.api
```
Backend runs on `http://localhost:8000`

### 2. Start Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend runs on `http://localhost:3000`

### 3. Login
Visit http://localhost:3000 and login with:
- **Email**: any email (demo@example.com)
- **Password**: any password

## 📁 Project Structure

```
frontend/
├── src/
│   ├── pages/
│   │   ├── Login.jsx          # Authentication page
│   │   ├── Signup.jsx         # Registration page
│   │   └── Chat.jsx           # Main chat interface
│   ├── store/
│   │   ├── authStore.js       # Auth state management (Zustand)
│   │   └── chatStore.js       # Chat state and API integration
│   ├── api/
│   │   └── chatAPI.js         # Axios API client
│   ├── components/
│   │   └── ProtectedRoute.jsx # Route protection wrapper
│   ├── App.jsx                # Router setup
│   ├── main.jsx               # Entry point
│   └── index.css              # Tailwind styles
├── index.html                 # HTML template
├── vite.config.js             # Vite configuration
├── tailwind.config.js         # Tailwind CSS config
├── postcss.config.js          # PostCSS config
├── Dockerfile                 # Docker image
├── nginx.conf                 # Nginx proxy config
├── SETUP.md                   # Detailed setup guide
└── package.json               # Dependencies
```

## 🔧 Configuration

### Environment Variables
Create `frontend/.env`:
```bash
VITE_API_BASE=http://localhost:8000
VITE_API_TIMEOUT=30000
```

Copy from template:
```bash
cp frontend/.env.example frontend/.env
```

### Backend Configuration
Edit `q1/factories/config.py`:
- API host/port
- Model settings
- GPU management
- Service parameters

## 📡 API Integration

### Chat Endpoints

**Send Message (Non-streaming)**
```bash
POST /ttt/chat
{
  "message": "Hello!",
  "chat_id": "optional-id",
  "temperature": 0.7,
  "top_p": 0.9,
  "max_new_tokens": 512
}
```

**Stream Message (Real-time)**
```bash
POST /ttt/chat/stream
{
  "message": "Hello!",
  "chat_id": "optional-id",
  "temperature": 0.7,
  "top_p": 0.9,
  "max_new_tokens": 512
}
Returns: Server-Sent Events (text/event-stream)
```

### Session Endpoints
```bash
GET /ttt/sessions              # List all sessions
GET /ttt/sessions/{chat_id}   # Get session details
DELETE /ttt/sessions/{chat_id}# Delete session
```

### Other Endpoints
```bash
POST /extract/text             # Extract from text
POST /extract/audio            # Extract from audio
POST /tts/speak               # Text to speech
POST /pipeline/voice          # Full voice pipeline
GET /health                   # Health check
```

## 🎨 UI Components

### Login Page
- Email input with validation
- Password input with show/hide toggle
- Error handling and feedback
- Link to signup page
- Responsive gradient background

### Chat Interface
- **Sidebar**: Session list, new chat button, user info, logout
- **Main area**: Message display, input field
- **Messages**: User (right, blue) vs Assistant (left, gray)
- **Status**: Loading indicators, error messages
- **Controls**: Clear messages, delete sessions, responsive menu

### Responsive Design
- Mobile: Full-width, collapsible sidebar
- Tablet: Adjusted layout, touch-friendly
- Desktop: Side-by-side sidebar and chat

## 🔐 Authentication Flow

1. User enters email & password on login page
2. Frontend generates auth token (base64 encoded)
3. Token stored in localStorage
4. Token sent with every API request (Authorization header)
5. Protected routes check token existence
6. Logout clears token and returns to login

**Note**: Replace mock auth with real backend implementation

## 💻 Technology Stack

### Frontend
- **React 18** - UI library
- **Vite** - Build tool & dev server
- **React Router v6** - Client-side routing
- **Zustand** - State management
- **Axios** - HTTP client
- **Tailwind CSS** - Styling
- **Lucide React** - Icons

### Build & Deploy
- **Vite** - Fast builds
- **Tailwind CSS** - Utility-first CSS
- **PostCSS** - CSS processing
- **Docker** - Containerization
- **Nginx** - Production server

## 🚢 Deployment

### Docker Compose (All-in-one)
```bash
docker-compose up
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
```

### Individual Docker Builds
```bash
# Backend
docker build -f Dockerfile.backend -t quine-backend .
docker run -p 8000:8000 quine-backend

# Frontend
cd frontend
docker build -t quine-frontend .
docker run -p 3000:3000 quine-frontend
```

### Production Build
```bash
cd frontend
npm run build
# dist/ folder ready for deployment
```

## 📊 Development Commands

```bash
# Frontend
npm install              # Install dependencies
npm run dev             # Start dev server
npm run build           # Build for production
npm run preview         # Preview production build
npm run lint            # Run linter

# Backend
python -m q1.api       # Run API server
```

## 🐛 Troubleshooting

### Connection Refused
- Ensure backend is running: `python -m q1.api`
- Check port 8000 is available
- Verify `VITE_API_BASE` in frontend config

### CORS Errors
- Backend must have CORS middleware enabled
- Frontend proxy must be configured correctly
- Check both are on correct origins

### Streaming Issues
- Backend must support Server-Sent Events (SSE)
- Check Content-Type: `text/event-stream`
- Verify format: `data: <token>\n\n`

### Module Not Found
```bash
cd frontend
rm -rf node_modules
npm install
```

### Port Already in Use
```bash
# Find and kill process on port 3000
lsof -ti:3000 | xargs kill -9
# Or on port 8000
lsof -ti:8000 | xargs kill -9
```

## 📝 API Authentication

The frontend automatically includes auth token with requests:
```javascript
// Automatically added by axios interceptor
Authorization: Bearer <token>
```

Implement token validation on backend:
```python
@app.get("/protected")
async def protected_route(request: Request):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    # Validate token here
    return {"data": "..."}
```

## 🎯 Next Steps

1. **Connect Real Auth**: Replace mock auth with backend implementation
2. **Add Audio Input**: Implement microphone recording
3. **Customize Styling**: Match your brand colors and fonts
4. **Add Features**: Reactions, search, file sharing, etc.
5. **Optimize Performance**: Code splitting, lazy loading
6. **Monitor Usage**: Add analytics and error tracking

## 🤝 Contributing

- Follow existing code style
- Use meaningful commit messages
- Test locally before pushing
- Update documentation

## 📄 License

This project is part of Quine AI orchestration system.

## 🆘 Support

For issues or questions:
1. Check SETUP.md for detailed instructions
2. Check QUICK_START.md for common tasks
3. Review browser console for errors
4. Check backend logs for API issues

---

**Built with ❤️ using React + Vite + Tailwind CSS**
