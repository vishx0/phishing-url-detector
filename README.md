# Phishing URL Detector

A comprehensive system for detecting phishing URLs using machine learning.

## Features
- **FastAPI Backend**: Provides a REST API for URL prediction and explanation.
- **Random Forest Model**: Trained on lexical, content, DNS, and SSL features.
- **React Dashboard**: Modern web interface to check URLs and view statistics.
- **Chrome Extension**: Real-time protection while browsing.

## Setup & Running (Native)

### 1. Prerequisites
- Python 3.8+
- Node.js & npm

### 2. Backend Setup
1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Train the initial model:
   ```bash
   python ml/train.py
   ```
3. Start the API server:
   ```bash
   uvicorn api.main:app --reload --port 8000
   ```
   The API will be available at `http://localhost:8000`.

### 3. Frontend Setup
1. Navigate to the dashboard directory:
   ```bash
   cd dashboard
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
   The dashboard will be available at `http://localhost:3000`.

### 4. Chrome Extension
1. Open Chrome and go to `chrome://extensions/`.
2. Enable "Developer mode".
3. Click "Load unpacked" and select the `extension` folder in this project.

## API Endpoints
- `POST /api/predict/`: Get a simple phishing prediction.
- `POST /api/explain/`: Get a detailed explanation of the prediction.
- `GET /health`: Check API status.
"# phishing-url-detector-" 
