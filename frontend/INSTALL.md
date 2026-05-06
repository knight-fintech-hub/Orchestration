# 🚀 Quine AI - Complete Installation & Usage Guide

## System Requirements

- **Node.js**: 16.0 or higher
- **npm**: 7.0 or higher  
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum (8GB+ recommended for ML models)
- **Disk**: 2GB for dependencies and models

## Installation

### Step 1: Backend Setup (One-time)

The backend is already in place at `/c/Users/sourav.das/Desktop/Quine/q1`

Install Python dependencies:
```bash
cd /c/Users/sourav.das/Desktop/Quine
pip install fastapi uvicorn torch  # Install as needed
```

### Step 2: Frontend Setup

**Windows Users** (Recommended):
```bash
cd C:\Users\sourav.das\Desktop\Quine\frontend
setup.bat
```

**Mac/Linux Users**:
```bash
cd /c/Users/sourav.das/Desktop/Quine/frontend
bash setup.sh
```

**Manual Setup** (All Platforms):
```bash
cd /c/Users/sourav.das/Desktop/Quine/frontend
npm install
npm install -D tailwindcss postcss autoprefixer eslint
cp .env.example .env
```

## Running the Application

### Development Mode

**Terminal 1 - Start Backend:**
```bash
cd /c/Users/sourav.das/Desktop/Quine
python -m q1.api
```
Output should show:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

**Terminal 2 - Start Frontend:**
```bash
cd /c/Users/sourav.das/Desktop/Quine/frontend
npm run dev
```
Output should show:
```
VITE v5.0.0  ready in 500 ms

➜  Local:   http://localhost:3000/
```

**Access the Application:**
1. Open browser to: **http://localhost:3000**
2. Login with any email/password (demo mode)
3. Start chatting!

### Docker Mode (All-in-one)

```bash
cd /c/Users/sourav.das/Desktop/Quine
docker-compose up
```

Access:
- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Usage

### Login/Signup
1. Enter email address
2. Enter password (minimum 6 characters)
3. Click Login or Signup
4. You're now authenticated!

### Chat Interface

#### Sending Messages
1. Type message in input field
2. Press **Enter** to send (or click Send button)
3. Use **Shift+Enter** for new line
4. Response streams in real-time

#### Session Management
- **New Chat**: Click "New Chat" button to start fresh
- **Load Session**: Click session in sidebar to view history
- **Delete Session**: Hover and click trash icon
- **Logout**: Click logout button at bottom of sidebar

### Keyboard Shortcuts
- **Enter**: Send message
- **Shift+Enter**: New line in message
- **Escape**: (Future feature)

## File Structure

```
C:\Users\sourav.das\Desktop\Quine\
├── q1/                    # ← Backend (FastAPI)
│   ├── api.py            # Main API endpoints
│   ├── services/         # Business logic
│   ├── adapters/         # Integrations (LLM, STT, TTS)
│   └── repositories/     # Database layer
│
└── frontend/             # ← React UI (THIS FOLDER)
    ├── src/
    │   ├── pages/
    │   │   ├── Login.jsx       # Login page
    │   │   ├── Signup.jsx      # Signup page
    │   │   └── Chat.jsx        # Main chat UI
    │   ├── store/
    │   │   ├── authStore.js    # Auth state
    │   │   └── chatStore.js    # Chat state & API
    │   ├── api/
    │   │   └── chatAPI.js      # API client
    │   ├── components/
    │   │   └── ProtectedRoute.jsx
    │   ├── App.jsx             # Router
    │   └── main.jsx            # Entry point
    ├── index.html              # HTML template
    ├── package.json            # Dependencies
    ├── vite.config.js          # Build config
    ├── tailwind.config.js      # CSS config
    └── README.md               # Full documentation
```

## Common Tasks

### View Backend API Docs
```
http://localhost:8000/docs
```
Interactive Swagger UI for all endpoints

### Check Backend Health
```bash
curl http://localhost:8000/health
```

### View Frontend Logs
Open browser console: **F12** → **Console** tab

### Check Network Requests
Browser DevTools: **F12** → **Network** tab

### Clear Browser Cache
```bash
# Clear everything
localStorage.clear()

# Or in DevTools: Storage → Clear Site Data
```

## Customization

### Change Colors
Edit `frontend/src/index.css` and `tailwind.config.js`

### Change API Base URL
Edit `frontend/.env`:
```bash
VITE_API_BASE=http://your-api.com:8000
```

### Replace Auth System
Edit `frontend/src/store/authStore.js`:
```javascript
// Replace mock auth with real backend
const response = await axios.post('http://api/login', {
  email,
  password,
});
```

### Add Features
- **Messages**: Edit `Chat.jsx`
- **Styling**: Edit CSS files
- **State**: Edit store files
- **API**: Edit `chatAPI.js`

## Troubleshooting

### "Cannot find module 'react'"
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### "Port 3000 already in use"
```bash
# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Mac/Linux
lsof -ti:3000 | xargs kill -9
```

### "Cannot POST to localhost:8000"
- Ensure backend is running
- Check `VITE_API_BASE` in `.env`
- Check CORS headers in backend

### "Streaming not working"
- Check backend logs for errors
- Verify SSE support in browser
- Check DevTools Network tab for failed requests

### "Login not working"
- Clear localStorage: `localStorage.clear()`
- Check browser console for errors
- Reload page

## Production Build

```bash
cd frontend
npm run build
```

Creates optimized `dist/` folder ready for deployment

### Deploy to Vercel
```bash
npm install -g vercel
vercel
```

### Deploy to Netlify
```bash
# Build first
npm run build

# Drop dist/ folder to Netlify
```

### Deploy to Server
```bash
# Copy dist folder to web server
cp -r dist/ /var/www/quine/
```

## Performance Tips

1. **Use production build** for deployment
2. **Enable gzip compression** on server
3. **Cache static assets** (1 year TTL)
4. **Minimize API calls** - batch requests
5. **Use streaming** for long responses
6. **Lazy load components** for big apps

## Security Considerations

⚠️ **Current Implementation (Demo)**:
- Auth token stored in localStorage (not secure for production)
- No token refresh mechanism
- No HTTPS enforcement

✅ **Production Recommendations**:
- Use HTTP-only cookies for tokens
- Implement token refresh
- Add HTTPS/TLS
- Validate on backend
- Add CSRF protection
- Sanitize user input

## Support & Help

### Documentation
- **README.md** - Overview and features
- **SETUP.md** - Detailed setup guide
- **QUICK_START.md** - Quick reference

### Getting Help
1. Check terminal output for errors
2. Check browser console (F12)
3. Check DevTools Network tab
4. Review API logs from backend

### Debugging
```javascript
// In browser console:
localStorage.getItem('auth_token')  // Check token
// or check Application tab → Storage
```

## Next Steps

1. ✅ Run the app
2. ✅ Test login/chat
3. 📝 Customize colors and branding
4. 🔐 Connect real authentication
5. 🎙️ Add audio support
6. 🚀 Deploy to production

## Technologies Used

- **React 18** - UI framework
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Zustand** - State management
- **Axios** - HTTP client
- **React Router** - Navigation
- **Lucide React** - Icons

---

**Enjoy using Quine AI! 🎉**

For questions or issues, refer to the documentation files or check the code comments.
