#!/usr/bin/env python3
"""
四图同步操作桌面工具 - 工具函数

This module contains utility functions for the image synchronization tool,
including image loading and processing helper functions, file operation tools,
and coordinate transformation utilities.
"""

from PyQt6.QtGui import QPixmap
import cv2


def load_image(file_path):
    """
    Load an image from file and return it as a QPixmap along with its information.
    
    Args:
        file_path: Path to the image file
        
    Returns:
        tuple: (QPixmap, dict) where dict contains image information
    """
    # Load image using OpenCV with support for Chinese paths
    import numpy as np
    try:
        # Read image with cv2.imdecode to support Chinese paths
        img = cv2.imdecode(np.fromfile(file_path, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
        if img is None:
            raise ValueError(f"无法加载图片: {file_path}")
    except Exception as e:
        raise ValueError(f"加载图片失败: {str(e)}")
    
    # Get image information
    if len(img.shape) == 3:
        height, width, channels = img.shape
    else:
        height, width = img.shape
        channels = 1
    bit_depth = img.dtype.itemsize * 8
    
    # Convert to QPixmap
    from PyQt6.QtGui import QImage
    if channels == 3:
        # Color image: BGR to RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w, ch = img_rgb.shape
        bytes_per_line = ch * w
        qimage = QImage(img_rgb.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
    else:
        # Grayscale image
        h, w = img.shape
        bytes_per_line = w
        qimage = QImage(img.data, w, h, bytes_per_line, QImage.Format.Format_Grayscale8)
    
    pixmap = QPixmap.fromImage(qimage)
    
    # Return pixmap and image info
    info = {
        'width': width,
        'height': height,
        'channels': channels,
        'bit_depth': bit_depth
    }
    
    return pixmap, info


def get_image_info(pixmap):
    """
    Get information about a QPixmap.
    
    Args:
        pixmap: QPixmap object
        
    Returns:
        dict: Image information
    """
    width = pixmap.width()
    height = pixmap.height()
    
    # For simplicity, assume 24-bit RGB
    bit_depth = 24
    channels = 3
    
    return {
        'width': width,
        'height': height,
        'channels': channels,
        'bit_depth': bit_depth
    }
