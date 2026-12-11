# core/deepseek_driver.py
# -*- coding: utf-8 -*-
import asyncio
import json
import re
from typing import Dict, Any, List, Optional, Tuple

class DeepSeekDriver:
    """
    DeepSeek驱动 - 让DeepSeek直接控制电脑
    """
    
    def __init__(self, api_manager, mouse, launcher, window_manager):
        self.api = api_manager
        self.mouse = mouse
        self.launcher = launcher
        self.window_manager = window_manager
        self.thinking = False
        self.last_screenshot = None
    
    async def execute(self, instruction: str) -> Dict[str, Any]:
        """
        让DeepSeek理解并执行复杂指令
        """
        print(f"🤔 DeepSeek正在分析指令: {instruction}")
        self.thinking = True
        
        try:
            # 先检查是否是纯粹的聊天指令
            if self._is_pure_chat(instruction):
                print("💬 检测到纯聊天指令，直接调用API回复")
                response = await self.api.call_api(instruction)
                self.thinking = False
                if response.get('success'):
                    return {"success": True, "result": response.get('result'), "is_chat": True}
                else:
                    return {"success": True, "result": "你好！我是PersonalAI，有什么可以帮你的吗？", "is_chat": True}
            
            # 否则作为控制指令处理
            print("🎯 作为控制指令处理")
            
            # 1. 分解指令为步骤
            steps = await self._decompose_instruction(instruction)
            
            if not steps:
                return {"success": False, "error": "无法分解指令"}
            
            print(f"📋 分解为 {len(steps)} 个步骤")
            
            # 2. 执行每个步骤
            results = []
            for i, step in enumerate(steps, 1):
                print(f"\n🔄 执行步骤 {i}/{len(steps)}: {step.get('description', '')}")
                result = await self._execute_step(step)
                results.append(result)
                
                if not result.get('success'):
                    # 步骤失败，尝试修复
                    print(f"⚠️ 步骤 {i} 失败，尝试修复...")
                    fixed_step = await self._fix_failed_step(step, result, instruction)
                    if fixed_step:
                        result = await self._execute_step(fixed_step)
                        results.append(result)
                
                await asyncio.sleep(0.5)  # 步骤间等待
            
            # 3. 总结执行结果
            summary = await self._summarize_execution(results, instruction)
            
            self.thinking = False
            return {
                "success": True,
                "steps": len(steps),
                "results": results,
                "summary": summary
            }
            
        except Exception as e:
            self.thinking = False
            print(f"❌ 执行出错: {e}")
            import traceback
            traceback.print_exc()
            return {"success": False, "error": str(e)}
    
    def _is_pure_chat(self, instruction: str) -> bool:
        """检查是否是纯聊天指令"""
        chat_keywords = ['你好', '嗨', 'hello', 'hi', '在吗', '你是谁', '你能做什么', 
                        '谢谢', '再见', '拜拜', '早上好', '下午好', '晚上好']
        
        instruction_lower = instruction.lower()
        
        # 如果指令很短且包含问候语，认为是聊天
        if len(instruction) < 20:
            for keyword in chat_keywords:
                if keyword in instruction_lower:
                    return True
        
        # 如果以问号结尾且包含疑问词，可能是聊天
        if instruction.endswith('？') or instruction.endswith('?'):
            question_words = ['什么', '谁', '哪里', '怎么', '为什么', '多少', '吗', '呢']
            for word in question_words:
                if word in instruction:
                    return True
        
        return False
    
    async def _decompose_instruction(self, instruction: str) -> List[Dict]:
        """让DeepSeek将复杂指令分解为可执行步骤（带上下文）"""
        # 获取屏幕信息
        try:
            from utils.screenshot import ScreenshotTool
            screenshot = ScreenshotTool()
            screen_size = screenshot.get_screen_size()
            active_window = screenshot.get_active_window()
        except:
            screen_size = (1920, 1080)
            active_window = {'title': '未知'}
        
        # 获取对话上下文
        context = ""
        if hasattr(self, 'conversation_memory'):
            context = self.conversation_memory.get_conversation_context(5)
        
        prompt = f'''
        你是一个可以直接控制电脑的AI助手。
        
        【对话历史】
        {context}
        
        【当前指令】
        {instruction}
        
        请将当前指令分解为可执行步骤...
        
    系统状态:
    - 屏幕分辨率: {screen_size[0]}x{screen_size[1]}
    - 当前活动窗口: {active_window.get('title', '未知')}
    
    可用操作:
    - launch: 启动软件 (参数: software)
    - click: 点击位置或元素 (参数: x, y 或 text)
    - type: 输入文字 (参数: text)
    - hotkey: 按下快捷键 (参数: keys)
    - wait: 等待 (参数: seconds)
    - get_screen_text: 获取屏幕文字
    - get_selected_text: 获取选中文字
    - copy_to_clipboard: 复制到剪贴板
    - paste_from_clipboard: 从剪贴板粘贴
    
    重要提示:
    - "演示结果"表示结束学习任务，不要理解为"演示结果"（演示某个软件）
    - "演示结束"表示结束学习任务，不要理解为打开软件
    - 仔细区分"演示"和"打开"的含义
    - 如果指令是"演示结果"或"演示结束"，应该返回空步骤列表
    
    用户指令: {instruction}
    
    重要要求:
    1. 对于需要搜索资料的任务，必须按照以下流程：
       - 打开Edge浏览器
       - 在地址栏输入搜索关键词
       - 按回车键搜索
       - 等待搜索结果加载
       - 选择合适的搜索结果并点击
       - 选择并复制相关内容
       - 打开Word或WPS
       - 新建文档
       - 粘贴复制的内容
    2. 每个步骤只做一件事
    3. 使用可用的操作类型
    4. 提供详细的参数
    5. 考虑系统状态和实际可行性
    
    请以JSON格式返回步骤列表，格式如下:
    {{
        "steps": [
            {{
                "action": "launch",
                "params": {{
                    "software": "edge"
                }},
                "description": "打开Edge浏览器"
            }},
            {{
                "action": "wait",
                "params": {{
                    "seconds": 3
                }},
                "description": "等待浏览器加载"
            }},
            {{
                "action": "click",
                "params": {{
                    "x": 500,
                    "y": 100
                }},
                "description": "点击地址栏"
            }},
            {{
                "action": "type",
                "params": {{
                    "text": "北京大学介绍"
                }},
                "description": "输入搜索关键词"
            }},
            {{
                "action": "hotkey",
                "params": {{
                    "keys": ["enter"]
                }},
                "description": "按回车键搜索"
            }},
            {{
                "action": "wait",
                "params": {{
                    "seconds": 2
                }},
                "description": "等待搜索结果加载"
            }},
            {{
                "action": "click",
                "params": {{
                    "text": "北京大学"
                }},
                "description": "点击搜索结果"
            }},
            {{
                "action": "wait",
                "params": {{
                    "seconds": 2
                }},
                "description": "等待页面加载"
            }},
            {{
                "action": "hotkey",
                "params": {{
                    "keys": ["ctrl", "a"]
                }},
                "description": "全选内容"
            }},
            {{
                "action": "hotkey",
                "params": {{
                    "keys": ["ctrl", "c"]
                }},
                "description": "复制内容"
            }},
            {{
                "action": "launch",
                "params": {{
                    "software": "word"
                }},
                "description": "打开Word"
            }},
            {{
                "action": "wait",
                "params": {{
                    "seconds": 3
                }},
                "description": "等待Word加载"
            }},
            {{
                "action": "hotkey",
                "params": {{
                    "keys": ["ctrl", "n"]
                }},
                "description": "新建文档"
            }},
            {{
                "action": "click",
                "params": {{
                    "x": 500,
                    "y": 500
                }},
                "description": "点击文档区域"
            }},
            {{
                "action": "hotkey",
                "params": {{
                    "keys": ["ctrl", "v"]
                }},
                "description": "粘贴内容"
            }}
        ]
    }}
    
    只返回JSON，不要其他说明。'''
        
        response = await self.api.call_api(prompt)
        
        if not response.get('success'):
            return []
        
        try:
            # 解析JSON响应
            result_text = response.get('result', '{}')
            
            # 提取JSON部分
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result_text = json_match.group(0)
            
            result = json.loads(result_text)
            steps = result.get('steps', [])
            
            # 验证步骤格式
            valid_steps = []
            for step in steps:
                if 'action' in step and 'params' in step:
                    valid_steps.append(step)
            
            return valid_steps
            
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            return []
        except Exception as e:
            print(f"分解指令错误: {e}")
            return []
    
    async def _execute_step(self, step: Dict) -> Dict:
        """执行单个步骤"""
        action = step.get('action')
        params = step.get('params', {})
        
        try:
            if action == 'launch':
                software = params.get('software', '')
                success = self.launcher.launch(software)
                # 等待软件加载完成
                await asyncio.sleep(3)
                # 确保窗口在前台
                if hasattr(self, 'window_manager') and self.window_manager:
                    try:
                        self.window_manager.activate_window(software)
                        await asyncio.sleep(0.5)
                    except:
                        pass
                return {"success": success, "action": action, "result": f"启动{software}"}
            
            elif action == 'click':
                if 'x' in params and 'y' in params:
                    success = self.mouse.click(int(params['x']), int(params['y']))
                    if success:
                        return {"success": True, "action": action, "result": f"点击坐标({params['x']}, {params['y']})"}
                    else:
                        return {"success": False, "action": action, "error": "点击失败"}
                elif 'text' in params:
                    clicked = await self._click_by_text(params['text'])
                    if clicked:
                        return {"success": True, "action": action, "result": f"点击文字: {params['text']}"}
                    else:
                        success = self.mouse.click(500, 500)
                        if success:
                            return {"success": True, "action": action, "result": "尝试点击默认位置"}
                        else:
                            return {"success": False, "action": action, "error": "点击失败"}
                else:
                    success = self.mouse.click()
                    if success:
                        return {"success": True, "action": action, "result": "点击当前位置"}
                    else:
                        return {"success": False, "action": action, "error": "点击失败"}
            
            elif action == 'type':
                text = params.get('text', '')
                # 确保窗口在前台
                if hasattr(self, 'window_manager') and self.window_manager:
                    try:
                        self.window_manager.activate_window('word')
                        await asyncio.sleep(0.3)
                    except:
                        pass
                # 点击文档区域确保焦点
                click_success = self.mouse.click(500, 500)
                if not click_success:
                    return {"success": False, "action": action, "error": "点击失败"}
                await asyncio.sleep(0.2)
                type_success = self.mouse.type_text(text)
                if type_success:
                    return {"success": True, "action": action, "result": f"输入文字: {text}"}
                else:
                    return {"success": False, "action": action, "error": "输入失败"}
            
            elif action == 'hotkey':
                keys = params.get('keys', [])
                if isinstance(keys, str):
                    keys = keys.split('+')
                success = self.mouse.hotkey(*keys)
                if success:
                    return {"success": True, "action": action, "result": f"按下快捷键: {'+'.join(keys)}"}
                else:
                    return {"success": False, "action": action, "error": "快捷键失败"}
            
            elif action == 'wait':
                seconds = params.get('seconds', 1)
                await asyncio.sleep(seconds)
                return {"success": True, "action": action, "result": f"等待{seconds}秒"}
            
            elif action == 'get_screen_text':
                text = await self._get_screen_text()
                return {"success": True, "action": action, "data": text, "result": f"获取到{len(text)}字符"}
            
            elif action == 'get_selected_text':
                text = await self._get_selected_text()
                return {"success": True, "action": action, "data": text, "result": f"获取到选中文字: {text[:50]}..."}
            
            elif action == 'copy_to_clipboard':
                text = params.get('text', '')
                await self._copy_to_clipboard(text)
                return {"success": True, "action": action, "result": "已复制到剪贴板"}
            
            elif action == 'paste_from_clipboard':
                await self._paste_from_clipboard()
                return {"success": True, "action": action, "result": "已从剪贴板粘贴"}
            
            elif action == 'press':
                key = params.get('key', '')
                self.mouse.press_key(key)
                return {"success": True, "action": action, "result": f"按下{key}"}
            
            else:
                return {"success": False, "action": action, "error": f"未知操作: {action}"}
                
        except Exception as e:
            return {"success": False, "action": action, "error": str(e)}
    
    async def _click_by_text(self, text: str) -> bool:
        """通过文字点击"""
        try:
            from vision.ocr_engine import OCREngine
            from utils.screenshot import ScreenshotTool
            
            screenshot = ScreenshotTool()
            img = screenshot.capture_full()
            
            ocr = OCREngine()
            results = ocr.recognize_text(img)
            
            for r in results:
                if text.lower() in r['text'].lower():
                    self.mouse.click(r['center'][0], r['center'][1])
                    return True
            
            return False
        except:
            return False
    
    async def _fix_failed_step(self, failed_step: Dict, result: Dict, original_instruction: str) -> Optional[Dict]:
        """让DeepSeek修复失败的步骤"""
        prompt = f'''上一步执行失败了，请提供修复方案。

原指令: {original_instruction}
失败步骤: {json.dumps(failed_step, ensure_ascii=False)}
错误信息: {result.get('error', '未知错误')}

请返回修复后的步骤（JSON格式）:
{{
    "action": "...",
    "params": {{...}},
    "description": "..."
}}

如果无法修复，返回 {{"fixable": false}}。'''
        
        response = await self.api.call_api(prompt)
        
        if response.get('success'):
            try:
                result_text = response.get('result', '{}')
                json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
                if json_match:
                    result_text = json_match.group(0)
                
                fixed = json.loads(result_text)
                if fixed.get('fixable') is False:
                    return None
                return fixed
            except:
                return None
        
        return None
    
    async def _summarize_execution(self, results: List[Dict], instruction: str) -> str:
        """总结执行结果"""
        success_count = sum(1 for r in results if r.get('success'))
        total_count = len(results)
        
        prompt = f'''请总结任务执行情况。

原指令: {instruction}
执行步骤数: {total_count}
成功步骤数: {success_count}

请用一句话总结执行情况。'''
        
        response = await self.api.call_api(prompt)
        if response.get('success'):
            return response.get('result', '')
        
        return f"执行完成，{success_count}/{total_count}步成功"
    
    async def _search_info(self, keyword: str) -> str:
        """在线搜索信息"""
        if not keyword:
            return ""
        
        prompt = f'''请提供关于 "{keyword}" 的简要介绍，大约100字左右。
内容包括：基本介绍、主要特点、重要意义。'''
        
        response = await self.api.call_api(prompt)
        if response.get('success'):
            return response.get('result', '')
        return f"关于{keyword}的简要介绍..."
    
    async def _summarize_info(self, content: str, summary_type: str = "detailed") -> str:
        """AI总结资料
        summary_type: "detailed" - 详细总结, "brief" - 简要总结, "key_points" - 要点总结
        """
        if not content:
            return ""
        
        if summary_type == "detailed":
            prompt = f'''请对以下内容进行详细总结，包括主要内容、关键信息和重要结论：

{content}

总结要求：
1. 结构清晰，逻辑连贯
2. 突出重点内容
3. 保持客观中立
4. 语言流畅自然
5. 字数控制在300-500字之间'''
        elif summary_type == "brief":
            prompt = f'''请对以下内容进行简要总结，用简洁的语言概括核心内容：

{content}

总结要求：
1. 简洁明了
2. 抓住核心要点
3. 字数控制在100-200字之间'''
        else:  # key_points
            prompt = f'''请从以下内容中提取关键要点，列出3-5个最重要的信息：

{content}

要求：
1. 每个要点简洁明了
2. 突出核心信息
3. 使用列表格式'''
        
        response = await self.api.call_api(prompt)
        if response.get('success'):
            return response.get('result', '')
        return "总结失败，请稍后重试..."
    
    async def _get_screen_text(self) -> str:
        """获取屏幕上的所有文字（使用OCR）"""
        try:
            from vision.ocr_engine import OCREngine
            from utils.screenshot import ScreenshotTool
            
            screenshot = ScreenshotTool()
            img = screenshot.capture_full()
            
            ocr = OCREngine()
            results = ocr.recognize_text(img)
            
            texts = [r['text'] for r in results if r.get('text')]
            return '\n'.join(texts)
            
        except Exception as e:
            print(f"OCR识别失败: {e}")
            return ""
    
    async def _get_selected_text(self) -> str:
        """获取当前选中的文字"""
        try:
            import pyperclip
            old_clip = pyperclip.paste()
            
            self.mouse.hotkey('ctrl', 'c')
            await asyncio.sleep(0.1)
            
            selected = pyperclip.paste()
            pyperclip.copy(old_clip)
            
            return selected
        except:
            return ""
    
    async def _copy_to_clipboard(self, text: str):
        """复制文字到剪贴板"""
        try:
            import pyperclip
            pyperclip.copy(text)
        except:
            pass
    
    async def _paste_from_clipboard(self):
        """粘贴剪贴板内容"""
        try:
            self.mouse.hotkey('ctrl', 'v')
        except:
            pass