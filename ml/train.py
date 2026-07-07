import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.preprocessing import StandardScaler
import joblib
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from feature_extraction.pipeline import extract_features_batch

def load_or_create_dataset():
    """
    Load a phishing dataset from CSV or create a synthetic one for demonstration.
    """
    dataset_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'dataset.csv')
    
    if os.path.exists(dataset_path):
        print(f"Loading dataset from {dataset_path}...")
        df = pd.read_csv(dataset_path)
        return df['url'].tolist(), df['label'].tolist()
    
    print("CSV dataset not found. Generating synthetic dataset...")
    # Legitimate URLs (safe)
    legitimate_urls = [
        "https://www.google.com", "https://www.youtube.com", "https://www.facebook.com", "https://www.twitter.com", "https://www.instagram.com",
        "https://www.wikipedia.org", "https://www.linkedin.com", "https://www.amazon.com", "https://www.netflix.com", "https://www.apple.com",
        "https://www.microsoft.com", "https://www.github.com", "https://www.stackoverflow.com", "https://www.reddit.com", "https://www.yahoo.com",
        "https://www.bing.com", "https://www.office.com", "https://www.live.com", "https://www.twitch.tv", "https://www.zoom.us",
        "https://www.spotify.com", "https://www.adobe.com", "https://www.wordpress.org", "https://www.blogspot.com", "https://www.tumblr.com",
        "https://www.vimeo.com", "https://www.pinterest.com", "https://www.imdb.com", "https://www.quora.com", "https://www.craigslist.org",
        "https://www.nytimes.com", "https://www.cnn.com", "https://www.bbc.com", "https://www.theguardian.com", "https://www.washingtonpost.com",
        "https://www.forbes.com", "https://www.wsj.com", "https://www.usatoday.com", "https://www.reuters.com", "https://www.bloomberg.com",
        "https://www.weather.com", "https://www.espn.com", "https://www.foxnews.com", "https://www.nbcnews.com", "https://www.abcnews.go.com",
        "https://www.cbsnews.com", "https://www.huffpost.com", "https://www.buzzfeed.com", "https://www.vice.com", "https://www.vox.com",
        "https://www.wired.com", "https://www.theverge.com", "https://www.techcrunch.com", "https://www.engadget.com", "https://www.arstechnica.com",
        "https://www.cnet.com", "https://www.gizmodo.com", "https://www.mashable.com", "https://www.zdnet.com", "https://www.pcworld.com",
        "https://www.ign.com", "https://www.tomsguide.com", "https://www.macrumors.com", "https://www.9to5mac.com", "https://www.androidcentral.com",
        "https://www.ebay.com", "https://www.walmart.com", "https://www.etsy.com", "https://www.target.com", "https://www.bestbuy.com",
        "https://www.homedepot.com", "https://www.lowes.com", "https://www.costco.com", "https://www.macys.com", "https://www.ikea.com",
        "https://www.chase.com", "https://www.wellsfargo.com", "https://www.bankofamerica.com", "https://www.citi.com", "https://www.capitalone.com",
        "https://www.usbank.com", "https://www.pnc.com", "https://www.discover.com", "https://www.americanexpress.com", "https://www.paypal.com",
        "https://www.stripe.com", "https://www.square.com", "https://www.visa.com", "https://www.mastercard.com", "https://www.fidelity.com",
        "https://www.zillow.com", "https://www.trulia.com", "https://www.realtor.com", "https://www.apartments.com", "https://www.redfin.com",
        "https://www.booking.com", "https://www.expedia.com", "https://www.tripadvisor.com", "https://www.airbnb.com", "https://www.kayak.com"
    ]
    
    # Phishing URLs (malicious) - synthetic examples
    phishing_urls = [
        "http://www.g00gle-login.com", "https://youtube-security.net", "http://faceb0ok-verification.org", "https://twitter-update.com", "http://instagram-support.net",
        "https://wikipedia-account.org", "http://linkedin-service.com", "https://amaz0n-confirmation.net", "http://netflix-billing.com", "https://apple-alert.org",
        "http://login-microsoft.com", "https://secure-github.net", "http://verify-stackoverflow.org", "https://update-reddit.com", "http://support-yahoo.net",
        "https://account-bing.org", "http://service-office.com", "https://confirm-live.net", "http://billing-twitch.com", "https://alert-zoom.org",
        "http://www.sp0tify-login.com", "https://adobe-security.net", "http://w0rdpress-verification.org", "https://blogspot-update.com", "http://tumblr-support.net",
        "https://vime0-account.org", "http://pinterest-service.com", "https://imdb-confirmation.net", "http://qu0ra-billing.com", "https://craigslist-alert.org",
        "http://login-nytimes.com", "https://secure-cnn.net", "http://verify-bbc.org", "https://update-theguardian.com", "http://support-washingtonpost.net",
        "https://account-f0rbes.org", "http://service-wsj.com", "https://confirm-usatoday.net", "http://billing-reuters.com", "https://alert-bloomberg.org",
        "http://www.weather-login.com", "https://espn-security.net", "http://f0xnews-verification.org", "https://nbcnews-update.com", "http://abcnews-support.net",
        "https://cbsnews-account.org", "http://huffpost-service.com", "https://buzzfeed-confirmation.net", "http://vice-billing.com", "https://v0x-alert.org",
        "http://login-wired.com", "https://secure-theverge.net", "http://verify-techcrunch.org", "https://update-engadget.com", "http://support-arstechnica.net",
        "https://account-cnet.org", "http://service-gizmodo.com", "https://confirm-mashable.net", "http://billing-zdnet.com", "https://alert-pcworld.org",
        "http://www.ign-login.com", "https://tomsguide-security.net", "http://macrum0rs-verification.org", "https://9to5mac-update.com", "http://androidcentral-support.net",
        "https://ebay-account.org", "http://walmart-service.com", "https://etsy-confirmation.net", "http://target-billing.com", "https://bestbuy-alert.org",
        "http://login-homedepot.com", "https://secure-lowes.net", "http://verify-c0stco.org", "https://update-macys.com", "http://support-ikea.net",
        "https://account-chase.org", "http://service-wellsfargo.com", "https://confirm-bankofamerica.net", "http://billing-citi.com", "https://alert-capitalone.org",
        "http://www.usbank-login.com", "https://pnc-security.net", "http://disc0ver-verification.org", "https://americanexpress-update.com", "http://paypa1-support.net",
        "https://stripe-account.org", "http://square-service.com", "https://visa-confirmation.net", "http://mastercard-billing.com", "https://fidelity-alert.org",
        "http://login-zill0w.com", "https://secure-trulia.net", "http://verify-realtor.org", "https://update-apartments.com", "http://support-redfin.net",
        "https://account-booking.org", "http://service-expedia.com", "https://confirm-tripadvisor.net", "http://billing-airbnb.com", "https://alert-kayak.org"
    ]
    
    # Create labels: 0 for legitimate, 1 for phishing
    all_urls = legitimate_urls + phishing_urls
    labels = [0] * len(legitimate_urls) + [1] * len(phishing_urls)
    
    # Save to CSV for future use
    os.makedirs(os.path.dirname(dataset_path), exist_ok=True)
    df = pd.DataFrame({'url': all_urls, 'label': labels})
    df.to_csv(dataset_path, index=False)
    print(f"Saved synthetic dataset to {dataset_path}")
    
    return all_urls, labels

def add_feedback_to_dataset(url: str, is_phishing: bool):
    """
    Append or update a URL in the dataset CSV.
    """
    dataset_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'dataset.csv')
    
    if os.path.exists(dataset_path):
        df = pd.read_csv(dataset_path)
    else:
        urls, labels = load_or_create_dataset()
        df = pd.DataFrame({'url': urls, 'label': labels})
    
    # Check if URL already exists, if so update it, else append
    if url in df['url'].values:
        df.loc[df['url'] == url, 'label'] = int(is_phishing)
        print(f"Updated existing URL {url} as {'Phishing' if is_phishing else 'Legitimate'} in dataset.")
    else:
        new_row = pd.DataFrame({'url': [url], 'label': [int(is_phishing)]})
        df = pd.concat([df, new_row], ignore_index=True)
        print(f"Added new URL {url} as {'Phishing' if is_phishing else 'Legitimate'} to dataset.")
        
    df.to_csv(dataset_path, index=False)

def train_model():
    """
    Train a Random Forest model for phishing detection.
    """
    print("Loading dataset...")
    urls, labels = load_or_create_dataset()
    
    print(f"Dataset size: {len(urls)} URLs ({sum(labels)} phishing, {len(labels)-sum(labels)} legitimate)")
    
    print("Extracting features...")
    # Extract features for all URLs
    features_df = extract_features_batch(urls)
    
    print(f"Extracted {features_df.shape[1]} features")
    
    # Convert all features to numeric, coercing errors to NaN
    features_df = features_df.apply(pd.to_numeric, errors='coerce')
    
    # Handle any infinite or NaN values
    features_df = features_df.replace([np.inf, -np.inf], np.nan).fillna(0)
    
    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(
        features_df, labels, test_size=0.2, random_state=42, stratify=labels
    )
    
    print(f"Training set: {X_train.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    
    # Scale features (optional for Random Forest, but good practice)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Random Forest classifier
    print("Training Random Forest model...")
    rf_model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    rf_model.fit(X_train_scaled, y_train)
    
    # Make predictions
    y_pred = rf_model.predict(X_test_scaled)
    y_pred_proba = rf_model.predict_proba(X_test_scaled)[:, 1]  # Probability of phishing
    
    # Evaluate model
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nModel Accuracy: {accuracy:.4f}")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Phishing']))
    
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': features_df.columns,
        'importance': rf_model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\nTop 10 Most Important Features:")
    print(feature_importance.head(10))
    
    # Save model and scaler
    model_dir = os.path.join(os.path.dirname(__file__), 'models')
    os.makedirs(model_dir, exist_ok=True)
    
    model_path = os.path.join(model_dir, 'phishing_rf_model.pkl')
    scaler_path = os.path.join(model_dir, 'feature_scaler.pkl')
    feature_names_path = os.path.join(model_dir, 'feature_names.pkl')
    
    joblib.dump(rf_model, model_path)
    joblib.dump(scaler, scaler_path)
    joblib.dump(list(features_df.columns), feature_names_path)
    
    print(f"\nModel saved to: {model_path}")
    print(f"Scaler saved to: {scaler_path}")
    print(f"Feature names saved to: {feature_names_path}")
    
    return rf_model, scaler, list(features_df.columns)

if __name__ == "__main__":
    train_model()