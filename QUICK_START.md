# Quine AI - Quick Start Guide

## One-Command Start

### Using Docker (Recommended)
```bash
cd /c/Users/sourav.das/Desktop/Quine
docker-compose up
```

Then visit:
- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Manual Start

**Terminal 1 - Backend:**
```bash
cd /c/Users/sourav.das/Desktop/Quine
python -m q1.api
```

**Terminal 2 - Frontend:**
```bash
cd /c/Users/sourav.das/Desktop/Quine/frontend
npm install  # First time only
npm run dev
```

## Login Credentials

For demo purposes, use any email and password:
- **Email**: demo@example.com
- **Password**: password123

## What's Included

### Backend Features
- ✅ Text extraction and processing
- ✅ Audio-to-text transcription (STT)
- ✅ LLM orchestration with chain-of-thought routing
- ✅ Text-to-speech synthesis
- ✅ Session management with chat history
- ✅ Real-time streaming responses
- ✅ Health checks and monitoring
- ✅ CORS support for frontend integration

### Frontend Features
- ✅ User authentication (login/signup)
- ✅ Protected chat interface
- ✅ Real-time message streaming
- ✅ Session history and switching
- ✅ Responsive design (mobile-friendly)
- ✅ Modern UI with Tailwind CSS
- ✅ Error handling and loading states
- ✅ Persistent authentication

## File Structure

```
frontend/
├── src/
│   ├── pages/
│   │   ├── Login.jsx          # Login page with validation
│   │   ├── Signup.jsx         # Registration page
│   │   └── Chat.jsx           # Main chat interface
│   ├── store/
│   │   ├── authStore.js       # Authentication state (Zustand)
│   │   └── chatStore.js       # Chat state and API calls
│   ├── api/
│   │   └── chatAPI.js         # API client with axios
│   ├── components/
│   │   └── ProtectedRoute.jsx # Auth guard for routes
│   ├── App.jsx                # Router configuration
│   └── main.jsx               # React entry point
├── index.html                 # HTML template
├── package.json               # Dependencies
└── vite.config.js             # Build configuration
```

## API Integration Points

### Chat Messages
```javascript
// Send message and get streaming response
POST /ttt/chat/stream
{
  "message": "user input",
  "chat_id": "optional-session-id",
  "temperature": 0.7,
  "top_p": 0.9,
  "max_new_tokens": 512
}
```

### Session Management
```javascript
// Get all sessions
GET /ttt/sessions

// Get specific session
GET /ttt/sessions/{chat_id}

// Delete session
DELETE /ttt/sessions/{chat_id}
```

### Health Check
```javascript
GET /health
```

## Development Commands

```bash
# Frontend development
cd frontend
npm run dev          # Start dev server (port 3000)
npm run build        # Build for production
npm run preview      # Preview production build
npm run lint         # Run ESLint

# Backend
python -m q1.api    # Run API (port 8000)
```

## Browser Console Tips

Check localStorage for auth token:
```javascript
localStorage.getItem('auth_token')
```

Check current chat messages:
```javascript
// Open DevTools → Application → Local Storage
```

## Troubleshooting

### Port Already in Use
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9

# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

### Module Not Found
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### CORS Errors
- Check backend is running on correct port
- Verify frontend API_BASE in `.env`
- Check CORS middleware in backend

### Streaming Not Working
- Ensure backend is properly streaming SSE
- Check browser console for errors
- Verify network tab shows event-stream

## Next Steps

1. **Customize Auth**: Replace mock authentication with your backend
2. **Add Audio Support**: Integrate audio input/output
3. **Enhance Styling**: Customize colors and themes
4. **Add Features**: Message reactions, file sharing, etc.
5. **Deploy**: Use Docker or platform of choice

## Support

For issues, check:
- Browser console (F12 → Console)
- Backend logs in terminal
- Network tab for API calls (F12 → Network)

---

**Built with**: React, Vite, Tailwind CSS, Zustand, Axios
