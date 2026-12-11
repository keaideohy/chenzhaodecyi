# exploration/ui_explorer.py
import time
import asyncio
import json
import hashlib
from typing import Dict, List, Any, Optional
from datetime import datetime

class UIElement:
    """UI元素的数据结构"""
    def __init__(self, element_id, elem_type, text, position, bbox):
        self.element_id = element_id
        self.type = elem_type
        self.text = text
        self.position = position
        self.bbox = bbox
        self.shortcut = None
        self.function = None
        self.parent_menu = None
        self.children = []
        self.explored = False
        self.discovered_at = time.time()
        self.confirmed_function = False
    
    def to_dict(self):
        return {
            "element_id": self.element_id,
            "type": self.type,
            "text": self.text,
            "position": self.position,
            "bbox": self.bbox,
            "shortcut": self.shortcut,
            "function": self.function,
            "parent_menu": self.parent_menu,
            "children": self.children,
            "explored": self.explored,
            "discovered_at": self.discovered_at,
            "confirmed_function": self.confirmed_function
        }

class UIAutonomousExplorer:
    """
    自主UI探索器 - AI自己探索软件，理解每个按钮的功能
    """
    
    def __init__(self, mouse, screenshot, ocr, element_recognizer, api_manager):
        self.mouse = mouse
        self.screenshot = screenshot
        self.ocr = ocr
        self.element_recognizer = element_recognizer
        self.api = api_manager
        
        # 存储探索到的知识
        self.software_knowledge = {}  # software_name -> {elements, menus, workflows}
        self.exploration_history = []
        
    async def explore_software(self, software_name: str, depth: int = 3):
        """
        自主探索一个软件
        depth: 探索深度（菜单层级）
        """
        print(f"\n[探索] 开始自主探索软件: {software_name}")
        
        # 1. 打开软件
        success = await self._launch_software(software_name)
        if not success:
            return {"success": False, "error": f"无法打开 {software_name}"}
        
        time.sleep(3)  # 等待软件启动
        
        # 2. 初始化软件知识库
        if software_name not in self.software_knowledge:
            self.software_knowledge[software_name] = {
                "name": software_name,
                "elements": {},
                "menus": {},
                "workflows": [],
                "explored_at": datetime.now().isoformat(),
                "version": "unknown"
            }
        
        # 3. 开始递归探索
        await self._explore_recursive(software_name, current_depth=0, max_depth=depth)
        
        # 4. 总结探索结果
        summary = self._summarize_exploration(software_name)
        
        # 5. 保存知识库
        self._save_knowledge(software_name)
        
        return {
            "success": True,
            "software": software_name,
            "elements_found": len(self.software_knowledge[software_name]["elements"]),
            "summary": summary
        }
    
    async def _explore_recursive(self, software: str, current_depth: int, max_depth: int):
        """递归探索界面"""
        if current_depth >= max_depth:
            return
        
        print(f"  [深度 {current_depth+1}/{max_depth}] 探索中...")
        
        # 1. 获取当前屏幕的所有可交互元素
        screenshot = self.screenshot.capture_full()
        elements = self.element_recognizer.recognize_elements(screenshot)
        
        # 2. 用OCR识别文字
        text_elements = self.ocr.recognize_text(screenshot)
        
        # 3. 合并信息
        all_elements = self._merge_elements(elements, text_elements)
        
        # 4. 对每个元素进行探索
        for element in all_elements:
            element_id = self._generate_element_id(element)
            
            # 如果已经探索过，跳过
            if element_id in self.software_knowledge[software]["elements"]:
                continue
            
            # 记录这个元素
            ui_element = UIElement(
                element_id=element_id,
                elem_type=element.get('type', 'unknown'),
                text=element.get('text', ''),
                position=element.get('center', (0, 0)),
                bbox=element.get('bbox', (0,0,0,0))
            )
            
            # 尝试理解这个元素的功能
            function = await self._infer_element_function(ui_element, software)
            if function:
                ui_element.function = function
                
                # 如果是菜单，递归探索
                if function.get('is_menu'):
                    ui_element.explored = True
                    self.software_knowledge[software]["elements"][element_id] = ui_element.to_dict()
                    
                    # 点击进入菜单
                    self.mouse.click(ui_element.position[0], ui_element.position[1])
                    time.sleep(1)
                    
                    # 递归探索子菜单
                    await self._explore_recursive(software, current_depth + 1, max_depth)
                    
                    # 返回上一级
                    self.mouse.hotkey('alt', 'left')  # 返回
                    time.sleep(1)
                else:
                    # 普通按钮，记录但不点击
                    self.software_knowledge[software]["elements"][element_id] = ui_element.to_dict()
    
    async def _infer_element_function(self, element: UIElement, software: str) -> Dict:
        """让AI推断元素的功能"""
        
        # 构建提示词
        prompt = f'''
        你正在探索软件 "{software}" 的界面。看到一个UI元素，请推断它的功能。
        
        元素信息:
        - 类型: {element.type}
        - 文字: {element.text}
        - 位置: {element.position}
        
        请分析:
        1. 这个元素可能是什么？(按钮/菜单/输入框/复选框/其他)
        2. 点击它会触发什么功能？
        3. 它是菜单项吗？(会展开子菜单)
        4. 给它一个简短的功能描述
        
        输出JSON格式:
        {{
            "element_type": "button/menu/input/etc",
            "function": "功能描述",
            "is_menu": true/false,
            "confidence": 0.0-1.0,
            "suggested_name": "建议的命名"
        }}
        '''
        
        response = await self.api.call_api(prompt)
        if response.get('success'):
            try:
                json_match = self._extract_json(response['result'])
                if json_match:
                    return json.loads(json_match)
            except:
                pass
        
        # 默认推断
        return {
            "element_type": element.type,
            "function": f"点击 {element.text}" if element.text else "未知功能",
            "is_menu": "菜单" in element.text or "文件" in element.text,
            "confidence": 0.5,
            "suggested_name": element.text
        }
    
    def _extract_json(self, text):
        """从文本中提取JSON"""
        import re
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        return json_match.group() if json_match else None
    
    def _merge_elements(self, visual_elements: List, text_elements: List) -> List:
        """合并视觉元素和OCR文字结果"""
        merged = []
        
        # 先用视觉元素
        for ve in visual_elements:
            ve['has_text'] = False
            merged.append(ve)
        
        # 添加OCR识别的文字区域
        for te in text_elements:
            # 检查是否与现有元素重叠
            overlap = False
            for me in merged:
                if self._bbox_overlap(me.get('bbox', (0,0,0,0)), te.get('bbox', (0,0,0,0))):
                    me['text'] = te['text']
                    me['has_text'] = True
                    overlap = True
                    break
            
            if not overlap:
                te['type'] = 'text'
                merged.append(te)
        
        return merged
    
    def _bbox_overlap(self, bbox1, bbox2) -> bool:
        """检查两个边界框是否重叠"""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        return not (x2_1 < x1_2 or x2_2 < x1_1 or y2_1 < y1_2 or y2_2 < y1_1)
    
    def _generate_element_id(self, element: Dict) -> str:
        """生成元素唯一ID"""
        text = element.get('text', '')
        pos = element.get('center', (0,0))
        unique_str = f"{text}_{pos[0]}_{pos[1]}"
        return hashlib.md5(unique_str.encode()).hexdigest()[:8]
    
    async def _launch_software(self, software: str) -> bool:
        """启动软件"""
        try:
            from control.software_launcher import SoftwareLauncher
            launcher = SoftwareLauncher()
            return launcher.launch(software)
        except:
            return False
    
    def _summarize_exploration(self, software: str) -> str:
        """生成探索总结"""
        knowledge = self.software_knowledge[software]
        elements = knowledge['elements']
        
        # 统计
        buttons = sum(1 for e in elements.values() if e.get('type') == 'button')
        menus = 0
        inputs = 0
        for e in elements.values():
            if e.get('function') and isinstance(e['function'], dict):
                if e['function'].get('is_menu'):
                    menus += 1
            if e.get('type') == 'input':
                inputs += 1
        
        return f"""
探索完成！
- 发现 {len(elements)} 个UI元素
- 其中按钮: {buttons}个
- 菜单项: {menus}个
- 输入框: {inputs}个
"""
    
    def _save_knowledge(self, software: str):
        """保存知识库到文件"""
        import os
        os.makedirs("./knowledge/software", exist_ok=True)
        
        filename = f"./knowledge/software/{software.lower().replace(' ', '_')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.software_knowledge[software], f, ensure_ascii=False, indent=2)
        
        print(f"  [保存] 知识库已保存: {filename}")