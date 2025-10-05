#!/usr/bin/env python3
"""
Response Compression System for Budget Elasticity Performance Optimization

This module provides comprehensive response compression including:
- Gzip compression for API responses
- JSON minification and optimization
- Content-type aware compression
- Compression ratio monitoring
- Adaptive compression based on content size

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import logging
import gzip
import json
import zlib
import brotli
from typing import Any, Dict, Optional, Union, Tuple, List
from dataclasses import dataclass
import time
from io import BytesIO

logger = logging.getLogger(__name__)

# Try to import brotli, fallback gracefully if not available
try:
    import brotli
    BROTLI_AVAILABLE = True
except ImportError:
    BROTLI_AVAILABLE = False
    logger.warning("Brotli compression not available, using gzip only")


@dataclass
class CompressionStats:
    """Compression statistics tracking"""
    total_requests: int = 0
    compressed_requests: int = 0
    total_original_size: int = 0
    total_compressed_size: int = 0
    total_compression_time: float = 0.0
    
    @property
    def compression_ratio(self) -> float:
        """Calculate overall compression ratio"""
        if self.total_original_size == 0:
            return 0.0
        return (1 - self.total_compressed_size / self.total_original_size) * 100
    
    @property
    def average_compression_time(self) -> float:
        """Calculate average compression time"""
        if self.compressed_requests == 0:
            return 0.0
        return self.total_compression_time / self.compressed_requests


class ResponseCompressor:
    """
    Advanced response compression system with multiple algorithms
    """
    
    def __init__(self, threshold: int = 1024, level: int = 6, 
                 enable_brotli: bool = True, enable_json_minification: bool = True):
        """
        Initialize response compressor
        
        Args:
            threshold: Minimum size in bytes to compress
            level: Compression level (1-9 for gzip, 0-11 for brotli)
            enable_brotli: Enable Brotli compression if available
            enable_json_minification: Enable JSON minification
        """
        self.threshold = threshold
        self.compression_level = level
        self.enable_brotli = enable_brotli and BROTLI_AVAILABLE
        self.enable_json_minification = enable_json_minification
        
        # Statistics
        self.stats = CompressionStats()
        
        # Supported content types for compression
        self.compressible_types = {
            'application/json',
            'application/javascript',
            'text/html',
            'text/css',
            'text/plain',
            'text/xml',
            'application/xml',
            'application/xhtml+xml',
            'image/svg+xml'
        }
        
        logger.info(f"ResponseCompressor initialized (threshold={threshold}, level={level}, brotli={self.enable_brotli})")
    
    def compress(self, data: Any, content_type: str = 'application/json', 
                encoding: str = 'utf-8') -> Tuple[bytes, str, Dict[str, Any]]:
        """
        Compress response data
        
        Args:
            data: Data to compress
            content_type: Content type of the data
            encoding: Text encoding
            
        Returns:
            Tuple of (compressed_data, compression_method, compression_info)
        """
        start_time = time.time()
        self.stats.total_requests += 1
        
        try:
            # Convert data to bytes
            if isinstance(data, dict) or isinstance(data, list):
                if self.enable_json_minification and content_type == 'application/json':
                    # Minify JSON
                    json_str = json.dumps(data, separators=(',', ':'), ensure_ascii=False)
                    data_bytes = json_str.encode(encoding)
                else:
                    data_bytes = json.dumps(data, indent=None).encode(encoding)
            elif isinstance(data, str):
                data_bytes = data.encode(encoding)
            elif isinstance(data, bytes):
                data_bytes = data
            else:
                data_bytes = str(data).encode(encoding)
            
            original_size = len(data_bytes)
            self.stats.total_original_size += original_size
            
            # Check if compression is worthwhile
            if original_size < self.threshold or not self._is_compressible(content_type):
                return data_bytes, 'none', {
                    'original_size': original_size,
                    'compressed_size': original_size,
                    'compression_ratio': 0.0,
                    'compression_time': 0.0
                }
            
            # Choose compression method
            compression_method, compressed_data = self._compress_data(data_bytes)
            
            compressed_size = len(compressed_data)
            compression_time = time.time() - start_time
            compression_ratio = (1 - compressed_size / original_size) * 100
            
            # Update statistics
            self.stats.compressed_requests += 1
            self.stats.total_compressed_size += compressed_size
            self.stats.total_compression_time += compression_time
            
            compression_info = {
                'original_size': original_size,
                'compressed_size': compressed_size,
                'compression_ratio': compression_ratio,
                'compression_time': compression_time,
                'method': compression_method
            }
            
            logger.debug(f"Compressed {original_size} bytes to {compressed_size} bytes "
                        f"({compression_ratio:.1f}% reduction) using {compression_method}")
            
            return compressed_data, compression_method, compression_info
            
        except Exception as e:
            logger.error(f"Compression error: {e}")
            # Return original data on error
            if isinstance(data, bytes):
                return data, 'none', {'error': str(e)}
            else:
                return str(data).encode(encoding), 'none', {'error': str(e)}
    
    def compress_json(self, data: Union[Dict, List], minify: bool = True) -> Tuple[bytes, Dict[str, Any]]:
        """
        Compress JSON data specifically
        
        Args:
            data: JSON serializable data
            minify: Whether to minify JSON
            
        Returns:
            Tuple of (compressed_data, compression_info)
        """
        compressed_data, method, info = self.compress(
            data, 
            content_type='application/json'
        )
        return compressed_data, info
    
    def compress_html(self, html: str) -> Tuple[bytes, Dict[str, Any]]:
        """
        Compress HTML content
        
        Args:
            html: HTML string
            
        Returns:
            Tuple of (compressed_data, compression_info)
        """
        # Basic HTML minification
        if self.enable_json_minification:
            html = self._minify_html(html)
        
        compressed_data, method, info = self.compress(
            html, 
            content_type='text/html'
        )
        return compressed_data, info
    
    def decompress(self, data: bytes, method: str) -> bytes:
        """
        Decompress data
        
        Args:
            data: Compressed data
            method: Compression method used
            
        Returns:
            Decompressed data
        """
        try:
            if method == 'gzip':
                return gzip.decompress(data)
            elif method == 'brotli' and BROTLI_AVAILABLE:
                return brotli.decompress(data)
            elif method == 'deflate':
                return zlib.decompress(data)
            else:
                return data
                
        except Exception as e:
            logger.error(f"Decompression error: {e}")
            return data
    
    def get_stats(self) -> Dict[str, Any]:
        """Get compression statistics"""
        return {
            'total_requests': self.stats.total_requests,
            'compressed_requests': self.stats.compressed_requests,
            'compression_rate': (self.stats.compressed_requests / max(self.stats.total_requests, 1)) * 100,
            'total_original_size': self.stats.total_original_size,
            'total_compressed_size': self.stats.total_compressed_size,
            'overall_compression_ratio': self.stats.compression_ratio,
            'average_compression_time': self.stats.average_compression_time,
            'bytes_saved': self.stats.total_original_size - self.stats.total_compressed_size,
            'threshold': self.threshold,
            'compression_level': self.compression_level,
            'brotli_enabled': self.enable_brotli,
            'json_minification_enabled': self.enable_json_minification
        }
    
    def reset_stats(self):
        """Reset compression statistics"""
        self.stats = CompressionStats()
        logger.info("Compression statistics reset")
    
    def _compress_data(self, data: bytes) -> Tuple[str, bytes]:
        """
        Compress data using the best available method
        
        Args:
            data: Data to compress
            
        Returns:
            Tuple of (method_name, compressed_data)
        """
        best_method = 'gzip'
        best_compressed = gzip.compress(data, compresslevel=self.compression_level)
        best_size = len(best_compressed)
        
        # Try Brotli if available (usually better compression)
        if self.enable_brotli:
            try:
                brotli_compressed = brotli.compress(
                    data, 
                    quality=min(self.compression_level, 11)
                )
                brotli_size = len(brotli_compressed)
                
                if brotli_size < best_size:
                    best_method = 'brotli'
                    best_compressed = brotli_compressed
                    best_size = brotli_size
                    
            except Exception as e:
                logger.warning(f"Brotli compression failed: {e}")
        
        # Try deflate as fallback
        try:
            deflate_compressed = zlib.compress(data, level=self.compression_level)
            deflate_size = len(deflate_compressed)
            
            if deflate_size < best_size:
                best_method = 'deflate'
                best_compressed = deflate_compressed
                
        except Exception as e:
            logger.warning(f"Deflate compression failed: {e}")
        
        return best_method, best_compressed
    
    def _is_compressible(self, content_type: str) -> bool:
        """Check if content type is compressible"""
        # Remove charset and other parameters
        base_type = content_type.split(';')[0].strip().lower()
        return base_type in self.compressible_types
    
    def _minify_html(self, html: str) -> str:
        """Basic HTML minification"""
        try:
            # Remove extra whitespace between tags
            import re
            
            # Remove comments
            html = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)
            
            # Remove extra whitespace
            html = re.sub(r'\s+', ' ', html)
            
            # Remove whitespace around tags
            html = re.sub(r'>\s+<', '><', html)
            
            # Remove leading/trailing whitespace
            html = html.strip()
            
            return html
            
        except Exception as e:
            logger.warning(f"HTML minification failed: {e}")
            return html


class CompressionMiddleware:
    """
    Flask middleware for automatic response compression
    """
    
    def __init__(self, app=None, compressor: Optional[ResponseCompressor] = None):
        """
        Initialize compression middleware
        
        Args:
            app: Flask application
            compressor: ResponseCompressor instance
        """
        self.compressor = compressor or ResponseCompressor()
        
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize with Flask app"""
        app.after_request(self.compress_response)
        
        # Add compression stats endpoint
        @app.route('/api/compression/stats')
        def compression_stats():
            return self.compressor.get_stats()
    
    def compress_response(self, response):
        """Compress Flask response"""
        try:
            # Skip if already compressed or not compressible
            if (response.headers.get('Content-Encoding') or 
                not self._should_compress(response)):
                return response
            
            # Get original data
            original_data = response.get_data()
            content_type = response.headers.get('Content-Type', 'text/html')
            
            # Compress data
            compressed_data, method, info = self.compressor.compress(
                original_data, 
                content_type
            )
            
            # Update response if compression was beneficial
            if method != 'none' and info.get('compression_ratio', 0) > 5:  # At least 5% reduction
                response.set_data(compressed_data)
                response.headers['Content-Encoding'] = method
                response.headers['Content-Length'] = str(len(compressed_data))
                response.headers['X-Compression-Ratio'] = f"{info.get('compression_ratio', 0):.1f}%"
                response.headers['X-Original-Size'] = str(info.get('original_size', 0))
            
            return response
            
        except Exception as e:
            logger.error(f"Response compression error: {e}")
            return response
    
    def _should_compress(self, response) -> bool:
        """Check if response should be compressed"""
        # Skip if status is not success
        if response.status_code >= 400:
            return False
        
        # Skip if content is too small
        content_length = response.headers.get('Content-Length')
        if content_length and int(content_length) < self.compressor.threshold:
            return False
        
        # Check content type
        content_type = response.headers.get('Content-Type', '')
        return self.compressor._is_compressible(content_type)


# Utility functions for manual compression
def compress_json_response(data: Union[Dict, List], 
                          compressor: Optional[ResponseCompressor] = None) -> Tuple[bytes, Dict[str, str]]:
    """
    Compress JSON response data
    
    Args:
        data: JSON serializable data
        compressor: ResponseCompressor instance
        
    Returns:
        Tuple of (compressed_data, headers)
    """
    if not compressor:
        compressor = ResponseCompressor()
    
    compressed_data, method, info = compressor.compress(data, 'application/json')
    
    headers = {
        'Content-Type': 'application/json',
        'Content-Length': str(len(compressed_data))
    }
    
    if method != 'none':
        headers['Content-Encoding'] = method
        headers['X-Compression-Ratio'] = f"{info.get('compression_ratio', 0):.1f}%"
    
    return compressed_data, headers


def compress_text_response(text: str, content_type: str = 'text/plain',
                          compressor: Optional[ResponseCompressor] = None) -> Tuple[bytes, Dict[str, str]]:
    """
    Compress text response data
    
    Args:
        text: Text content
        content_type: Content type
        compressor: ResponseCompressor instance
        
    Returns:
        Tuple of (compressed_data, headers)
    """
    if not compressor:
        compressor = ResponseCompressor()
    
    compressed_data, method, info = compressor.compress(text, content_type)
    
    headers = {
        'Content-Type': content_type,
        'Content-Length': str(len(compressed_data))
    }
    
    if method != 'none':
        headers['Content-Encoding'] = method
        headers['X-Compression-Ratio'] = f"{info.get('compression_ratio', 0):.1f}%"
    
    return compressed_data, headers


# Global compressor instance
_global_compressor = None


def initialize_compression(threshold: int = 1024, level: int = 6, 
                          enable_brotli: bool = True) -> ResponseCompressor:
    """Initialize global compressor"""
    global _global_compressor
    _global_compressor = ResponseCompressor(
        threshold=threshold,
        level=level,
        enable_brotli=enable_brotli
    )
    return _global_compressor


def get_compressor() -> Optional[ResponseCompressor]:
    """Get global compressor instance"""
    return _global_compressor
