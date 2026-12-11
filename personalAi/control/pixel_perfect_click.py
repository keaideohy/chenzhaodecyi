# control/pixel_perfect_click.py
"""
像素级精准点击 - 基于视觉定位
"""
import cv2
import numpy as np
from typing import Dict, List, Optional, Tuple
from PIL import Image
import pyautogui


class PixelPerfectClick:
    """精准点击定位器"""
    
    def __init__(self, multimodal_vision=None, ocr_engine=None):
        self.multimodal = multimodal_vision
        self.ocr = ocr_engine
        self.last_positions = []
        self.confidence_threshold = 0.7
    
    async def find_element_by_vision(self, screenshot: Image.Image, element_description: str) -> Dict:
        """
        通过视觉描述找到元素
        """
        # 1. 首先尝试使用多模态模型定位
        if self.multimodal:
            result = await self.multimodal.find_element(screenshot, element_description)
            
            if result.get('success') and result.get('confidence', 0) > self.confidence_threshold:
                return {
                    "success": True,
                    "position": result['position'],
                    "confidence": result['confidence'],
                    "method": "multimodal",
                    "alternatives": result.get('alternatives', [])
                }
            
            # 如果多模态找不到或置信度低，尝试备选方案
            if result.get('alternatives'):
                print(f"未找到'{element_description}'，尝试备选: {result['alternatives']}")
        
        # 2. 备选：用OCR找文字
        if self.ocr:
            ocr_result = await self._find_by_ocr(screenshot, element_description)
            if ocr_result.get('success'):
                return ocr_result
        
        # 3. 备选：用图像模板匹配
        template_result = await self._find_by_template_matching(screenshot, element_description)
        if template_result.get('success'):
            return template_result
        
        return {
            "success": False,
            "error": f"无法找到元素: {element_description}",
            "position": None,
            "confidence": 0
        }
    
    async def _find_by_ocr(self, screenshot: Image.Image, text: str) -> Dict:
        """OCR备选方案"""
        if not self.ocr:
            return {"success": False}
        
        try:
            # 使用OCR识别所有文字
            ocr_results = self.ocr.recognize(screenshot)
            
            # 查找匹配的文字
            for item in ocr_results:
                if text.lower() in item['text'].lower():
                    # 计算文字中心点
                    bbox = item['bbox']
                    center_x = (bbox[0][0] + bbox[2][0]) // 2
                    center_y = (bbox[0][1] + bbox[2][1]) // 2
                    
                    return {
                        "success": True,
                        "position": (center_x, center_y),
                        "confidence": item.get('confidence', 0.8),
                        "method": "ocr",
                        "matched_text": item['text']
                    }
            
            return {"success": False}
        
        except Exception as e:
            print(f"OCR查找失败: {e}")
            return {"success": False, "error": str(e)}
    
    async def _find_by_template_matching(self, screenshot: Image.Image, template_name: str) -> Dict:
        """图像模板匹配"""
        # 这里可以实现模板匹配逻辑
        # 需要预存一些常见UI元素的模板
        return {"success": False}
    
    def click_with_confidence(self, x: int, y: int, confidence: float, interactive: bool = True):
        """
        根据置信度决定是否点击
        
        Args:
            x, y: 点击坐标
            confidence: 置信度 (0-1)
            interactive: 是否交互式确认
        """
        if confidence > 0.9:
            # 高置信度，直接点击
            print(f"[高置信度] 点击 ({x}, {y})")
            pyautogui.click(x, y)
            return True
        
        elif confidence > 0.7:
            # 中等置信度，高亮显示
            if interactive:
                self._highlight_position(x, y, duration=1.0)
                confirm = input(f"要点击 ({x},{y}) 吗？(y/n): ")
                if confirm.lower() == 'y':
                    pyautogui.click(x, y)
                    return True
                else:
                    print("取消点击")
                    return False
            else:
                # 非交互模式，直接点击
                print(f"[中等置信度] 点击 ({x}, {y})")
                pyautogui.click(x, y)
                return True
        
        else:
            # 低置信度，跳过或询问
            print(f"置信度过低({confidence:.2f})，跳过点击 ({x}, {y})")
            if interactive:
                retry = input("是否手动指定坐标？(y/n): ")
                if retry.lower() == 'y':
                    manual_pos = input("请输入坐标 (x,y): ")
                    try:
                        mx, my = map(int, manual_pos.split(','))
                        pyautogui.click(mx, my)
                        return True
                    except:
                        print("坐标格式错误")
            return False
    
    async def smart_click(self, screenshot: Image.Image, element_description: str, interactive: bool = True) -> bool:
        """
        智能点击 - 自动找到元素并点击
        """
        print(f"🔍 查找元素: {element_description}")
        
        # 查找元素
        result = await self.find_element_by_vision(screenshot, element_description)
        
        if not result.get('success'):
            print(f"❌ 未找到元素: {element_description}")
            if result.get('alternatives'):
                print(f"💡 您是否想找: {', '.join(result['alternatives'][:3])}")
            return False
        
        # 获取位置和置信度
        position = result['position']
        confidence = result['confidence']
        method = result.get('method', 'unknown')
        
        print(f"✅ 找到元素 ({method}): {position}, 置信度: {confidence:.2f}")
        
        # 执行点击
        return self.click_with_confidence(position[0], position[1], confidence, interactive)
    
    def _highlight_position(self, x: int, y: int, duration: float = 1.0, radius: int = 20):
        """高亮显示点击位置"""
        import tkinter as tk
        import threading
        
        def show_highlight():
            root = tk.Tk()
            root.overrideredirect(True)
            root.attributes('-topmost', True)
            root.attributes('-transparentcolor', 'white')
            
            # 创建圆形高亮
            canvas = tk.Canvas(root, width=radius*2, height=radius*2, 
                              bg='white', highlightthickness=0)
            canvas.pack()
            
            # 画红色圆圈
            canvas.create_oval(2, 2, radius*2-2, radius*2-2, 
                              outline='red', width=3)
            
            # 定位到目标位置
            root.geometry(f"{radius*2}x{radius*2}+{x-radius}+{y-radius}")
            
            # 定时关闭
            root.after(int(duration * 1000), root.destroy)
            root.mainloop()
        
        # 在新线程中显示高亮
        thread = threading.Thread(target=show_highlight)
        thread.daemon = True
        thread.start()
    
    async def find_all_clickable(self, screenshot: Image.Image) -> List[Dict]:
        """
        找到屏幕上所有可点击的元素
        """
        if not self.multimodal:
            return []
        
        # 分析屏幕，找出所有可交互元素
        result = await self.multimodal.analyze_screen(screenshot, "找出所有可点击的按钮、链接和交互元素")
        
        if result.get('success') and 'analysis' in result:
            analysis = result['analysis']
            elements = analysis.get('other_elements', [])
            
            # 添加目标元素
            if analysis.get('target_element'):
                elements.insert(0, analysis['target_element'])
            
            return elements
        
        return []
    
    def record_click_position(self, x: int, y: int, element_name: str = ""):
        """记录点击位置，用于学习"""
        self.last_positions.append({
            "x": x,
            "y": y,
            "element": element_name,
            "timestamp": __import__('time').time()
        })
        
        # 只保留最近50个位置
        if len(self.last_positions) > 50:
            self.last_positions = self.last_positions[-50:]
    
    def get_last_click(self) -> Optional[Dict]:
        """获取最后一次点击"""
        if self.last_positions:
            return self.last_positions[-1]
        return None
    
    async def verify_click_result(self, screenshot_before: Image.Image, 
                                   screenshot_after: Image.Image, 
                                   expected_change: str) -> bool:
        """验证点击是否产生了预期效果"""
        if not self.multimodal:
            return True  # 无法验证，默认通过
        
        # 比较两张截图
        result = await self.multimodal.compare_screenshots(screenshot_before, screenshot_after)
        
        if result.get('has_changes'):
            print(f"✅ 检测到屏幕变化: {result.get('summary', '')}")
            return True
        else:
            print("⚠️ 点击后屏幕没有明显变化")
            return False
