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

class FeatureImportance(BaseModel):
    feature: str
    importance: float
    value: float

class ExplanationResponse(BaseModel):
    url: str
    is_phishing: bool
    phishing_probability: float
    top_features: list[FeatureImportance]
    all_features: dict[str, float]
    explanation: str

@router.post("/", response_model=ExplanationResponse)
async def explain_url(request: URLRequest):
    if not model_loaded:
        raise HTTPException(status_code=503, detail="Model not available")
    
    start_time = time.time()
    
    try:
        # Extract features asynchronously
        features_df = await async_extract_features_batch([request.url])
        
        # Ensure we have all required features in the correct order
        features_df = features_df.reindex(columns=feature_names, fill_value=0)
        
        # Convert to numeric and handle missing values
        features_df = features_df.apply(pd.to_numeric, errors='coerce').fillna(0)
        
        # All features dict for deep dive
        all_features_dict = features_df.iloc[0].to_dict()

        # Scale features
        features_scaled = scaler.transform(features_df)
        
        # Make prediction
        prediction = model.predict(features_scaled)[0]
        probability = model.predict_proba(features_scaled)[0][1]  # Probability of phishing
        
        # Get feature importances
        importances = model.feature_importances_
        feature_importance_pairs = list(zip(feature_names, importances))
        feature_importance_pairs.sort(key=lambda x: x[1], reverse=True)
        
        # Get top 10 features with their values
        top_features = [
            FeatureImportance(
                feature=feat, 
                importance=float(imp),
                value=float(all_features_dict.get(feat, 0))
            )
            for feat, imp in feature_importance_pairs[:10]
        ]
        
        # Create explanation
        if probability >= 0.7:
            explanation = f"The URL shows strong indicators of being a phishing site. Key contributing factors include high values in {top_features[0].feature} and {top_features[1].feature}."
        elif probability >= 0.4:
            explanation = f"The URL shows some indicators of being a phishing site, but also has legitimate characteristics. Features like {top_features[0].feature} contribute to the risk assessment."
        else:
            explanation = f"The URL appears to be legitimate. It shows low values in high-risk features like {top_features[-1].feature}."
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Log prediction for monitoring
        log_prediction(request.url, bool(prediction), float(probability), processing_time)
        
        return ExplanationResponse(
            url=request.url,
            is_phishing=bool(prediction),
            phishing_probability=float(probability),
            top_features=top_features,
            all_features=all_features_dict,
            explanation=explanation
        )
    
    except Exception as e:
        # Log error for monitoring
        log_error("EXPLANATION_ERROR", str(e))
        raise HTTPException(status_code=500, detail=f"Explanation error: {str(e)}")