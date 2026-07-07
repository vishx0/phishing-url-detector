import time
import logging
from typing import Dict, Any
from collections import defaultdict
import threading
from datetime import datetime, timedelta

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("phishing_detector.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class MetricsCollector:
    """Collect and store metrics for the phishing detector"""
    
    def __init__(self):
        self.prediction_counts = defaultdict(int)
        self.prediction_times = []
        self.error_counts = defaultdict(int)
        self.last_reset = datetime.now()
        self._lock = threading.Lock()
    
    def record_prediction(self, url: str, is_phishing: bool, probability: float, 
                         processing_time: float):
        """Record a prediction metric"""
        with self._lock:
            self.prediction_counts['total'] += 1
            if is_phishing:
                self.prediction_counts['phishing'] += 1
            else:
                self.prediction_counts['legitimate'] += 1
            
            # Keep only last 1000 processing times
            self.prediction_times.append(processing_time)
            if len(self.prediction_times) > 1000:
                self.prediction_times = self.prediction_times[-1000:]
            
            logger.info(f"Prediction made: URL={url[:50]}..., "
                       f"Phishing={is_phishing}, Probability={probability:.3f}, "
                       f"Time={processing_time:.3f}s")
    
    def record_error(self, error_type: str, error_message: str):
        """Record an error metric"""
        with self._lock:
            self.error_counts[error_type] += 1
            logger.error(f"Error recorded: {error_type} - {error_message}")
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics"""
        with self._lock:
            total_predictions = self.prediction_counts['total']
            avg_processing_time = (
                sum(self.prediction_times) / len(self.prediction_times)
                if self.prediction_times else 0
            )
            
            return {
                'total_predictions': total_predictions,
                'phishing_predictions': self.prediction_counts['phishing'],
                'legitimate_predictions': self.prediction_counts['legitimate'],
                'phishing_ratio': (
                    self.prediction_counts['phishing'] / total_predictions
                    if total_predictions > 0 else 0
                ),
                'avg_processing_time_seconds': avg_processing_time,
                'error_counts': dict(self.error_counts),
                'timestamp': datetime.now().isoformat()
            }
    
    def reset_metrics(self):
        """Reset all metrics"""
        with self._lock:
            self.prediction_counts.clear()
            self.prediction_times.clear()
            self.error_counts.clear()
            self.last_reset = datetime.now()
            logger.info("Metrics reset")

# Global metrics collector instance
metrics_collector = MetricsCollector()

def log_prediction(url: str, is_phishing: bool, probability: float, 
                  processing_time: float):
    """Convenience function to log a prediction"""
    metrics_collector.record_prediction(url, is_phishing, probability, processing_time)

def log_error(error_type: str, error_message: str):
    """Convenience function to log an error"""
    metrics_collector.record_error(error_type, error_message)

def get_current_metrics() -> Dict[str, Any]:
    """Get current metrics"""
    return metrics_collector.get_metrics()

if __name__ == "__main__":
    # Test the metrics collector
    log_prediction("http://example.com", False, 0.1, 0.05)
    log_prediction("http://phishing-site.com", True, 0.9, 0.07)
    log_error("API_ERROR", "Failed to connect to prediction service")
    
    metrics = get_current_metrics()
    print("Current metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value}")