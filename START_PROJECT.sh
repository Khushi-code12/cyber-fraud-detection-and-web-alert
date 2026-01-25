#!/bin/bash

# FraudSense AI - Quick Start Script for Mac/Linux

echo ""
echo "========================================"
echo "FraudSense AI - Project Startup"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed"
    echo "Please install Node.js from https://nodejs.org/"
    exit 1
fi

echo "Python version:"
python3 --version
echo ""
echo "Node.js version:"
node --version
echo ""

# Create logs directory
mkdir -p logs

# Start Backend
echo "Starting Backend Server..."
echo ""
cd backend
pip3 install -r requirements.txt > ../logs/backend_install.log 2>&1
python3 main.py > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"
cd ..

# Wait for backend to start
sleep 5

# Start Frontend
echo "Starting Frontend Server..."
echo ""
cd fraudsense-frontend
npm install > ../logs/frontend_install.log 2>&1
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"
cd ..

# Wait for frontend to start
sleep 5

echo ""
echo "========================================"
echo "FraudSense AI is Starting!"
echo "========================================"
echo ""
echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo ""
echo "Opening browser..."
sleep 2

# Open browser (works on Mac and Linux)
if [[ "$OSTYPE" == "darwin"* ]]; then
    open http://localhost:3000
else
    xdg-open http://localhost:3000 2>/dev/null || echo "Please open http://localhost:3000 in your browser"
fi

echo ""
echo "Project is running!"
echo ""
echo "To stop the servers, run:"
echo "  kill $BACKEND_PID"
echo "  kill $FRONTEND_PID"
echo ""
echo "Or press Ctrl+C in each terminal"
echo ""

# Keep script running
wait
