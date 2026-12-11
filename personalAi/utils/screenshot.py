# utils/screenshot.py
# -*- coding: utf-8 -*-
import pyautogui
import cv2
import numpy as np
from PIL import Image
from typing import Optional, Tuple, List
import os
from datetime import datetime

class ScreenshotTool:
    """
    ��ͼ����
    """
    
    def __init__(self, save_dir: str = "./temp/screenshots"):
        self.save_dir = save_dir
        os.makedirs(save_dir, exist_ok=True)
    
    def capture_full(self) -> Image.Image:
        """
        ȫ����ͼ
        """
        return pyautogui.screenshot()
    
    def capture_region(self, x1: int, y1: int, x2: int, y2: int) -> Image.Image:
        """
        �����ͼ
        """
        return pyautogui.screenshot(region=(x1, y1, x2-x1, y2-y1))
    
    def capture_window(self, title: str) -> Optional[Image.Image]:
        """
        ��ȡָ������
        """
        try:
            import pygetwindow as gw
            windows = gw.getWindowsWithTitle(title)
            if windows:
                w = windows[0]
                if not w.isMinimized:
                    w.activate()
                    return self.capture_region(w.left, w.top, w.left + w.width, w.top + w.height)
        except:
            pass
        return None
    
    def capture_active_window(self) -> Optional[Image.Image]:
        """
        ��ȡ��ǰ�����
        """
        try:
            import pygetwindow as gw
            w = gw.getActiveWindow()
            if w and not w.isMinimized:
                return self.capture_region(w.left, w.top, w.left + w.width, w.top + w.height)
        except:
            pass
        return None
    
    def save_screenshot(self, image: Image.Image, name: str = None) -> str:
        """
        �����ͼ
        """
        if name is None:
            name = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        elif not name.endswith('.png'):
            name += '.png'
        
        path = os.path.join(self.save_dir, name)
        image.save(path)
        return path
    
    def compare_screenshots(self, img1: Image.Image, img2: Image.Image) -> float:
        """
        �Ƚ����Ž�ͼ�����ƶ�
        """
        # ת��ΪOpenCV��ʽ
        cv1 = cv2.cvtColor(np.array(img1), cv2.COLOR_RGB2GRAY)
        cv2_img = cv2.cvtColor(np.array(img2), cv2.COLOR_RGB2GRAY)
        
        # ȷ����С��ͬ
        if cv1.shape != cv2_img.shape:
            cv2_img = cv2.resize(cv2_img, cv1.shape[::-1])
        
        # �������
        diff = cv2.absdiff(cv1, cv2_img)
        similarity = 1.0 - (np.sum(diff) / (cv1.size * 255.0))
        
        return similarity
    
    def find_changes(self, before: Image.Image, after: Image.Image, 
                    threshold: int = 30) -> List[Tuple[int, int, int, int]]:
        """
        �ҳ����Ž�ͼ�ı仯����
        """
        cv1 = cv2.cvtColor(np.array(before), cv2.COLOR_RGB2GRAY)
        cv2_img = cv2.cvtColor(np.array(after), cv2.COLOR_RGB2GRAY)
        
        # ȷ����С��ͬ
        if cv1.shape != cv2_img.shape:
            cv2_img = cv2.resize(cv2_img, cv1.shape[::-1])
        
        # �������
        diff = cv2.absdiff(cv1, cv2_img)
        _, thresh = cv2.threshold(diff, threshold, 255, cv2.THRESH_BINARY)
        
        # ��������
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        changes = []
        for contour in contours:
            if cv2.contourArea(contour) > 100:  # ����С�仯
                x, y, w, h = cv2.boundingRect(contour)
                changes.append((x, y, x+w, y+h))
        
        return changes



