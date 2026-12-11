# core/agent.py - NLU集成版本
import asyncio
import time
from typing import Dict, Any, Optional, List
from datetime import datetime

from .api_manager import APIManager, APIManagerUI
from .memory import MemorySystem
from .learning import LearningEngine
from .nlu import NaturalLanguageUnderstanding

# 控制模块
from control.mouse_keyboard import MouseKeyboard
from control.software_launcher import SoftwareLauncher
from control.window_manager import WindowManager

# 视觉模块
from vision.screen_parser import ScreenParser
from vision.element_recognizer import ElementRecognizer
from vision.ocr_engine import OCREngine

# 知识库模块
from knowledge.software_kb import SoftwareKnowledgeBase

# 学习模块
from learning.tutorial_learner import TutorialLearner
from learning.transfer_learner import TransferLearner

# 执行模块
from execution.adaptive_executor import AdaptiveExecutor
from execution.workflow_controller import WorkflowController

# 观察模块
from observation.recorder import OperationRecorder

# 工具模块
from utils.screenshot import ScreenshotTool
from utils.logger import Logger
from utils.config import Config

class PersonalAIAgent:
    """
    增强版AI代理 - 整合所有模块，包含NLU功能
    """
    
    def __init__(self, user_id: str, api_key: Optional[str] = None):
        self.user_id = user_id
        self.logger = Logger(f"Agent_{user_id}")
        
        self.logger.info(f"🚀 初始化自进化AI代理: {user_id}")
        
        # ===== 核心模块 =====
        self.config = Config()
        self.api_manager = APIManager()
        self.api_ui = APIManagerUI(self.api_manager)
        self.memory = MemorySystem(user_id)
        self.learning_engine = LearningEngine(self.memory, self.api_manager)
        self.nlu = NaturalLanguageUnderstanding()
        
        # ===== 控制模块 =====
        self.mouse = MouseKeyboard()
        self.launcher = SoftwareLauncher()
        self.window_manager = WindowManager()
        
        # ===== 视觉模块 =====
        self.screen_parser = ScreenParser()
        self.element_recognizer = ElementRecognizer()
        self.ocr = OCREngine()
        self.screenshot = ScreenshotTool()
        
        # ===== 知识库模块 =====
        self.software_kb = SoftwareKnowledgeBase()
        
        # ===== 学习模块 =====
        self.tutorial_learner = TutorialLearner(self.api_manager)
        self.transfer_learner = TransferLearner(self.software_kb)
        
        # ===== 执行模块 =====
        self.executor = AdaptiveExecutor(self.memory, self.learning_engine, self.mouse)
        self.workflow = WorkflowController(self)
        
        # ===== 观察模块 =====
        self.recorder = OperationRecorder(self.memory)
        
        # ===== 状态管理 =====
        self.learning_mode = False
        self.last_command_time = time.time()
        
        self.logger.info(f"✅ 代理初始化完成，用户: {user_id}")
        self._show_system_status()
    
    def _show_system_status(self):
        """显示系统状态"""
        print("\n" + "="*60)
        print("📊 系统状态")
        print("="*60)
        print(f"用户ID: {self.user_id}")
        print(f"记忆系统: {self.memory.get_statistics()}")
        print(f"已学软件: {len(self.software_kb.list_software())}个")
        print(f"API状态: {len(self.api_manager.apis)}个配置")
        print(f"NLU模式: 已启用")
        print("="*60)
    
    async def execute(self, instruction: str) -> Dict[str, Any]:
        """执行用户指令"""
        start_time = time.time()
        self.logger.info(f"📝 执行指令: {instruction}")
        
        # ===== 1. 先尝试匹配固定命令 =====
        if instruction == "状态":
            return self._show_status()
        
        elif instruction == "帮助":
            return self._show_help()
        
        # ===== 2. 学习模式命令 =====
        elif instruction == "开始学习":
            return self._start_learning()
        
        elif instruction == "结束学习":
            return await self._stop_learning()
        
        elif instruction == "学习总结":
            return self._get_learning_summary()
        
        # ===== 3. 查看学习成果的命令 =====
        elif instruction == "查看习惯":
            return self._view_habits()
        
        elif instruction == "查看模式":
            return self._view_patterns()
        
        elif instruction == "查看知识":
            return self._view_knowledge()
        
        # ===== 4. API管理命令 =====
        elif instruction.startswith('/api'):
            return await self._handle_api_command(instruction)
        
        # ===== 5. 软件控制命令 =====
        elif instruction.startswith(('打开', '启动', '运行')):
            return await self._handle_launch_command(instruction)
        
        elif instruction.startswith(('关闭', '退出')):
            return await self._handle_close_command(instruction)
        
        # ===== 6. 鼠标控制命令 =====
        elif instruction.startswith(('点击', '单击', '双击')):
            return await self._handle_click_command(instruction)
        
        elif instruction.startswith(('移动', '移到')):
            return await self._handle_move_command(instruction)
        
        elif instruction.startswith(('拖拽', '拖动')):
            return await self._handle_drag_command(instruction)
        
        # ===== 7. 键盘控制命令 =====
        elif instruction.startswith(('输入', '打字', '键入')):
            return await self._handle_type_command(instruction)
        
        elif instruction.startswith(('按', '按下')):
            return await self._handle_hotkey_command(instruction)
        
        # ===== 8. 窗口控制命令 =====
        elif instruction.startswith(('激活', '切换到')):
            return await self._handle_window_activate_command(instruction)
        
        elif instruction.startswith(('最小化', '最大化', '还原')):
            return await self._handle_window_state_command(instruction)
        
        # ===== 9. 截图命令 =====
        elif instruction.startswith(('截图', '截屏')):
            return await self._handle_screenshot_command(instruction)
        
        # ===== 10. 学习新知识 =====
        elif instruction.startswith(('学习教程', '学习视频')):
            return await self._handle_learn_command(instruction)
        
        # ===== 11. 如果没有匹配固定命令，使用NLU理解 =====
        understanding = self.nlu.understand(instruction)
        
        if understanding["intent"] != "unknown" and understanding["confidence"] > 0.6:
            self.logger.info(f"🧠 NLU理解: {understanding}")
            return await self._handle_nlu_intent(understanding, instruction)
        
        # ===== 12. 如果NLU也没理解，交给复杂任务处理器 =====
        return await self._handle_complex_task(instruction)
    
    async def _handle_nlu_intent(self, understanding: Dict, original: str) -> Dict:
        """处理NLU理解的意图"""
        intent = understanding["intent"]
        params = understanding["params"]
        
        if intent == "open_word":
            success = self.launcher.launch("word")
            return {"success": success, "result": "Word已打开" if success else "打开失败"}
        
        elif intent == "write_in_word":
            content = params.get("content", "")
            if content:
                # 确保Word是打开的
                success = self.launcher.launch("word")
                if success:
                    await asyncio.sleep(2)
                    
                    # 点击文档区域
                    self.mouse.click(500, 500)
                    await asyncio.sleep(0.5)
                    
                    # 输入内容
                    self.mouse.type_text(content)
                    
                    # 学习这个命令
                    self.nlu.learn_command(original, intent, {"content": content})
                    
                    return {"success": True, "result": f"已在Word中写入: {content}"}
            
            return {"success": False, "error": "无法在Word中写入"}
        
        elif intent == "open_and_write":
            content = params.get("content", "")
            if content:
                # 打开Word
                success = self.launcher.launch("word")
                if success:
                    await asyncio.sleep(2)
                    
                    # 新建文档
                    self.mouse.hotkey('ctrl', 'n')
                    await asyncio.sleep(1)
                    
                    # 输入内容
                    self.mouse.type_text(content)
                    
                    # 学习这个命令
                    self.nlu.learn_command(original, intent, {"content": content})
                    
                    return {"success": True, "result": f"已打开Word并写入: {content}"}
            
            return {"success": False, "error": "无法打开Word并写入"}
        
        elif intent == "search_and_summary":
            keyword = params.get("content", "")
            if keyword:
                result = await self.workflow._workflow_search_summary_word(original)
                return result
        
        elif intent == "save_file":
            filename = params.get("filename", "")
            self.mouse.hotkey('ctrl', 's')
            await asyncio.sleep(1)
            return {"success": True, "result": f"已保存: {filename}"}
        
        elif intent == "close_app":
            self.mouse.hotkey('alt', 'f4')
            await asyncio.sleep(1)
            return {"success": True, "result": "应用已关闭"}
        
        elif intent == "click":
            x = params.get("x", 0)
            y = params.get("y", 0)
            self.mouse.click(x, y)
            return {"success": True, "result": f"已点击 ({x}, {y})"}
        
        elif intent == "type":
            content = params.get("content", "")
            self.mouse.type_text(content)
            return {"success": True, "result": f"已输入: {content}"}
        
        elif intent == "move_mouse":
            x = params.get("x", 0)
            y = params.get("y", 0)
            self.mouse.move_to(x, y)
            return {"success": True, "result": f"鼠标已移动到 ({x}, {y})"}
        
        # 其他意图处理...
        
        return {"success": False, "error": f"无法处理意图: {intent}"}
    
    def _show_help(self) -> Dict:
        """显示帮助"""
        help_text = """
📚 可用命令:

【系统命令】
  状态          - 查看系统状态
  帮助          - 显示此帮助
  开始学习      - 进入学习模式
  结束学习      - 结束学习模式
  学习总结      - 查看学习成果
  查看习惯      - 查看学到的习惯
  查看模式      - 查看成功模式
  查看知识      - 查看软件知识

【智能命令】（NLU支持）
  打开Word      - 启动Word
  在Word中写[内容] - 在Word中输入文字
  打开Word并写[内容] - 打开Word并输入文字
  搜索[关键词]并总结 - 搜索并总结资料
  保存[文件名]   - 保存文件
  关闭          - 关闭当前应用
  点击[x] [y]    - 点击指定坐标
  输入[内容]     - 输入文字
  移动[x] [y]    - 移动鼠标到坐标

【软件控制】
  打开 [软件]    - 启动软件 (如: 打开 notepad)
  关闭 [软件]    - 关闭软件

【鼠标控制】
  点击 [目标]    - 点击屏幕上的元素
  移动 [x] [y]   - 移动鼠标到坐标
  拖拽 [x1] [y1] [x2] [y2] - 拖拽鼠标

【键盘控制】
  输入 [文字]    - 输入文字
  按 [键]        - 按下按键 (如: 按 enter)
  按 [键1]+[键2] - 组合键 (如: 按 ctrl+s)

【窗口控制】
  激活 [窗口]    - 激活窗口
  最小化 [窗口]  - 最小化窗口
  最大化 [窗口]  - 最大化窗口

【其他】
  截图          - 截取当前屏幕
  学习教程 [URL] - 从教程学习
  /api menu     - API管理器
"""
        return {"success": True, "result": help_text}
    
    def _show_status(self) -> Dict:
        """显示状态"""
        memory_stats = self.memory.get_statistics()
        software_list = self.software_kb.list_software()
        nlu_patterns = self.nlu.get_learned_patterns()
        
        status = f"""
📊 当前状态
═══════════════════════════════
用户: {self.user_id}
运行时间: {time.time() - self.last_command_time:.0f}秒

【记忆系统】
  习惯: {memory_stats.get('habits', 0)}条
  经验: {memory_stats.get('experiences', 0)}条
  软件知识: {memory_stats.get('software_knowledge', 0)}条
  模式: {memory_stats.get('patterns', 0)}个

【NLU系统】
  学习模式: {len(nlu_patterns)}个

【软件知识库】
  已学软件: {', '.join(software_list) if software_list else '暂无'}

【学习模式】
  状态: {'开启' if self.learning_mode else '关闭'}

【API】
  当前API: {self.api_manager.current_api or '无'}
  可用API: {len(self.api_manager.apis)}个
"""
        return {"success": True, "result": status}
    
    def _start_learning(self) -> Dict:
        """开始学习模式"""
        self.learning_mode = True
        self.recorder.start_recording()
        return {"success": True, "result": "🧠 学习模式已开启，我会记录您的操作"}
    
    async def _stop_learning(self) -> Dict:
        """结束学习模式"""
        self.learning_mode = False
        operations = self.recorder.stop_recording()
        
        # 分析学到的内容
        for op in operations:
            await self.learning_engine.learn_from_interaction(
                "用户操作", [op], {"success": True}
            )
        
        return {
            "success": True, 
            "result": f"✅ 学习完成！记录了 {len(operations)} 步操作"
        }
    
    def _view_habits(self) -> Dict:
        """查看学到的习惯"""
        try:
            habits = self.memory.get_all_habits(limit=20)
            
            if not habits:
                return {"success": True, "result": "📭 还没有学到任何习惯"}
            
            result = "\n📋 已学到的习惯:\n" + "="*50 + "\n"
            for i, habit in enumerate(habits, 1):
                context = habit.get('context', '未知场景')
                action = habit.get('action', {})
                frequency = habit.get('frequency', 1)
                
                if isinstance(action, dict):
                    action_desc = action.get('description', str(action))
                else:
                    action_desc = str(action)
                
                result += f"{i}. 🔄 当{context}时\n"
                result += f"   执行: {action_desc}\n"
                result += f"   频率: {frequency}次\n\n"
            
            return {"success": True, "result": result}
            
        except Exception as e:
            return {"success": False, "error": f"查看习惯失败: {e}"}
    
    def _view_patterns(self) -> Dict:
        """查看成功模式"""
        try:
            patterns = self.memory.get_patterns()
            
            if not patterns:
                return {"success": True, "result": "📭 还没有学到任何成功模式"}
            
            result = "\n🎯 成功操作模式:\n" + "="*50 + "\n"
            for i, pattern in enumerate(patterns, 1):
                pattern_type = pattern.get('type', '通用')
                pattern_data = pattern.get('data', {})
                
                if isinstance(pattern_data, dict):
                    task_type = pattern_data.get('task_type', '未知')
                    steps = pattern_data.get('core_steps', [])
                else:
                    task_type = '未知'
                    steps = []
                
                result += f"{i}. 📊 模式类型: {pattern_type}\n"
                result += f"   任务类型: {task_type}\n"
                result += f"   核心步骤: {len(steps)}步\n"
                if steps:
                    for j, step in enumerate(steps, 1):
                        result += f"     {j}. {step.get('type', '')} - {step.get('target', '')}\n"
                result += "\n"
            
            return {"success": True, "result": result}
            
        except Exception as e:
            return {"success": False, "error": f"查看模式失败: {e}"}
    
    def _view_knowledge(self) -> Dict:
        """查看软件知识"""
        try:
            software_list = self.software_kb.list_software()
            
            if not software_list:
                return {"success": True, "result": "📭 还没有学到任何软件知识"}
            
            result = "\n💿 已学习的软件:\n" + "="*50 + "\n"
            for software in software_list:
                knowledge = self.software_kb.export_knowledge(software)
                elements = len(knowledge.get('elements', {}))
                shortcuts = len(knowledge.get('shortcuts', {}))
                workflows = len(knowledge.get('workflows', []))
                
                result += f"📦 {software}\n"
                result += f"   元素: {elements}个, 快捷键: {shortcuts}个, 工作流: {workflows}个\n"
                
                # 显示前3个元素
                if elements > 0:
                    result += "   常用元素: "
                    elem_names = list(knowledge.get('elements', {}).keys())[:3]
                    result += ", ".join(elem_names) + "\n"
                result += "\n"
            
            return {"success": True, "result": result}
            
        except Exception as e:
            return {"success": False, "error": f"查看知识失败: {e}"}
    
    def _get_learning_summary(self) -> Dict:
        """获取完整学习总结"""
        try:
            memory_stats = self.memory.get_statistics()
            learning_stats = self.learning_engine.get_learning_summary()
            nlu_patterns = self.nlu.get_learned_patterns()
            
            result = "\n📊 完整学习报告\n" + "="*50 + "\n"
            
            # 记忆统计
            result += "【记忆系统】\n"
            result += f"  习惯: {memory_stats.get('habits', 0)}条\n"
            result += f"  经验: {memory_stats.get('experiences', 0)}条\n"
            result += f"  软件知识: {memory_stats.get('software_knowledge', 0)}条\n"
            result += f"  模式: {memory_stats.get('patterns', 0)}个\n\n"
            
            # NLU统计
            result += "【NLU系统】\n"
            result += f"  学习命令: {len(nlu_patterns)}个\n\n"
            
            # 学习统计
            result += "【学习引擎】\n"
            result += f"  总学习次数: {learning_stats.get('total_learnings', 0)}次\n"
            result += f"  成功模式: {learning_stats.get('success_patterns', 0)}个\n\n"
            
            return {"success": True, "result": result}
            
        except Exception as e:
            return {"success": False, "error": f"获取学习总结失败: {e}"}
    
    async def _handle_api_command(self, instruction: str) -> Dict:
        """处理API命令"""
        cmd = instruction[4:].strip().lower()
        
        if cmd == 'menu' or cmd == '':
            self.api_ui.show_menu()
        elif cmd == 'list':
            self.api_ui.list_apis()
        elif cmd == 'add':
            self.api_ui.add_api()
        elif cmd == 'switch':
            self.api_ui.switch_api()
        elif cmd == 'test':
            self.api_ui.test_api()
        elif cmd == 'remove':
            self.api_ui.remove_api()
        else:
            print("\n📋 API命令帮助:")
            print("  /api menu   - 打开交互式管理菜单")
            print("  /api list   - 列出所有已配置的API")
            print("  /api add    - 添加新的API")
            print("  /api switch - 切换当前使用的API")
            print("  /api test   - 测试API连接")
            print("  /api remove - 删除API")
        
        return {"success": True}
    
    async def _handle_launch_command(self, instruction: str) -> Dict:
        """处理打开软件命令"""
        software_name = instruction
        for prefix in ['打开', '启动', '运行']:
            software_name = software_name.replace(prefix, '')
        software_name = software_name.strip()
        
        self.logger.info(f"尝试打开软件: {software_name}")
        
        success = self.launcher.launch(software_name)
        
        if success and self.learning_mode:
            self.recorder.record_launch(software_name)
        
        return {
            "success": success,
            "result": f"✅ 已打开 {software_name}" if success else f"❌ 无法打开 {software_name}"
        }
    
    async def _handle_close_command(self, instruction: str) -> Dict:
        """处理关闭软件命令"""
        window_name = instruction.replace('关闭', '').replace('退出', '').strip()
        
        if self.window_manager.close_window(window_name):
            return {"success": True, "result": f"✅ 已关闭: {window_name}"}
        else:
            return {"success": False, "error": f"❌ 无法关闭: {window_name}"}
    
    async def _handle_click_command(self, instruction: str) -> Dict:
        """处理点击命令"""
        target = instruction
        for prefix in ['点击', '单击', '双击']:
            target = target.replace(prefix, '')
        target = target.strip()
        
        self.logger.info(f"尝试点击: {target}")
        
        screenshot = self.screenshot.capture_full()
        text_elements = self.ocr.recognize_text(screenshot)
        ui_elements = self.element_recognizer.recognize_elements(screenshot)
        
        found = False
        
        for elem in text_elements:
            if target.lower() in elem['text'].lower():
                self.mouse.click(elem['center'][0], elem['center'][1])
                found = True
                break
        
        if not found:
            for elem in ui_elements:
                elem_text = elem.get('text', '')
                if target.lower() in str(elem_text).lower():
                    self.mouse.click(elem['center'][0], elem['center'][1])
                    found = True
                    break
        
        if found:
            if self.learning_mode:
                self.recorder.record_click(target)
            return {"success": True, "result": f"✅ 点击了 {target}"}
        else:
            return {"success": False, "error": f"❌ 找不到 {target}"}
    
    async def _handle_move_command(self, instruction: str) -> Dict:
        """处理移动鼠标命令"""
        parts = instruction.split()
        if len(parts) >= 3:
            try:
                x = int(parts[1])
                y = int(parts[2])
                self.mouse.move_to(x, y)
                return {"success": True, "result": f"🖱️ 移动到 ({x}, {y})"}
            except:
                pass
        return {"success": False, "error": "格式错误，示例: 移动 100 200"}
    
    async def _handle_drag_command(self, instruction: str) -> Dict:
        """处理拖拽命令"""
        parts = instruction.split()
        if len(parts) >= 5:
            try:
                x1, y1, x2, y2 = map(int, parts[1:5])
                self.mouse.drag(x1, y1, x2, y2)
                return {"success": True, "result": f"🖱️ 从 ({x1},{y1}) 拖拽到 ({x2},{y2})"}
            except:
                pass
        return {"success": False, "error": "格式错误，示例: 拖拽 100 200 300 400"}
    
    async def _handle_type_command(self, instruction: str) -> Dict:
        """处理输入命令"""
        text = instruction
        for prefix in ['输入', '打字', '键入']:
            text = text.replace(prefix, '')
        text = text.strip()
        
        self.mouse.type_text(text)
        return {"success": True, "result": f"✅ 已输入: {text}"}
    
    async def _handle_hotkey_command(self, instruction: str) -> Dict:
        """处理热键命令"""
        parts = instruction.split()
        if len(parts) >= 2:
            keys = parts[1:]
            if len(keys) == 2:
                self.mouse.hotkey(keys[0], keys[1])
            else:
                self.mouse.press_key(keys[0])
            return {"success": True, "result": f"✅ 已按下: {'+'.join(keys)}"}
        return {"success": False, "error": "格式错误，示例: 按 ctrl+s"}
    
    async def _handle_window_activate_command(self, instruction: str) -> Dict:
        """处理窗口激活命令"""
        window_name = instruction.replace('激活', '').replace('切换到', '').strip()
        
        if self.window_manager.activate_window(window_name):
            return {"success": True, "result": f"✅ 已激活: {window_name}"}
        else:
            return {"success": False, "error": f"❌ 无法激活: {window_name}"}
    
    async def _handle_window_state_command(self, instruction: str) -> Dict:
        """处理窗口状态命令"""
        parts = instruction.split()
        if len(parts) >= 2:
            action = parts[0]
            window_name = ' '.join(parts[1:])
            
            success = False
            if action == '最小化':
                success = self.window_manager.minimize_window(window_name)
            elif action == '最大化':
                success = self.window_manager.maximize_window(window_name)
            elif action == '还原':
                success = self.window_manager.restore_window(window_name)
            
            return {
                "success": success,
                "result": f"✅ 已{action}: {window_name}" if success else f"❌ 无法{action}: {window_name}"
            }
        return {"success": False, "error": "格式错误，示例: 最小化 notepad"}
    
    async def _handle_screenshot_command(self, instruction: str) -> Dict:
        """处理截图命令"""
        screenshot = self.screenshot.capture_full()
        filename = f"screenshot_{int(time.time())}.png"
        screenshot.save(filename)
        return {"success": True, "result": f"✅ 截图已保存: {filename}"}
    
    async def _handle_learn_command(self, instruction: str) -> Dict:
        """处理学习命令"""
        parts = instruction.split()
        if len(parts) >= 2:
            url = parts[1]
            topic = ' '.join(parts[2:]) if len(parts) > 2 else None
            
            knowledge = await self.tutorial_learner.learn_from_url(url, topic)
            return {
                "success": True,
                "result": f"📚 学习完成！学到了 {len(knowledge.get('steps', []))} 个步骤"
            }
        
        return {"success": False, "error": "请提供教程URL"}
    
    async def _handle_complex_task(self, instruction: str) -> Dict:
        """处理复杂任务 - 使用自适应执行器"""
        self.logger.info(f"🧠 复杂任务: {instruction}")
        
        habits = self.memory.search_habits(instruction)
        experiences = self.memory.search_experiences(instruction)
        patterns = self.memory.get_patterns()
        
        result = await self.executor.execute(instruction, {
            "habits": habits,
            "experiences": experiences,
            "patterns": patterns
        })
        
        if result.get('success'):
            await self.learning_engine.learn_from_interaction(
                instruction, 
                result.get('actions', []),
                result
            )
        
        if self.learning_mode:
            self.recorder.record_task(instruction, result)
        
        return result
