from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import joblib
import os
import sys
import pandas as pd
import time
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from feature_extraction.pipeline import async_extract_features_batch
import numpy as np
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'monitoring'))
from metrics import log_prediction, log_error
from cachetools import TTLCache

router = APIRouter()

# Prediction cache: max 1000 items, expires in 1 hour (3600 seconds)
prediction_cache = TTLCache(maxsize=1000, ttl=3600)

# Load model and scaler
model_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'ml', 'models')
model_path = os.path.join(model_dir, 'phishing_rf_model.pkl')
scalar_path = os.path.join(model_dir, 'feature_scaler.pkl')
feature_names_path = os.path.join(model_dir, 'feature_names.pkl')

try:
    model = joblib.load(model_path)
    scaler = joblib.load(scalar_path)
    feature_names = joblib.load(feature_names_path)
    model_loaded = True
except Exception as e:
    print(f"Error loading model: {e}")
    model_loaded = False

class URLRequest(BaseModel):
    url: str

class URLResponse(BaseModel):
    url: str
    is_phishing: bool
    phishing_probability: float
    confidence: str

@router.post("/", response_model=URLResponse)
async def predict_url(request: URLRequest):
    if not model_loaded:
        raise HTTPException(status_code=503, detail="Model not available")
    
    # Check cache first
    if request.url in prediction_cache:
        cached_result = prediction_cache[request.url]
        return URLResponse(
            url=request.url,
            is_phishing=cached_result['is_phishing'],
            phishing_probability=cached_result['phishing_probability'],
            confidence=cached_result['confidence']
        )
    
    start_time = time.time()
    
    try:
        # Extract features asynchronously
        features_df = await async_extract_features_batch([request.url])
        
        # Ensure we have all required features in the correct order
        features_df = features_df.reindex(columns=feature_names, fill_value=0)
        
        # Convert to numeric and handle missing values
        features_df = features_df.apply(pd.to_numeric, errors='coerce').fillna(0)
        
        # Scale features
        features_scaled = scaler.transform(features_df)
        
        # Make prediction
        prediction = model.predict(features_scaled)[0]
        probability = model.predict_proba(features_scaled)[0][1]  # Probability of phishing
        
        # Determine confidence level
        if probability >= 0.9:
            confidence = "Very High"
        elif probability >= 0.7:
            confidence = "High"
        elif probability >= 0.5:
            confidence = "Medium"
        elif probability >= 0.3:
            confidence = "Low"
        else:
            confidence = "Very Low"
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Log prediction for monitoring
        log_prediction(request.url, bool(prediction), float(probability), processing_time)
        
        # Store in cache
        prediction_cache[request.url] = {
            'is_phishing': bool(prediction),
            'phishing_probability': float(probability),
            'confidence': confidence
        }
        
        return URLResponse(
            url=request.url,
            is_phishing=bool(prediction),
            phishing_probability=float(probability),
            confidence=confidence
        )
    
    except Exception as e:
        # Log error for monitoring
        log_error("PREDICTION_ERROR", str(e))
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")