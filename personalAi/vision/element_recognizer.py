# vision/element_recognizer.py
from typing import List, Dict, Any, Optional, Tuple
import cv2
import numpy as np
from PIL import Image

class ElementRecognizer:
    """
    元素识别器 - 识别屏幕上的UI元素
    """
    
    def __init__(self):
        self.element_templates = {}  # 存储已学习的元素模板
        self.element_types = {
            "button": {"color_range": [(200,200,200), (255,255,255)], "min_area": 500},
            "input": {"color_range": [(240,240,240), (255,255,255)], "min_area": 800},
            "checkbox": {"size_range": [(15,15), (25,25)]},
            "radio": {"shape": "circle", "size_range": [(15,15), (25,25)]},
            "menu": {"color_range": [(220,220,220), (250,250,250)], "min_area": 1000},
            "tab": {"color_range": [(230,230,230), (250,250,250)], "min_area": 400}
        }
        
    def recognize_elements(self, screenshot: Image.Image) -> List[Dict]:
        """
        识别屏幕中的所有UI元素
        """
        img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        height, width = img_cv.shape[:2]
        
        elements = []
        
        # 1. 检测按钮
        buttons = self._detect_buttons(img_cv)
        elements.extend(buttons)
        
        # 2. 检测输入框
        inputs = self._detect_inputs(img_cv)
        elements.extend(inputs)
        
        # 3. 检测复选框/单选框
        checkboxes = self._detect_checkboxes(img_cv)
        elements.extend(checkboxes)
        
        # 4. 检测菜单栏
        menus = self._detect_menus(img_cv)
        elements.extend(menus)
        
        # 5. 应用模板匹配（已学习的元素）
        matched = self._match_templates(img_cv)
        elements.extend(matched)
        
        # 为每个元素计算中心点
        for elem in elements:
            bbox = elem['bbox']
            elem['center'] = (
                (bbox[0] + bbox[2]) // 2,
                (bbox[1] + bbox[3]) // 2
            )
            elem['area'] = (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])
        
        return elements
    
    def _detect_buttons(self, img_cv) -> List[Dict]:
        """检测按钮"""
        # 灰度化
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        
        # 边缘检测
        edges = cv2.Canny(gray, 50, 150)
        
        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        buttons = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if 300 < area < 50000:  # 过滤太小/太大的区域
                x, y, w, h = cv2.boundingRect(contour)
                
                # 检查是否是矩形（按钮通常是矩形）
                aspect_ratio = w / h if h > 0 else 0
                if 0.8 < aspect_ratio < 4.0:
                    buttons.append({
                        "type": "button",
                        "bbox": [x, y, x+w, y+h],
                        "confidence": 0.7,
                        "method": "contour"
                    })
        
        return buttons
    
    def _detect_inputs(self, img_cv) -> List[Dict]:
        """检测输入框"""
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        
        # 使用霍夫变换检测直线
        lines = cv2.HoughLinesP(gray, 1, np.pi/180, threshold=100, 
                                minLineLength=30, maxLineGap=5)
        
        inputs = []
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                if abs(y2 - y1) < 5:  # 水平线
                    # 可能是输入框的下划线
                    inputs.append({
                        "type": "input",
                        "bbox": [min(x1,x2)-10, y1-20, max(x1,x2)+10, y2+5],
                        "confidence": 0.6,
                        "method": "line"
                    })
        
        return inputs
    
    def _detect_checkboxes(self, img_cv) -> List[Dict]:
        """检测复选框/单选框"""
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        
        # 检测圆形
        circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 1, 20,
                                   param1=50, param2=30, minRadius=8, maxRadius=20)
        
        elements = []
        if circles is not None:
            circles = np.round(circles[0, :]).astype("int")
            for (x, y, r) in circles:
                elements.append({
                    "type": "radio",
                    "bbox": [x-r, y-r, x+r, y+r],
                    "center": (x, y),
                    "confidence": 0.8,
                    "method": "circle"
                })
        
        # 检测方形复选框
        # 简化实现...
        
        return elements
    
    def _detect_menus(self, img_cv) -> List[Dict]:
        """检测菜单栏"""
        height, width = img_cv.shape[:2]
        
        # 菜单栏通常在顶部
        top_region = img_cv[0:40, 0:width]
        
        # 检测水平条带
        gray = cv2.cvtColor(top_region, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        
        # 查找文字区域（简化）
        menus = [{
            "type": "menu_bar",
            "bbox": [0, 0, width, 30],
            "confidence": 0.5,
            "method": "position"
        }]
        
        return menus
    
    def _match_templates(self, img_cv) -> List[Dict]:
        """模板匹配 - 识别已学习的元素"""
        matched = []
        
        for name, template in self.element_templates.items():
            # 模板匹配
            result = cv2.matchTemplate(img_cv, template['image'], cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val > 0.8:  # 阈值
                h, w = template['image'].shape[:2]
                matched.append({
                    "type": template['type'],
                    "name": name,
                    "function": template.get('function', ''),
                    "bbox": [max_loc[0], max_loc[1], max_loc[0]+w, max_loc[1]+h],
                    "confidence": max_val,
                    "method": "template"
                })
        
        return matched
    
    def learn_element(self, name: str, element_type: str, screenshot: Image.Image, 
                     bbox: Tuple[int, int, int, int], function: str = ""):
        """学习一个新的元素"""
        img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        x1, y1, x2, y2 = bbox
        element_img = img_cv[y1:y2, x1:x2]
        
        self.element_templates[name] = {
            "image": element_img,
            "type": element_type,
            "function": function,
            "learned_at": time.time()
        }
        
        print(f"✅ 已学习新元素: {name} ({element_type})")
    
    def get_element_by_function(self, function_hint: str) -> Optional[Dict]:
        """根据功能描述查找元素"""
        for name, template in self.element_templates.items():
            if function_hint.lower() in template.get('function', '').lower():
                return {
                    "name": name,
                    "type": template['type'],
                    "function": template.get('function', '')
                }
        return None