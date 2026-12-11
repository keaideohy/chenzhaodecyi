# vision/screen_parser.py
import pyautogui
import cv2
import numpy as np
from PIL import Image
import pytesseract
from typing import List, Dict, Optional, Tuple
import time

class ScreenParser:
    """
    屏幕解析器 - 识别屏幕上的所有可交互元素
    """
    
    def __init__(self):
        # 配置Tesseract路径（Windows需要）
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # 元素类型分类
        self.element_types = {
            "button": {"color_range": [(200,200,200), (255,255,255)], "min_area": 500},
            "input": {"color_range": [(240,240,240), (255,255,255)], "min_area": 800},
            "menu": {"color_range": [(220,220,220), (250,250,250)], "min_area": 1000},
            "checkbox": {"size_range": [(15,15), (25,25)]},
            "radio": {"shape": "circle", "size_range": [(15,15), (25,25)]}
        }
        
        # 已学习的软件元素库
        self.software_knowledge = {}
        
    def capture_screen(self) -> Image.Image:
        """捕获当前屏幕"""
        screenshot = pyautogui.screenshot()
        return screenshot
    
    def parse_screen(self, software_name: str = None) -> List[Dict]:
        """
        解析当前屏幕，返回所有可交互元素
        """
        screenshot = self.capture_screen()
        img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        height, width = img_cv.shape[:2]
        
        elements = []
        
        # 1. OCR识别所有文字区域
        text_elements = self.extract_text_regions(img_cv)
        elements.extend(text_elements)
        
        # 2. 检测按钮区域
        button_elements = self.detect_buttons(img_cv)
        elements.extend(button_elements)
        
        # 3. 检测输入框
        input_elements = self.detect_inputs(img_cv)
        elements.extend(input_elements)
        
        # 4. 如果指定了软件，应用专有知识
        if software_name and software_name in self.software_knowledge:
            elements = self.apply_software_knowledge(
                elements, 
                self.software_knowledge[software_name]
            )
        
        # 5. 计算元素坐标（用于点击）
        for element in elements:
            bbox = element["bbox"]
            element["center"] = (
                (bbox[0] + bbox[2]) // 2,
                (bbox[1] + bbox[3]) // 2
            )
            element["area"] = (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])
        
        return elements
    
    def extract_text_regions(self, img_cv) -> List[Dict]:
        """OCR提取文字区域"""
        elements = []
        
        try:
            # 使用pytesseract获取详细数据
            data = pytesseract.image_to_data(img_cv, output_type=pytesseract.Output.DICT)
            
            n_boxes = len(data['text'])
            for i in range(n_boxes):
                if int(data['conf'][i]) > 60:  # 置信度过滤
                    text = data['text'][i].strip()
                    if text:
                        x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                        
                        # 判断可能是按钮还是普通文字
                        element_type = self.classify_element(img_cv, x, y, w, h, text)
                        
                        elements.append({
                            "type": element_type,
                            "text": text,
                            "bbox": [x, y, x+w, y+h],
                            "confidence": data['conf'][i] / 100,
                            "source": "ocr"
                        })
        except Exception as e:
            print(f"OCR识别失败: {e}")
        
        return elements
    
    def classify_element(self, img_cv, x, y, w, h, text) -> str:
        """根据视觉特征分类元素类型"""
        # 检查是否是按钮（有边框、背景色等）
        button_keywords = ["确定", "取消", "保存", "打开", "OK", "Cancel", "Save", "确认", "关闭", "退出"]
        input_keywords = ["搜索", "输入", "Search", "Enter", "查找", "请输入"]
        
        if any(keyword in text for keyword in button_keywords):
            return "button"
        elif any(keyword in text for keyword in input_keywords):
            return "input"
        elif len(text) < 10:  # 短文本可能是按钮
            return "button"
        else:
            return "text"
    
    def detect_buttons(self, img_cv) -> List[Dict]:
        """检测按钮（基于边缘和形状）"""
        # 灰度化
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        
        # 边缘检测
        edges = cv2.Canny(gray, 50, 150)
        
        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        buttons = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if 500 < area < 50000:  # 过滤太小/太大的区域
                x, y, w, h = cv2.boundingRect(contour)
                
                # 检查是否是矩形（按钮通常是矩形）
                aspect_ratio = w / h if h > 0 else 0
                if 0.5 < aspect_ratio < 3.0:
                    buttons.append({
                        "type": "button",
                        "bbox": [x, y, x+w, y+h],
                        "confidence": 0.7,
                        "source": "edge_detection"
                    })
        
        return buttons
    
    def detect_inputs(self, img_cv) -> List[Dict]:
        """检测输入框（基于线条和空白区域）"""
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        
        # 使用霍夫变换检测直线
        lines = cv2.HoughLinesP(gray, 1, np.pi/180, threshold=100, minLineLength=50, maxLineGap=10)
        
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
                        "source": "line_detection"
                    })
        
        return inputs
    
    def learn_software_element(self, software: str, element: Dict):
        """学习软件元素（用户可教AI）"""
        if software not in self.software_knowledge:
            self.software_knowledge[software] = []
        
        self.software_knowledge[software].append(element)
        print(f"✅ 已学习 {software} 的元素: {element.get('text', '图标')}")
    
    def apply_software_knowledge(self, elements: List[Dict], knowledge: List[Dict]) -> List[Dict]:
        """应用软件专有知识优化识别"""
        for elem in elements:
            for known in knowledge:
                # 检查是否匹配已知元素
                if self.elements_match(elem, known):
                    elem["function"] = known.get("function", elem.get("text"))
                    elem["confidence"] = max(elem.get("confidence", 0), 0.9)
                    break
        return elements
    
    def elements_match(self, elem1: Dict, elem2: Dict) -> bool:
        """判断两个元素是否匹配"""
        # 基于位置、大小、文本相似度综合判断
        if "text" in elem1 and "text" in elem2:
            if elem1["text"].lower() == elem2["text"].lower():
                return True
        
        # 基于位置（如果在相近位置）
        if "bbox" in elem1 and "bbox" in elem2:
            bbox1 = elem1["bbox"]
            bbox2 = elem2["bbox"]
            
            # 计算中心点距离
            center1 = ((bbox1[0]+bbox1[2])//2, (bbox1[1]+bbox1[3])//2)
            center2 = ((bbox2[0]+bbox2[2])//2, (bbox2[1]+bbox2[3])//2)
            
            distance = ((center1[0]-center2[0])**2 + (center1[1]-center2[1])**2)**0.5
            return distance < 50  # 50像素内视为同一位置
        
        return False
    
    def find_element_by_text(self, text: str) -> Optional[Dict]:
        """根据文字查找元素"""
        screenshot = self.capture_screen()
        img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        elements = self.extract_text_regions(img_cv)
        
        for elem in elements:
            if text.lower() in elem.get("text", "").lower():
                return elem
        return None
    
    def find_element_by_type(self, element_type: str) -> List[Dict]:
        """根据类型查找元素"""
        screenshot = self.capture_screen()
        img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        elements = self.parse_screen()
        
        return [e for e in elements if e.get("type") == element_type]




