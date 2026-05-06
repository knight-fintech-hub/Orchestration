# Quine AI - Complete Setup Guide

## Project Structure

```
Quine/
├── q1/                          # Backend (FastAPI)
│   ├── api.py                   # Main API endpoints
│   ├── factories/               # DI container and config
│   ├── services/                # Business logic
│   ├── repositories/            # Data layer
│   ├── adapters/                # External integrations
│   └── dtos/                    # Request/response models
│
└── frontend/                    # React UI
    ├── src/
    │   ├── pages/               # Page components (Login, Chat)
    │   ├── store/               # Zustand stores (auth, chat)
    │   ├── api/                 # API client
    │   ├── components/          # Reusable components
    │   ├── App.jsx              # Main app
    │   └── main.jsx             # Entry point
    ├── index.html               # HTML template
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── postcss.config.js
```

## Setup Instructions

### Backend (FastAPI)

1. **Install dependencies:**
   ```bash
   cd /c/Users/sourav.das/Desktop/Quine
   pip install fastapi uvicorn torch
   # Install other dependencies as needed
   ```

2. **Run the backend:**
   ```bash
   python -m q1.api
   ```
   The API will be available at `http://localhost:8000`

### Frontend (React + Vite)

1. **Install Node.js** (if not already installed)
   - Download from https://nodejs.org/

2. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

3. **Install Tailwind CSS:**
   ```bash
   npm install -D tailwindcss postcss autoprefixer
   ```

4. **Run development server:**
   ```bash
   npm run dev
   ```
   The UI will be available at `http://localhost:3000`

5. **Build for production:**
   ```bash
   npm run build
   ```

## Features

### Authentication
- **Login**: Email + password authentication
- **Signup**: Create new account with validation
- **Session persistence**: Auth token stored in localStorage
- **Protected routes**: Chat interface requires login

### Chat Interface
- **Real-time messaging**: Streaming responses from LLM
- **Session management**: Save and load conversation history
- **Multiple sessions**: Switch between different conversations
- **Message history**: Scroll through past messages with timestamps
- **User sidebar**: Quick access to all sessions and logout

### Integration with Backend
- **Text extraction**: `/extract/text` endpoint
- **Audio processing**: `/extract/audio` endpoint
- **TTT Orchestration**: 
  - `/ttt/chat` - Non-streaming chat
  - `/ttt/chat/stream` - Real-time streaming
  - `/ttt/sessions` - List all sessions
  - `/ttt/sessions/{chat_id}` - Get session details
  - `/ttt/sessions/{chat_id}` - Delete session

## API Communication

### Authentication Flow
1. User logs in with email/password
2. Token generated and stored in localStorage
3. Token sent with each request via Authorization header
4. Protected routes check token validity

### Chat Flow
1. User sends message
2. Frontend calls `/ttt/chat/stream` endpoint
3. Backend processes message and streams response
4. Frontend displays tokens as they arrive
5. Message and response stored in session history

## Configuration

### Backend Configuration
Edit `q1/factories/config.py` to configure:
- API host and port
- Model settings
- GPU management
- Other service parameters

### Frontend Configuration
Edit `.env` (create if needed):
```bash
VITE_API_BASE=http://localhost:8000
VITE_API_TIMEOUT=30000
```

## Deployment

### Docker Deployment
```bash
# Build both containers
docker-compose build

# Run both services
docker-compose up
```

### Standalone Deployment
1. **Backend**: Deploy FastAPI app using gunicorn/uvicorn
2. **Frontend**: Deploy built files to static hosting (nginx, S3, etc.)

## Troubleshooting

### CORS Issues
- Frontend and backend must be on same origin or have proper CORS config
- Check `frontend/vite.config.js` proxy settings
- Backend already has `CORSMiddleware` configured

### Connection Issues
- Ensure backend is running on `http://localhost:8000`
- Check frontend `.env` API_BASE configuration
- Verify no firewall blocks connections

### Authentication Issues
- Check localStorage for auth_token
- Verify token format in browser DevTools
- Clear localStorage and re-login if needed

### Streaming Issues
- Ensure backend is returning Server-Sent Events correctly
- Check browser console for SSE errors
- Verify fetch API supports EventSource

## Development Notes

- **State Management**: Zustand for auth and chat state
- **API Client**: Axios with interceptors for auth
- **Styling**: Tailwind CSS utility-first approach
- **Routing**: React Router v6
- **Icons**: Lucide React
- **Build**: Vite for fast development and production builds
