# exploration/action_analyzer.py
import time
import cv2
import numpy as np
from PIL import Image
import re
import json

class ActionAnalyzer:
    """
    动作分析器 - AI点击按钮后，观察发生了什么，理解功能
    """
    
    def __init__(self, screenshot, ocr, api_manager):
        self.screenshot = screenshot
        self.ocr = ocr
        self.api = api_manager
        self.last_before = None
        self.last_after = None
        
    async def analyze_action_result(self, before_screenshot, after_screenshot, clicked_element):
        """分析点击前后的变化，理解按钮功能"""
        
        # 1. 对比两张截图，找出变化区域
        changes = self._find_changes(before_screenshot, after_screenshot)
        
        # 2. OCR识别变化区域的文字
        new_texts = []
        for change in changes:
            texts = self.ocr.recognize_text(after_screenshot, region=change)
            new_texts.extend(texts)
        
        # 3. 让AI分析发生了什么
        prompt = f'''
        你点击了按钮 "{clicked_element.get('text', '未知')}"，请分析发生了什么变化。
        
        点击前: 屏幕上是正常的软件界面
        点击后: 出现了这些新文字: {[t['text'] for t in new_texts]}
        变化区域: {len(changes)} 处
        
        请推断这个按钮的功能:
        1. 它打开了什么？（新窗口/菜单/对话框）
        2. 出现了什么新选项？
        3. 这个按钮是做什么用的？
        
        输出JSON:
        {{
            "action_type": "open_menu/open_dialog/execute_function/etc",
            "result": "打开了什么",
            "function": "功能描述",
            "new_options": ["选项1", "选项2"]
        }}
        '''
        
        response = await self.api.call_api(prompt)
        if response.get('success'):
            try:
                json_match = re.search(r'\{.*\}', response['result'], re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass
        
        return {"action_type": "unknown", "function": "未知"}
    
    def _find_changes(self, img1, img2, threshold=30):
        """找出两张图片的变化区域"""
        # 转换为OpenCV格式
        cv1 = cv2.cvtColor(np.array(img1), cv2.COLOR_RGB2GRAY)
        cv2_img = cv2.cvtColor(np.array(img2), cv2.COLOR_RGB2GRAY)
        
        # 确保大小相同
        if cv1.shape != cv2_img.shape:
            cv2_img = cv2.resize(cv2_img, cv1.shape[::-1])
        
        # 计算差异
        diff = cv2.absdiff(cv1, cv2_img)
        _, thresh = cv2.threshold(diff, threshold, 255, cv2.THRESH_BINARY)
        
        # 查找轮廓
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        changes = []
        for contour in contours:
            if cv2.contourArea(contour) > 100:  # 忽略小变化
                x, y, w, h = cv2.boundingRect(contour)
                changes.append((x, y, x+w, y+h))
        
        return changes
    
    def record_before(self):
        """记录操作前的屏幕"""
        self.last_before = self.screenshot.capture_full()
        return self.last_before
    
    def record_after(self):
        """记录操作后的屏幕"""
        self.last_after = self.screenshot.capture_full()
        return self.last_after
    
    async def analyze_last_action(self, clicked_element):
        """分析最近一次操作"""
        if self.last_before and self.last_after:
            return await self.analyze_action_result(
                self.last_before, 
                self.last_after, 
                clicked_element
            )
        return None


