# vision/ocr_engine.py
# -*- coding: utf-8 -*-
import pytesseract
from PIL import Image
from typing import List, Dict, Optional, Tuple
import cv2
import numpy as np
import re
import subprocess
import os

class OCREngine:
    """
    OCR引擎 - 识别屏幕上的文字
    """
    
    def __init__(self, lang: str = 'chi_sim+eng'):
        self.lang = lang
        self.last_results = []
        
        # 关键：指定Tesseract路径（防止环境变量没生效�?
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # 验证是否可用
        try:
            version = pytesseract.get_tesseract_version()
            print(f"�?Tesseract OCR 已加载，版本: {version}")
            self.tesseract_available = True
        except Exception as e:
            print(f"�?Tesseract OCR 加载失败: {e}")
            self.tesseract_available = False
        
        if not self.tesseract_available:
            print("⚠️ Tesseract OCR未安装，将使用备用文字识别方�?)
    
    def _check_tesseract(self) -> bool:
        """检查Tesseract是否可用"""
        try:
            # 尝试运行tesseract命令
            result = subprocess.run(['tesseract', '--version'], 
                                   capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    def recognize_text(self, image: Image.Image, region: Optional[Tuple] = None) -> List[Dict]:
        """
        识别图像中的文字
        
        Args:
            image: PIL Image对象
            region: (x1, y1, x2, y2) 识别区域，None表示全图
        
        Returns:
            识别结果列表，每个结果包含text, confidence, bbox
        """
        if region:
            x1, y1, x2, y2 = region
            image = image.crop((x1, y1, x2, y2))
        
        if self.tesseract_available:
            return self._recognize_with_tesseract(image, region)
        else:
            return self._recognize_with_fallback(image, region)
    
    def _recognize_with_tesseract(self, image: Image.Image, region: Optional[Tuple] = None) -> List[Dict]:
        """使用Tesseract识别"""
        try:
            # 转换为OpenCV格式进行预处�?
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # 预处理：灰度化、二值化
            gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
            _, binary = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
            
            # OCR识别
            data = pytesseract.image_to_data(binary, lang=self.lang, output_type=pytesseract.Output.DICT)
            
            results = []
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                text = data['text'][i].strip()
                conf = int(data['conf'][i])
                
                if text and conf > 60:  # 过滤低置信度
                    x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                    
                    # 如果指定了区域，需要将坐标转换为原图坐�?
                    if region:
                        x += region[0]
                        y += region[1]
                    
                    results.append({
                        "text": text,
                        "confidence": conf / 100.0,
                        "bbox": [x, y, x+w, y+h],
                        "center": (x + w//2, y + h//2)
                    })
            
            self.last_results = results
            return results
            
        except Exception as e:
            print(f"Tesseract识别失败: {e}")
            return []
    
    def _recognize_with_fallback(self, image: Image.Image, region: Optional[Tuple] = None) -> List[Dict]:
        """备用识别方案（当Tesseract不可用时�?""
        print("⚠️ 使用备用文字识别（仅检测区域）")
        
        try:
            # 导入简单的文字区域检�?
            from vision.simple_ocr import detect_text_regions
            
            # 检测文字区�?
            regions = detect_text_regions(image)
            
            # 将区域转换为 OCR 结果格式
            results = []
            for r in regions:
                results.append({
                    "text": "",  # 备用方案无法识别具体文字
                    "confidence": 0.5,  # 默认置信�?
                    "bbox": r["bbox"],
                    "center": r["center"]
                })
            
            return results
        except Exception as e:
            print(f"备用识别方案失败: {e}")
            return []
    
    def find_text(self, target: str, image: Image.Image, 
                 region: Optional[Tuple] = None) -> Optional[Dict]:
        """
        查找特定文字的位�?
        """
        results = self.recognize_text(image, region)
        
        for r in results:
            if target.lower() in r['text'].lower():
                return r
        
        return None
    
    def find_texts_by_pattern(self, pattern: str, image: Image.Image,
                             region: Optional[Tuple] = None) -> List[Dict]:
        """
        根据模式查找文字
        """
        results = self.recognize_text(image, region)
        matches = []
        
        for r in results:
            if re.search(pattern, r['text']):
                matches.append(r)
        
        return matches
    
    def get_text_under_mouse(self, image: Image.Image, mouse_x: int, mouse_y: int) -> Optional[str]:
        """
        获取鼠标位置的文�?
        """
        # 取鼠标周�?00x100区域
        region = (mouse_x-50, mouse_y-50, mouse_x+50, mouse_y+50)
        results = self.recognize_text(image, region)
        
        # 找到包含鼠标位置的文�?
        for r in results:
            x1, y1, x2, y2 = r['bbox']
            if x1 <= mouse_x <= x2 and y1 <= mouse_y <= y2:
                return r['text']
        
        return None
    
    def get_all_text(self, image: Image.Image) -> str:
        """
        获取图像中的所有文字，作为文本�?
        """
        if self.tesseract_available:
            try:
                return pytesseract.image_to_string(image, lang=self.lang)
            except:
                return ""
        else:
            return ""
    
    def recognize_menus(self, image: Image.Image) -> List[Dict]:
        """
        专门识别菜单中的文字
        """
        # 菜单通常在顶�?
        width, height = image.size
        menu_region = (0, 0, width, min(50, height))
        
        results = self.recognize_text(image, menu_region)
        
        # 过滤菜单
        menus = []
        for r in results:
            # 菜单通常是简短的单词或短�?
            if len(r['text']) < 20 and not r['text'].isspace():
                menus.append(r)
        
        # 按x坐标排序
        menus.sort(key=lambda x: x['bbox'][0])
        
        return menus
    
    def recognize_buttons(self, image: Image.Image) -> List[Dict]:
        """
        识别按钮上的文字
        """
        results = self.recognize_text(image)
        
        # 按钮文字通常较短
        buttons = [r for r in results if len(r['text']) < 10]
        
        return buttons
    
    def preprocess_for_ocr(self, image: Image.Image) -> Image.Image:
        """
        图像预处理以提高OCR准确�?
        """
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # 转换为灰度图
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        
        # 降噪
        denoised = cv2.fastNlMeansDenoising(gray, None, 30, 7, 21)
        
        # 二值化
        _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # 转换为PIL Image
        return Image.fromarray(binary)
    
    def get_text_with_position(self, image):
        """获取文字及其位置（用于点击定位）"""
        if isinstance(image, np.ndarray):
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(image)
        
        # 获取详细数据，包含位置信�?
        data = pytesseract.image_to_data(
            image,
            lang=self.lang,
            output_type=pytesseract.Output.DICT,
            config='--psm 6 --oem 3'
        )
        
        results = []
        for i in range(len(data['text'])):
            text = data['text'][i].strip()
            conf = int(data['conf'][i])
            if text and conf > 60:  # 只取置信度高�?
                x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                results.append({
                    'text': text,
                    'bbox': [x, y, x+w, y+h],
                    'center': (x + w//2, y + h//2),
                    'confidence': conf / 100.0
                })
        return results
