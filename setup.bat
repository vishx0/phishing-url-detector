@echo off
echo =========================================
echo Setting up Phishing URL Detector Project
echo =========================================
echo.

echo [1/3] Installing Python Dependencies...
pip install -r requirements.txt
echo.

echo [2/3] Installing Root Node Dependencies...
call npm install
echo.

echo [3/3] Installing Dashboard Dependencies...
cd dashboard
call npm install
cd ..
echo.

echo =========================================
echo Setup Complete!
echo You can now double-click run.bat or type "npm run dev" to start.
echo =========================================
pause
