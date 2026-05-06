@echo off
REM Quine AI - Frontend Installation Script for Windows
REM This script sets up the entire frontend environment

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║         Quine AI - Frontend Setup                          ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Check Node.js installation
echo 📍 Checking Node.js installation...
where node >nul 2>nul
if errorlevel 1 (
    echo ❌ Node.js is not installed. Please install from https://nodejs.org/
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('node -v') do set NODE_VERSION=%%i
echo ✅ Node.js %NODE_VERSION% found
echo.

REM Check npm installation
echo 📍 Checking npm...
where npm >nul 2>nul
if errorlevel 1 (
    echo ❌ npm is not installed
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('npm -v') do set NPM_VERSION=%%i
echo ✅ npm %NPM_VERSION% found
echo.

REM Show current directory
echo 📁 Frontend directory: %CD%
echo.

REM Install dependencies
echo 📦 Installing dependencies...
call npm install
if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)
echo.

REM Install dev dependencies
echo 📦 Installing dev dependencies...
call npm install -D tailwindcss postcss autoprefixer eslint
echo.

REM Create .env if it doesn't exist
if not exist ".env" (
    echo 📝 Creating .env file...
    copy .env.example .env >nul
    echo ✅ .env created (customize as needed)
) else (
    echo ✅ .env already exists
)

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║              Setup Complete! 🎉                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo 🚀 Next steps:
echo.
echo 1️⃣  Make sure your backend is running:
echo    Open PowerShell or Command Prompt and run:
echo    cd C:\Users\sourav.das\Desktop\Quine
echo    python -m q1.api
echo.
echo 2️⃣  Start the development server:
echo    npm run dev
echo.
echo 3️⃣  Open your browser to:
echo    http://localhost:3000
echo.
echo 4️⃣  Login with any email and password
echo.
echo 📚 For more information, see:
echo    - README.md (overview)
echo    - SETUP.md (detailed setup)
echo    - ..\QUICK_START.md (quick reference)
echo.
pause
