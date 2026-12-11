# vision/simple_ocr.py
# -*- coding: utf-8 -*-
import cv2
import numpy as np
from PIL import Image

def detect_text_regions(image: Image.Image) -> list:
    """
    简单的文字区域检测（不依赖Tesseract）
    通过边缘检测和形态学操作找出可能的文字区域
    """
    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
    
    # 使用Sobel算子检测边缘
    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    sobel = np.sqrt(sobelx**2 + sobely**2)
    
    # 避免除以零
    sobel_max = sobel.max()
    if sobel_max > 0:
        sobel = np.uint8(sobel / sobel_max * 255)
    else:
        sobel = np.uint8(sobel)
    
    # 二值化
    _, thresh = cv2.threshold(sobel, 50, 255, cv2.THRESH_BINARY)
    
    # 形态学操作，连接文字区域
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    dilated = cv2.dilate(thresh, kernel, iterations=2)
    
    # 查找轮廓
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    regions = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w > 20 and h > 10 and w < 500 and h < 100:  # 合理的文字区域大小
            regions.append({
                "bbox": [x, y, x+w, y+h],
                "center": (x + w//2, y + h//2)
            })
    
    return regions