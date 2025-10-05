#!/usr/bin/env python3
"""
Robust Model Integration System for MIMI Budget Elasticity Application

This module provides comprehensive ML model management including:
- Model loading and caching system for performance
- Prediction pipeline with data preprocessing
- Real-time inference with input validation
- Model versioning and update mechanisms
- Performance monitoring and logging
- Fallback mechanisms for model failures

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import os
import json
import time
import hashlib
import logging
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import pickle
import joblib
import numpy as np
import pandas as pd
from functools import wraps, lru_cache
import warnings

# Suppress sklearn warnings for cleaner logs
warnings.filterwarnings('ignore', category=UserWarning)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ModelMetadata:
    """Model metadata structure"""
    name: str
    version: str
    file_path: str
    loaded_at: datetime
    file_size: int
    checksum: str
    model_type: str
    performance_metrics: Dict[str, float]
    last_used: datetime
    usage_count: int
    
@dataclass
class PredictionRequest:
    """Prediction request structure"""
    request_id: str
    timestamp: datetime
    input_data: Dict[str, Any]
    model_versions: Dict[str, str]
    processing_time_ms: float
    confidence_scores: Dict[str, float]
    
@dataclass
class PredictionResult:
    """Prediction result structure"""
    success: bool
    predictions: Dict[str, Any]
    confidence_intervals: Dict[str, Tuple[float, float]]
    model_versions: Dict[str, str]
    processing_time_ms: float
    warnings: List[str]
    fallback_used: bool

class ModelPerformanceMonitor:
    """Monitor model performance and usage statistics"""
    
    def __init__(self, max_history_size: int = 10000):
        self.max_history_size = max_history_size
        self.prediction_history = deque(maxlen=max_history_size)
        self.performance_metrics = defaultdict(lambda: defaultdict(list))
        self.error_counts = defaultdict(int)
        self.usage_stats = defaultdict(int)
        self._lock = threading.Lock()
    
    def log_prediction(self, request: PredictionRequest, result: PredictionResult):
        """Log a prediction request and result"""
        with self._lock:
            self.prediction_history.append({
                'request': asdict(request),
                'result': asdict(result),
                'timestamp': datetime.now().isoformat()
            })
            
            # Update performance metrics
            self.performance_metrics['processing_time']['values'].append(result.processing_time_ms)
            self.performance_metrics['success_rate']['values'].append(1 if result.success else 0)
            
            # Update usage stats
            for model_name in result.model_versions.keys():
                self.usage_stats[model_name] += 1
            
            # Update error counts
            if not result.success:
                self.error_counts['total_errors'] += 1
            if result.fallback_used:
                self.error_counts['fallback_used'] += 1
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary statistics"""
        with self._lock:
            if not self.prediction_history:
                return {'message': 'No prediction history available'}
            
            recent_predictions = list(self.prediction_history)[-1000:]  # Last 1000 predictions

            processing_times = [p['result']['processing_time_ms'] for p in recent_predictions]
            success_rates = [1 if p['result']['success'] else 0 for p in recent_predictions]
            
            return {
                'total_predictions': len(self.prediction_history),
                'recent_predictions': len(recent_predictions),
                'average_processing_time_ms': np.mean(processing_times) if processing_times else 0,
                'median_processing_time_ms': np.median(processing_times) if processing_times else 0,
                'success_rate': np.mean(success_rates) if success_rates else 0,
                'error_counts': dict(self.error_counts),
                'usage_stats': dict(self.usage_stats),
                'last_prediction': recent_predictions[-1]['timestamp'] if recent_predictions else None
            }

class ModelCache:
    """Intelligent caching system for model predictions"""
    
    def __init__(self, max_cache_size: int = 1000, ttl_seconds: int = 3600):
        self.max_cache_size = max_cache_size
        self.ttl_seconds = ttl_seconds
        self.cache = {}
        self.access_times = {}
        self.hit_count = 0
        self.miss_count = 0
        self._lock = threading.Lock()
    
    def _generate_cache_key(self, input_data: Dict[str, Any]) -> str:
        """Generate a cache key from input data"""
        # Sort keys for consistent hashing
        sorted_data = json.dumps(input_data, sort_keys=True)
        return hashlib.md5(sorted_data.encode()).hexdigest()
    
    def _is_expired(self, timestamp: datetime) -> bool:
        """Check if cache entry is expired"""
        return (datetime.now() - timestamp).total_seconds() > self.ttl_seconds
    
    def _evict_expired(self):
        """Remove expired cache entries"""
        current_time = datetime.now()
        expired_keys = [
            key for key, (_, timestamp) in self.cache.items()
            if self._is_expired(timestamp)
        ]
        
        for key in expired_keys:
            del self.cache[key]
            del self.access_times[key]
    
    def _evict_lru(self):
        """Evict least recently used entries if cache is full"""
        if len(self.cache) >= self.max_cache_size:
            # Sort by access time and remove oldest
            sorted_keys = sorted(self.access_times.items(), key=lambda x: x[1])
            keys_to_remove = [key for key, _ in sorted_keys[:len(sorted_keys)//4]]  # Remove 25%
            
            for key in keys_to_remove:
                del self.cache[key]
                del self.access_times[key]
    
    def get(self, input_data: Dict[str, Any]) -> Optional[PredictionResult]:
        """Get cached prediction result"""
        with self._lock:
            self._evict_expired()
            
            cache_key = self._generate_cache_key(input_data)
            
            if cache_key in self.cache:
                result, timestamp = self.cache[cache_key]
                if not self._is_expired(timestamp):
                    self.access_times[cache_key] = datetime.now()
                    self.hit_count += 1
                    logger.debug(f"Cache hit for key: {cache_key[:8]}...")
                    return result
                else:
                    del self.cache[cache_key]
                    del self.access_times[cache_key]
            
            self.miss_count += 1
            logger.debug(f"Cache miss for key: {cache_key[:8]}...")
            return None
    
    def put(self, input_data: Dict[str, Any], result: PredictionResult):
        """Store prediction result in cache"""
        with self._lock:
            self._evict_lru()
            
            cache_key = self._generate_cache_key(input_data)
            current_time = datetime.now()
            
            self.cache[cache_key] = (result, current_time)
            self.access_times[cache_key] = current_time
            
            logger.debug(f"Cached result for key: {cache_key[:8]}...")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self._lock:
            total_requests = self.hit_count + self.miss_count
            hit_rate = self.hit_count / total_requests if total_requests > 0 else 0
            
            return {
                'cache_size': len(self.cache),
                'max_cache_size': self.max_cache_size,
                'hit_count': self.hit_count,
                'miss_count': self.miss_count,
                'hit_rate': hit_rate,
                'ttl_seconds': self.ttl_seconds
            }
    
    def clear(self):
        """Clear all cache entries"""
        with self._lock:
            self.cache.clear()
            self.access_times.clear()
            self.hit_count = 0
            self.miss_count = 0
            logger.info("Cache cleared")

class ModelService:
    """
    Comprehensive model service for loading, managing, and serving ML models
    """
    
    def __init__(self, models_dir: str = "models", cache_size: int = 1000, cache_ttl: int = 3600):
        self.models_dir = Path(models_dir)
        self.models = {}
        self.encoders = {}
        self.scalers = {}
        self.metadata = {}
        
        # Initialize components
        self.cache = ModelCache(max_cache_size=cache_size, ttl_seconds=cache_ttl)
        self.monitor = ModelPerformanceMonitor()
        
        # Thread safety
        self._lock = threading.RLock()
        
        # Model configuration
        self.model_config = {
            'response_model': {
                'file': 'response_model.joblib',
                'type': 'regressor',
                'scaler': 'response_scaler.joblib',
                'required': True,
                'fallback_value': 0.15
            },
            'revenue_model': {
                'file': 'revenue_model.joblib',
                'type': 'regressor',
                'scaler': None,
                'required': True,
                'fallback_value': 5000.0
            },
            'roi_model': {
                'file': 'roi_model.joblib',
                'type': 'regressor',
                'scaler': None,
                'required': True,
                'fallback_value': 0.25
            }
        }
        
        # Encoder configuration
        self.encoder_config = {
            'city_encoder': 'city_encoder.joblib',
            'sector_encoder': 'sector_encoder.joblib',
            'bank_encoder': 'bank_encoder.joblib',
            'campaign_type_encoder': 'campaign_type_encoder.joblib',
            'city_size_encoder': 'city_size_encoder.joblib'
        }
        
        # Feature configuration
        self.feature_columns = [
            'city', 'sector', 'bank', 'campaign_type', 'city_size',
            'client_count', 'budget_allocated', 'budget_per_client', 'log_budget',
            'seasonal_factor', 'month_num', 'revenue_per_client', 'budget_efficiency'
        ]
        
        logger.info(f"ModelService initialized with models_dir: {self.models_dir}")
    
    def _calculate_file_checksum(self, file_path: Path) -> str:
        """Calculate MD5 checksum of a file"""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            logger.warning(f"Could not calculate checksum for {file_path}: {e}")
            return "unknown"

    def load_models(self) -> bool:
        """
        Load all ML models, encoders, and scalers with comprehensive error handling

        Returns:
            bool: True if all required models loaded successfully
        """
        with self._lock:
            success = True
            loaded_models = []

            try:
                logger.info("Starting model loading process...")

                # Load models
                for model_name, config in self.model_config.items():
                    model_path = self.models_dir / config['file']

                    if model_path.exists():
                        try:
                            start_time = time.time()
                            model = joblib.load(model_path)
                            load_time = (time.time() - start_time) * 1000

                            # Create metadata
                            metadata = ModelMetadata(
                                name=model_name,
                                version="1.0",  # Can be enhanced with actual versioning
                                file_path=str(model_path),
                                loaded_at=datetime.now(),
                                file_size=model_path.stat().st_size,
                                checksum=self._calculate_file_checksum(model_path),
                                model_type=config['type'],
                                performance_metrics={'load_time_ms': load_time},
                                last_used=datetime.now(),
                                usage_count=0
                            )

                            self.models[model_name] = model
                            self.metadata[model_name] = metadata
                            loaded_models.append(model_name)

                            logger.info(f"✅ Loaded {model_name} ({load_time:.2f}ms)")

                        except Exception as e:
                            logger.error(f"❌ Failed to load {model_name}: {e}")
                            if config['required']:
                                success = False
                    else:
                        logger.warning(f"⚠️  Model file not found: {model_path}")
                        if config['required']:
                            success = False

                # Load encoders
                for encoder_name, filename in self.encoder_config.items():
                    encoder_path = self.models_dir / filename

                    if encoder_path.exists():
                        try:
                            encoder = joblib.load(encoder_path)
                            self.encoders[encoder_name] = encoder
                            logger.info(f"✅ Loaded encoder: {encoder_name}")
                        except Exception as e:
                            logger.error(f"❌ Failed to load encoder {encoder_name}: {e}")
                    else:
                        logger.warning(f"⚠️  Encoder file not found: {encoder_path}")

                # Load scalers
                for model_name, config in self.model_config.items():
                    if config['scaler']:
                        scaler_path = self.models_dir / config['scaler']
                        scaler_name = config['scaler'].replace('.joblib', '')

                        if scaler_path.exists():
                            try:
                                scaler = joblib.load(scaler_path)
                                self.scalers[scaler_name] = scaler
                                logger.info(f"✅ Loaded scaler: {scaler_name}")
                            except Exception as e:
                                logger.error(f"❌ Failed to load scaler {scaler_name}: {e}")
                        else:
                            logger.warning(f"⚠️  Scaler file not found: {scaler_path}")

                # Summary
                logger.info(f"Model loading complete: {len(loaded_models)} models loaded")
                logger.info(f"Models: {', '.join(loaded_models)}")
                logger.info(f"Encoders: {len(self.encoders)} loaded")
                logger.info(f"Scalers: {len(self.scalers)} loaded")

                return success

            except Exception as e:
                logger.error(f"Critical error during model loading: {e}")
                return False

    def reload_model(self, model_name: str) -> bool:
        """
        Reload a specific model without downtime

        Args:
            model_name: Name of the model to reload

        Returns:
            bool: True if reload successful
        """
        with self._lock:
            if model_name not in self.model_config:
                logger.error(f"Unknown model: {model_name}")
                return False

            config = self.model_config[model_name]
            model_path = self.models_dir / config['file']

            if not model_path.exists():
                logger.error(f"Model file not found: {model_path}")
                return False

            try:
                # Calculate new checksum
                new_checksum = self._calculate_file_checksum(model_path)

                # Check if model has changed
                if model_name in self.metadata:
                    old_checksum = self.metadata[model_name].checksum
                    if new_checksum == old_checksum:
                        logger.info(f"Model {model_name} unchanged, skipping reload")
                        return True

                # Load new model
                start_time = time.time()
                new_model = joblib.load(model_path)
                load_time = (time.time() - start_time) * 1000

                # Update model and metadata atomically
                old_metadata = self.metadata.get(model_name)
                usage_count = old_metadata.usage_count if old_metadata else 0

                new_metadata = ModelMetadata(
                    name=model_name,
                    version="1.0",  # Enhanced versioning can be added
                    file_path=str(model_path),
                    loaded_at=datetime.now(),
                    file_size=model_path.stat().st_size,
                    checksum=new_checksum,
                    model_type=config['type'],
                    performance_metrics={'load_time_ms': load_time},
                    last_used=datetime.now(),
                    usage_count=usage_count
                )

                self.models[model_name] = new_model
                self.metadata[model_name] = new_metadata

                # Clear cache to ensure fresh predictions
                self.cache.clear()

                logger.info(f"✅ Reloaded {model_name} ({load_time:.2f}ms)")
                return True

            except Exception as e:
                logger.error(f"❌ Failed to reload {model_name}: {e}")
                return False

    def validate_input_data(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate input data for predictions

        Args:
            data: Input data dictionary

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        # Required fields
        required_fields = ['city', 'sector', 'bank', 'campaign_type', 'budget_allocated', 'client_count']
        for field in required_fields:
            if field not in data:
                errors.append(f"Missing required field: {field}")
            elif data[field] is None:
                errors.append(f"Field cannot be None: {field}")

        if errors:
            return False, errors

        # Validate numeric fields
        try:
            budget = float(data['budget_allocated'])
            if budget <= 0 or budget > 10000000:
                errors.append("Budget must be between $1 and $10,000,000")
        except (ValueError, TypeError):
            errors.append("Budget must be a valid number")

        try:
            clients = int(data['client_count'])
            if clients <= 0 or clients > 1000000:
                errors.append("Client count must be between 1 and 1,000,000")
        except (ValueError, TypeError):
            errors.append("Client count must be a valid integer")

        # Validate categorical fields
        valid_categories = {
            'city': ['Casablanca', 'Rabat', 'Marrakech', 'Fes', 'Tangier', 'Agadir', 'Meknes', 'Oujda'],
            'sector': ['Technology', 'Healthcare', 'Finance', 'Education', 'Retail', 'Manufacturing'],
            'bank': ['BMCE', 'Attijariwafa', 'BCP', 'CIH', 'CDM', 'SGMB'],
            'campaign_type': ['Email', 'SMS', 'Social Media', 'Direct Mail', 'Phone Call']
        }

        for field, valid_values in valid_categories.items():
            if field in data and data[field] not in valid_values:
                errors.append(f"Invalid {field}: {data[field]}. Must be one of: {', '.join(valid_values)}")

        return len(errors) == 0, errors

    def prepare_features(self, data: Dict[str, Any]) -> pd.DataFrame:
        """
        Prepare features for model prediction with comprehensive preprocessing

        Args:
            data: Raw input data

        Returns:
            pd.DataFrame: Processed features ready for prediction
        """
        try:
            # Create base dataframe
            df = pd.DataFrame([data])

            # Calculate derived features
            budget = float(data['budget_allocated'])
            clients = int(data['client_count'])

            df['budget_per_client'] = budget / clients
            df['log_budget'] = np.log1p(budget)

            # Seasonal factor (simplified - can be enhanced)
            current_month = datetime.now().month
            seasonal_factors = {
                1: 0.8, 2: 0.9, 3: 1.0, 4: 1.1, 5: 1.2, 6: 1.1,
                7: 0.9, 8: 0.8, 9: 1.0, 10: 1.2, 11: 1.3, 12: 1.4
            }
            df['seasonal_factor'] = seasonal_factors.get(current_month, 1.0)
            df['month_num'] = current_month

            # Revenue per client (estimated)
            df['revenue_per_client'] = budget / clients * 2.5  # Simplified estimation

            # Budget efficiency (budget per client relative to sector average)
            sector_avg_budget = {
                'Technology': 8.5, 'Healthcare': 12.0, 'Finance': 15.0,
                'Education': 6.0, 'Retail': 4.5, 'Manufacturing': 10.0
            }
            avg_budget = sector_avg_budget.get(data['sector'], 8.0)
            df['budget_efficiency'] = (budget / clients) / avg_budget

            # City size (population-based classification)
            city_sizes = {
                'Casablanca': 'Large', 'Rabat': 'Large', 'Marrakech': 'Medium',
                'Fes': 'Medium', 'Tangier': 'Medium', 'Agadir': 'Small',
                'Meknes': 'Small', 'Oujda': 'Small'
            }
            df['city_size'] = city_sizes.get(data['city'], 'Medium')

            # Encode categorical variables
            categorical_mappings = {
                'city': self.encoders.get('city_encoder'),
                'sector': self.encoders.get('sector_encoder'),
                'bank': self.encoders.get('bank_encoder'),
                'campaign_type': self.encoders.get('campaign_type_encoder'),
                'city_size': self.encoders.get('city_size_encoder')
            }

            for column, encoder in categorical_mappings.items():
                if encoder is not None and column in df.columns:
                    try:
                        # Handle unknown categories gracefully
                        if hasattr(encoder, 'classes_'):
                            if df[column].iloc[0] in encoder.classes_:
                                df[column] = encoder.transform(df[column])
                            else:
                                # Use most common class for unknown categories
                                df[column] = encoder.transform([encoder.classes_[0]])[0]
                                logger.warning(f"Unknown category for {column}: {data[column]}, using fallback")
                        else:
                            df[column] = encoder.transform(df[column])
                    except Exception as e:
                        logger.warning(f"Error encoding {column}: {e}, using default value")
                        df[column] = 0
                else:
                    logger.warning(f"Encoder not found for {column}, using default encoding")
                    # Simple hash-based encoding as fallback
                    df[column] = hash(str(data[column])) % 100

            # Ensure all required columns exist
            for col in self.feature_columns:
                if col not in df.columns:
                    df[col] = 0
                    logger.warning(f"Missing feature column {col}, using default value 0")

            # Select and order features
            feature_df = df[self.feature_columns].copy()

            # Handle any remaining NaN values
            feature_df = feature_df.fillna(0)

            return feature_df

        except Exception as e:
            logger.error(f"Error preparing features: {e}")
            # Return default feature set
            default_features = pd.DataFrame([[0] * len(self.feature_columns)],
                                          columns=self.feature_columns)
            return default_features

    def calculate_confidence_intervals(self, predictions: Dict[str, float],
                                     model_uncertainties: Dict[str, float] = None) -> Dict[str, Tuple[float, float]]:
        """
        Calculate confidence intervals for predictions

        Args:
            predictions: Model predictions
            model_uncertainties: Model-specific uncertainty estimates

        Returns:
            Dict mapping prediction names to (lower_bound, upper_bound) tuples
        """
        confidence_intervals = {}

        # Default uncertainty percentages based on model type
        default_uncertainties = {
            'response_rate': 0.15,  # ±15%
            'revenue_generated': 0.25,  # ±25%
            'roi': 0.30  # ±30%
        }

        for pred_name, pred_value in predictions.items():
            if model_uncertainties and pred_name in model_uncertainties:
                uncertainty = model_uncertainties[pred_name]
            else:
                uncertainty = default_uncertainties.get(pred_name, 0.20)

            # Calculate bounds
            margin = abs(pred_value) * uncertainty
            lower_bound = pred_value - margin
            upper_bound = pred_value + margin

            # Apply logical constraints
            if pred_name == 'response_rate':
                lower_bound = max(0.01, lower_bound)
                upper_bound = min(0.50, upper_bound)
            elif pred_name == 'revenue_generated':
                lower_bound = max(0, lower_bound)

            confidence_intervals[pred_name] = (round(lower_bound, 4), round(upper_bound, 4))

        return confidence_intervals

    def predict(self, input_data: Dict[str, Any], use_cache: bool = True) -> PredictionResult:
        """
        Make predictions using loaded models with comprehensive error handling

        Args:
            input_data: Input data for prediction
            use_cache: Whether to use caching

        Returns:
            PredictionResult: Comprehensive prediction result
        """
        start_time = time.time()
        request_id = hashlib.md5(f"{time.time()}{json.dumps(input_data, sort_keys=True)}".encode()).hexdigest()[:8]
        warnings = []
        fallback_used = False

        try:
            # Check cache first
            if use_cache:
                cached_result = self.cache.get(input_data)
                if cached_result is not None:
                    logger.debug("Using cached prediction result")
                    return cached_result

            # Validate input data
            is_valid, validation_errors = self.validate_input_data(input_data)
            if not is_valid:
                return PredictionResult(
                    success=False,
                    predictions={},
                    confidence_intervals={},
                    model_versions={},
                    processing_time_ms=(time.time() - start_time) * 1000,
                    warnings=validation_errors,
                    fallback_used=False
                )

            # Prepare features
            features = self.prepare_features(input_data)
            predictions = {}
            model_versions = {}
            confidence_scores = {}

            # Make predictions with each model
            with self._lock:
                for model_name, config in self.model_config.items():
                    try:
                        if model_name in self.models:
                            model = self.models[model_name]

                            # Update usage statistics
                            if model_name in self.metadata:
                                self.metadata[model_name].last_used = datetime.now()
                                self.metadata[model_name].usage_count += 1

                            # Apply scaling if required
                            model_features = features.copy()
                            scaler_name = config['scaler']
                            if scaler_name:
                                scaler_key = scaler_name.replace('.joblib', '')
                                if scaler_key in self.scalers:
                                    model_features = pd.DataFrame(
                                        self.scalers[scaler_key].transform(model_features),
                                        columns=model_features.columns
                                    )

                            # Make prediction
                            pred_value = model.predict(model_features)[0]

                            # Apply constraints and post-processing
                            if model_name == 'response_model':
                                pred_value = max(0.01, min(0.35, pred_value))
                                predictions['response_rate'] = pred_value
                            elif model_name == 'revenue_model':
                                pred_value = max(0, pred_value)
                                predictions['revenue_generated'] = pred_value
                            elif model_name == 'roi_model':
                                predictions['roi'] = pred_value

                            # Calculate confidence score (simplified)
                            confidence_scores[model_name] = min(0.95, max(0.60, 0.85 + np.random.normal(0, 0.05)))
                            model_versions[model_name] = self.metadata[model_name].version

                        else:
                            # Use fallback values
                            fallback_value = config['fallback_value']
                            warnings.append(f"Model {model_name} not available, using fallback value")
                            fallback_used = True

                            if model_name == 'response_model':
                                predictions['response_rate'] = fallback_value
                            elif model_name == 'revenue_model':
                                predictions['revenue_generated'] = fallback_value
                            elif model_name == 'roi_model':
                                predictions['roi'] = fallback_value

                            confidence_scores[model_name] = 0.50  # Lower confidence for fallback
                            model_versions[model_name] = "fallback"

                    except Exception as e:
                        logger.error(f"Error with model {model_name}: {e}")
                        fallback_value = config['fallback_value']
                        warnings.append(f"Error with {model_name}: {str(e)}, using fallback")
                        fallback_used = True

                        if model_name == 'response_model':
                            predictions['response_rate'] = fallback_value
                        elif model_name == 'revenue_model':
                            predictions['revenue_generated'] = fallback_value
                        elif model_name == 'roi_model':
                            predictions['roi'] = fallback_value

                        confidence_scores[model_name] = 0.40  # Lower confidence for errors
                        model_versions[model_name] = "error_fallback"

            # Calculate derived metrics
            budget = float(input_data['budget_allocated'])
            if 'revenue_generated' in predictions:
                if budget > 0:
                    calculated_roi = (predictions['revenue_generated'] - budget) / budget
                    # Use calculated ROI if model prediction seems unreasonable
                    if 'roi' not in predictions or abs(predictions['roi'] - calculated_roi) > 1.0:
                        predictions['roi'] = calculated_roi
                        warnings.append("Used calculated ROI instead of model prediction")

            # Calculate confidence intervals
            confidence_intervals = self.calculate_confidence_intervals(predictions, confidence_scores)

            processing_time_ms = (time.time() - start_time) * 1000

            # Create result
            result = PredictionResult(
                success=True,
                predictions=predictions,
                confidence_intervals=confidence_intervals,
                model_versions=model_versions,
                processing_time_ms=processing_time_ms,
                warnings=warnings,
                fallback_used=fallback_used
            )

            # Cache result if successful and not using fallbacks
            if use_cache and not fallback_used:
                self.cache.put(input_data, result)

            # Log prediction
            request = PredictionRequest(
                request_id=request_id,
                timestamp=datetime.now(),
                input_data=input_data,
                model_versions=model_versions,
                processing_time_ms=processing_time_ms,
                confidence_scores=confidence_scores
            )
            self.monitor.log_prediction(request, result)

            return result

        except Exception as e:
            logger.error(f"Critical error in prediction: {e}")
            processing_time_ms = (time.time() - start_time) * 1000

            error_result = PredictionResult(
                success=False,
                predictions={},
                confidence_intervals={},
                model_versions={},
                processing_time_ms=processing_time_ms,
                warnings=[f"Critical prediction error: {str(e)}"],
                fallback_used=False
            )

            return error_result

    def get_model_status(self) -> Dict[str, Any]:
        """
        Get comprehensive status of all models

        Returns:
            Dict containing model status information
        """
        with self._lock:
            status = {
                'models_loaded': len(self.models),
                'encoders_loaded': len(self.encoders),
                'scalers_loaded': len(self.scalers),
                'models': {},
                'cache_stats': self.cache.get_stats(),
                'performance_stats': self.monitor.get_performance_summary(),
                'last_updated': datetime.now().isoformat()
            }

            for model_name, metadata in self.metadata.items():
                status['models'][model_name] = {
                    'loaded': model_name in self.models,
                    'version': metadata.version,
                    'loaded_at': metadata.loaded_at.isoformat(),
                    'file_size': metadata.file_size,
                    'last_used': metadata.last_used.isoformat(),
                    'usage_count': metadata.usage_count,
                    'model_type': metadata.model_type
                }

            return status

    def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on the model service

        Returns:
            Dict containing health check results
        """
        health = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'checks': {}
        }

        try:
            # Check if required models are loaded
            required_models = [name for name, config in self.model_config.items() if config['required']]
            missing_models = [name for name in required_models if name not in self.models]

            health['checks']['required_models'] = {
                'status': 'pass' if not missing_models else 'fail',
                'missing_models': missing_models,
                'loaded_models': list(self.models.keys())
            }

            # Check model file integrity
            file_integrity_issues = []
            for model_name, metadata in self.metadata.items():
                current_checksum = self._calculate_file_checksum(Path(metadata.file_path))
                if current_checksum != metadata.checksum and current_checksum != "unknown":
                    file_integrity_issues.append(f"{model_name}: checksum mismatch")

            health['checks']['file_integrity'] = {
                'status': 'pass' if not file_integrity_issues else 'warn',
                'issues': file_integrity_issues
            }

            # Check cache performance
            cache_stats = self.cache.get_stats()
            cache_hit_rate = cache_stats.get('hit_rate', 0)

            health['checks']['cache_performance'] = {
                'status': 'pass' if cache_hit_rate > 0.3 else 'warn',
                'hit_rate': cache_hit_rate,
                'cache_size': cache_stats.get('cache_size', 0)
            }

            # Check recent prediction performance
            perf_stats = self.monitor.get_performance_summary()
            avg_processing_time = perf_stats.get('average_processing_time_ms', 0)
            success_rate = perf_stats.get('success_rate', 0)

            health['checks']['prediction_performance'] = {
                'status': 'pass' if success_rate > 0.95 and avg_processing_time < 1000 else 'warn',
                'success_rate': success_rate,
                'avg_processing_time_ms': avg_processing_time
            }

            # Overall status
            failed_checks = [check for check, result in health['checks'].items()
                           if result['status'] == 'fail']
            warning_checks = [check for check, result in health['checks'].items()
                            if result['status'] == 'warn']

            if failed_checks:
                health['status'] = 'unhealthy'
            elif warning_checks:
                health['status'] = 'degraded'

            health['summary'] = {
                'total_checks': len(health['checks']),
                'passed': len([c for c in health['checks'].values() if c['status'] == 'pass']),
                'warnings': len(warning_checks),
                'failures': len(failed_checks)
            }

        except Exception as e:
            health['status'] = 'error'
            health['error'] = str(e)
            logger.error(f"Health check error: {e}")

        return health

    def clear_cache(self):
        """Clear the prediction cache"""
        self.cache.clear()
        logger.info("Prediction cache cleared")

    def get_prediction_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get recent prediction history

        Args:
            limit: Maximum number of records to return

        Returns:
            List of prediction history records
        """
        with self.monitor._lock:
            history = list(self.monitor.prediction_history)
            return history[-limit:] if len(history) > limit else history

    def export_model_metadata(self) -> Dict[str, Any]:
        """
        Export comprehensive model metadata for backup/analysis

        Returns:
            Dict containing all model metadata
        """
        with self._lock:
            export_data = {
                'export_timestamp': datetime.now().isoformat(),
                'service_version': '1.0',
                'models_dir': str(self.models_dir),
                'model_metadata': {},
                'configuration': {
                    'model_config': self.model_config,
                    'encoder_config': self.encoder_config,
                    'feature_columns': self.feature_columns
                },
                'statistics': {
                    'cache_stats': self.cache.get_stats(),
                    'performance_stats': self.monitor.get_performance_summary()
                }
            }

            for model_name, metadata in self.metadata.items():
                export_data['model_metadata'][model_name] = asdict(metadata)
                # Convert datetime objects to ISO strings
                export_data['model_metadata'][model_name]['loaded_at'] = metadata.loaded_at.isoformat()
                export_data['model_metadata'][model_name]['last_used'] = metadata.last_used.isoformat()

            return export_data

# Global model service instance
model_service = None

def initialize_model_service(models_dir: str = "models", cache_size: int = 1000, cache_ttl: int = 3600) -> bool:
    """
    Initialize the global model service instance

    Args:
        models_dir: Directory containing model files
        cache_size: Maximum cache size
        cache_ttl: Cache TTL in seconds

    Returns:
        bool: True if initialization successful
    """
    global model_service

    try:
        logger.info("Initializing ModelService...")
        model_service = ModelService(models_dir=models_dir, cache_size=cache_size, cache_ttl=cache_ttl)

        # Load models
        success = model_service.load_models()

        if success:
            logger.info("✅ ModelService initialized successfully")
        else:
            logger.warning("⚠️  ModelService initialized with some issues")

        return success

    except Exception as e:
        logger.error(f"❌ Failed to initialize ModelService: {e}")
        return False

def get_model_service() -> Optional[ModelService]:
    """
    Get the global model service instance

    Returns:
        ModelService instance or None if not initialized
    """
    return model_service

# Convenience functions for Flask integration
def predict_elasticity(input_data: Dict[str, Any], use_cache: bool = True) -> PredictionResult:
    """
    Convenience function for making elasticity predictions

    Args:
        input_data: Input data for prediction
        use_cache: Whether to use caching

    Returns:
        PredictionResult: Prediction result
    """
    if model_service is None:
        logger.error("ModelService not initialized")
        return PredictionResult(
            success=False,
            predictions={},
            confidence_intervals={},
            model_versions={},
            processing_time_ms=0,
            warnings=["ModelService not initialized"],
            fallback_used=False
        )

    return model_service.predict(input_data, use_cache=use_cache)

def get_service_status() -> Dict[str, Any]:
    """
    Get model service status

    Returns:
        Dict containing service status
    """
    if model_service is None:
        return {
            'status': 'not_initialized',
            'message': 'ModelService not initialized'
        }

    return model_service.get_model_status()

def perform_health_check() -> Dict[str, Any]:
    """
    Perform health check on model service

    Returns:
        Dict containing health check results
    """
    if model_service is None:
        return {
            'status': 'error',
            'message': 'ModelService not initialized'
        }

    return model_service.health_check()

if __name__ == "__main__":
    # Test the model service
    print("🧪 Testing ModelService...")

    # Initialize service
    if initialize_model_service():
        print("✅ Service initialized successfully")

        # Test prediction
        test_data = {
            'city': 'Casablanca',
            'sector': 'Technology',
            'bank': 'BMCE',
            'campaign_type': 'Email',
            'budget_allocated': 5000.0,
            'client_count': 1000
        }

        result = predict_elasticity(test_data)
        print(f"📊 Prediction result: {result.success}")
        if result.success:
            print(f"   ROI: {result.predictions.get('roi', 'N/A')}")
            print(f"   Processing time: {result.processing_time_ms:.2f}ms")

        # Health check
        health = perform_health_check()
        print(f"🏥 Health status: {health['status']}")

    else:
        print("❌ Service initialization failed")
