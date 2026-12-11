# vision/multimodal_vision.py
"""
多模态视觉模型 - 让AI真正"看懂"屏幕
"""
import base64
import io
from typing import Dict, List, Optional
from PIL import Image


class MultimodalVision:
    """
    使用多模态模型（如GPT-4V、Gemini Vision）理解屏幕
    """
    
    def __init__(self, api_manager):
        self.api = api_manager
        self.last_analysis = None
    
    async def analyze_screen(self, screenshot: Image.Image, instruction: str) -> Dict:
        """
        让AI分析屏幕，找到要操作的元素
        """
        # 将图片转为base64
        img_base64 = self._image_to_base64(screenshot)
        
        prompt = f"""
请分析这张屏幕截图，回答以下问题：

用户指令: {instruction}

请找出：
1. 要点击的元素在哪里？（给出坐标）
2. 当前屏幕上有哪些可操作的界面元素？
3. 下一步应该做什么？

输出JSON格式：
{{
    "target_element": {{
        "name": "元素名称",
        "position": [x, y],
        "confidence": 0.9
    }},
    "other_elements": [
        {{"name": "元素名", "position": [x, y], "type": "button/text/icon"}}
    ],
    "next_action": "click/type/scroll/wait/...",
    "reasoning": "为什么这么做",
    "screen_state": "当前屏幕状态描述"
}}
"""
        
        try:
            # 调用多模态API
            response = await self.api.call_vision_api(img_base64, prompt)
            
            # 解析响应
            if response.get('success'):
                import json
                try:
                    result = json.loads(response['result'])
                    self.last_analysis = result
                    return {
                        "success": True,
                        "analysis": result,
                        "target": result.get('target_element'),
                        "action": result.get('next_action'),
                        "reasoning": result.get('reasoning')
                    }
                except json.JSONDecodeError:
                    # 如果不是JSON格式，返回原始文本
                    return {
                        "success": True,
                        "analysis": {"raw_text": response['result']},
                        "target": None,
                        "action": "unknown",
                        "reasoning": response['result']
                    }
            else:
                return {
                    "success": False,
                    "error": response.get('error', 'API调用失败'),
                    "target": None,
                    "action": None
                }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "target": None,
                "action": None
            }
    
    async def find_element(self, screenshot: Image.Image, element_description: str) -> Dict:
        """
        在屏幕上查找特定元素
        """
        img_base64 = self._image_to_base64(screenshot)
        
        prompt = f"""
在屏幕截图中找到"{element_description}"的精确位置。

请回答：
1. 是否找到了该元素？
2. 元素的中心坐标是什么？(x, y)
3. 置信度是多少？(0-1)
4. 如果找不到，屏幕上有什么类似的元素？

输出JSON格式：
{{
    "found": true/false,
    "position": [x, y],
    "confidence": 0.95,
    "element_name": "找到的元素名称",
    "alternatives": ["备选元素1", "备选元素2"],
    "description": "元素描述"
}}
"""
        
        try:
            response = await self.api.call_vision_api(img_base64, prompt)
            
            if response.get('success'):
                import json
                try:
                    result = json.loads(response['result'])
                    return {
                        "success": result.get('found', False),
                        "position": result.get('position'),
                        "confidence": result.get('confidence', 0),
                        "alternatives": result.get('alternatives', []),
                        "description": result.get('description', '')
                    }
                except json.JSONDecodeError:
                    return {
                        "success": False,
                        "error": "无法解析响应",
                        "raw_response": response['result']
                    }
            else:
                return {
                    "success": False,
                    "error": response.get('error', 'API调用失败')
                }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def verify_state(self, screenshot: Image.Image, expected_state: str) -> bool:
        """
        验证屏幕是否处于预期状态
        """
        img_base64 = self._image_to_base64(screenshot)
        
        prompt = f"""
请检查屏幕截图，回答：屏幕上是否{expected_state}？

只回答"是"或"否"。
"""
        
        try:
            response = await self.api.call_vision_api(img_base64, prompt)
            
            if response.get('success'):
                answer = response['result'].strip().lower()
                return answer in ['是', 'yes', 'true', '对', '正确']
            
            return False
        
        except Exception as e:
            print(f"验证失败: {e}")
            return False
    
    async def read_text(self, screenshot: Image.Image, region: Optional[tuple] = None) -> str:
        """
        读取屏幕上的文字（多模态OCR）
        """
        # 如果指定了区域，裁剪图片
        if region:
            screenshot = screenshot.crop(region)
        
        img_base64 = self._image_to_base64(screenshot)
        
        prompt = """
请读取这张图片中的所有文字内容，按原有布局输出。
保持文字的相对位置和格式。
"""
        
        try:
            response = await self.api.call_vision_api(img_base64, prompt)
            
            if response.get('success'):
                return response['result']
            
            return ""
        
        except Exception as e:
            print(f"文字识别失败: {e}")
            return ""
    
    async def compare_screenshots(self, screenshot1: Image.Image, screenshot2: Image.Image) -> Dict:
        """
        比较两张屏幕截图，找出变化
        """
        img1_base64 = self._image_to_base64(screenshot1)
        img2_base64 = self._image_to_base64(screenshot2)
        
        prompt = """
请比较这两张屏幕截图，找出它们之间的差异。

输出JSON格式：
{
    "has_changes": true/false,
    "changes": [
        {
            "type": "added/removed/modified",
            "description": "变化描述",
            "position": [x, y]
        }
    ],
    "summary": "变化总结"
}
"""
        
        try:
            # 这里需要支持多图的API调用
            response = await self.api.call_vision_api_multi([img1_base64, img2_base64], prompt)
            
            if response.get('success'):
                import json
                try:
                    return json.loads(response['result'])
                except json.JSONDecodeError:
                    return {"has_changes": True, "summary": response['result']}
            
            return {"has_changes": False, "error": response.get('error')}
        
        except Exception as e:
            return {"has_changes": False, "error": str(e)}
    
    def _image_to_base64(self, image: Image.Image) -> str:
        """将图片转换为base64字符串"""
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode()
    
    def get_last_analysis(self) -> Optional[Dict]:
        """获取最后一次分析结果"""
        return self.last_analysis
