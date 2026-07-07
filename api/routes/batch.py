from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import joblib
import os
import sys
import pandas as pd
import time
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from feature_extraction.pipeline import async_extract_features_batch
import numpy as np
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'monitoring'))
from metrics import log_prediction, log_error

router = APIRouter()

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

class BatchRequest(BaseModel):
    urls: list[URLRequest]

class URLResponse(BaseModel):
    url: str
    is_phishing: bool
    phishing_probability: float
    confidence: str

class BatchResponse(BaseModel):
    results: list[URLResponse]
    summary: dict

@router.post("/", response_model=BatchResponse)
async def predict_batch(request: BatchRequest):
    if not model_loaded:
        raise HTTPException(status_code=503, detail="Model not available")
    
    if not request.urls:
        raise HTTPException(status_code=400, detail="No URLs provided")
    
    if len(request.urls) > 100:
        raise HTTPException(status_code=400, detail="Too many URLs. Maximum 100 per request.")
    
    try:
        # Extract URLs
        url_strings = [url_request.url for url_request in request.urls]
        
        # Extract features asynchronously
        features_df = await async_extract_features_batch(url_strings)
        
        # Ensure we have all required features in the correct order
        features_df = features_df.reindex(columns=feature_names, fill_value=0)
        
        # Convert to numeric and handle missing values
        features_df = features_df.apply(pd.to_numeric, errors='coerce').fillna(0)
        
        # Scale features
        features_scaled = scaler.transform(features_df)
        
        # Make predictions
        predictions = model.predict(features_scaled)
        probabilities = model.predict_proba(features_scaled)[:, 1]  # Probability of phishing
        
        # Process results
        results = []
        phishing_count = 0
        
        for i, url in enumerate(url_strings):
            prediction = predictions[i]
            probability = probabilities[i]
            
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
            
            result = URLResponse(
                url=url,
                is_phishing=bool(prediction),
                phishing_probability=float(probability),
                confidence=confidence
            )
            results.append(result)
            
            if bool(prediction):
                phishing_count += 1
        
        # Create summary
        summary = {
            "total_urls": len(url_strings),
            "phishing_count": phishing_count,
            "legitimate_count": len(url_strings) - phishing_count,
            "phishing_percentage": round((phishing_count / len(url_strings)) * 100, 2)
        }
        
        return BatchResponse(results=results, summary=summary)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")