# core/agent.py
# -*- coding: utf-8 -*-
import asyncio
import time
from typing import Dict, Any, Optional, List
from datetime import datetime

from .api_manager import APIManager, APIManagerUI
from .memory import MemorySystem
from .learning import LearningEngine
from .nlu import NaturalLanguageUnderstanding
from .deepseek_driver import DeepSeekDriver

# 控制模块
from control.mouse_keyboard import MouseKeyboard
from control.software_launcher import SoftwareLauncher
from control.window_manager import WindowManager
from control.word_controller import WordController

# 视觉模块
from vision.screen_parser import ScreenParser
from vision.element_recognizer import ElementRecognizer
from vision.ocr_engine import OCREngine

# 知识库模块
from knowledge.software_kb import SoftwareKnowledgeBase

# 学习模块
from learning.tutorial_learner import TutorialLearner
from learning.transfer_learner import TransferLearner
from learning.interactive_learner import InteractiveLearner

# 执行模块
from execution.adaptive_executor import AdaptiveExecutor
from execution.workflow_controller import WorkflowController

# 观察模块
from observation.recorder import OperationRecorder

# 工具模块
from utils.screenshot import ScreenshotTool
from utils.logger import Logger
from utils.config import Config

# 新引擎模块
from core.intention_engine import IntentionEngine
from core.exploration_engine import ExplorationEngine
from core.skill_engine import SkillEngine
from core.one_shot_learner import OneShotLearner

# 多模态视觉模块
from vision.multimodal_vision import MultimodalVision
from control.pixel_perfect_click import PixelPerfectClick
from planning.task_planner import TaskPlanner
from learning.action_recorder import ActionRecorder

# 探索模块（可选）
try:
    from exploration.ui_explorer import UIAutonomousExplorer
    from exploration.action_analyzer import ActionAnalyzer
    from exploration.workflow_learner import WorkflowLearner
    EXPLORATION_AVAILABLE = True
except ImportError as e:
    print(f"探索模块导入失败: {e}")
    EXPLORATION_AVAILABLE = False

class PersonalAIAgent:
    """
    增强版AI代理 - 整合所有模块
    """
    
    def __init__(self, user_id: str, api_key: Optional[str] = None):
        self.user_id = user_id
        self.logger = Logger(f"Agent_{user_id}")
        
        self.logger.info(f"🚀 初始化自进化AI代理: {user_id}")
        
        # ===== 第一步：先创建基础模块（不依赖其他模块）=====
        self.config = Config()
        
        # ===== 第二步：创建API管理器（最先创建）=====
        self.api_manager = APIManager()
        self.api_ui = APIManagerUI(self.api_manager)
        
        # ===== 第三步：创建记忆系统 =====
        self.memory = MemorySystem(user_id)
        self.learning_engine = LearningEngine(self.memory, self.api_manager)
        self.nlu = NaturalLanguageUnderstanding()
        
        # ===== 第四步：创建控制模块 =====
        self.mouse = MouseKeyboard()
        self.launcher = SoftwareLauncher()
        self.window_manager = WindowManager()
        self.word = WordController(self.mouse)
        
        # ===== 第五步：创建视觉模块 =====
        self.screen_parser = ScreenParser()
        self.element_recognizer = ElementRecognizer()
        self.ocr = OCREngine()
        self.screenshot = ScreenshotTool()
        
        # ===== 第六步：创建知识库 =====
        self.software_kb = SoftwareKnowledgeBase()
        
        # ===== 第七步：创建学习模块 =====
        self.tutorial_learner = TutorialLearner(self.api_manager)
        self.transfer_learner = TransferLearner(self.software_kb)
        
        # ===== 第八步：创建执行模块 =====
        self.executor = AdaptiveExecutor(self.memory, self.learning_engine, self.mouse)
        self.workflow = WorkflowController(self)
        
        # ===== 第九步：创建观察模块 =====
        self.recorder = OperationRecorder(self.memory)
        
        # ===== 第十步：创建交互式学习器 =====
        self.interactive_learner = InteractiveLearner(self.memory, self.recorder, self.api_manager)
        
        # ===== 第十一步：创建对话记忆（新增）=====
        try:
            from memory.conversation_memory import ConversationMemory
            self.conversation_memory = ConversationMemory(user_id)
        except ImportError:
            self.conversation_memory = None
            print("⚠️ 对话记忆模块不可用")
        
        # ===== 第十二步：创建DeepSeek控制器（新增）=====
        try:
            from core.deepseek_controller import DeepSeekController
            self.deepseek_controller = DeepSeekController(
                self.api_manager,
                self.mouse,
                self.launcher,
                self.window_manager
            )
        except ImportError:
            self.deepseek_controller = None
            print("⚠️ DeepSeek控制器不可用")
        
        # ===== 第十三步：创建DeepSeek驱动 =====
        self.deepseek = DeepSeekDriver(
            self.api_manager,
            self.mouse,
            self.launcher,
            self.window_manager
        )
        
        # ===== 第十四步：创建思考-行动循环 =====
        try:
            from core.think_act_loop import ThinkActLoop
            self.think_act_loop = ThinkActLoop(
                self.api_manager,
                self.mouse,
                self.element_recognizer
            )
        except ImportError as e:
            self.think_act_loop = None
            print(f"思考-行动循环模块不可用: {e}")
        
        # ===== 第十五步：创建探索模块（可选）=====
        if EXPLORATION_AVAILABLE:
            self.ui_explorer = UIAutonomousExplorer(
                self.mouse, 
                self.screenshot,
                self.ocr,
                self.element_recognizer,
                self.api_manager
            )
            self.action_analyzer = ActionAnalyzer(
                self.screenshot,
                self.ocr,
                self.api_manager
            )
            self.workflow_learner = WorkflowLearner(
                self.ui_explorer,
                self.action_analyzer,
                self.memory,
                self.api_manager
            )
        else:
            self.ui_explorer = None
            self.action_analyzer = None
            self.workflow_learner = None
        
        # ===== 第十五步：创建新引擎模块 =====
        self.intention_engine = IntentionEngine(self.api_manager)
        self.exploration_engine = ExplorationEngine(
            self.api_manager,
            self.mouse,
            self.element_recognizer
        )
        self.skill_engine = SkillEngine(
            self.api_manager,
            self.mouse,
            self.element_recognizer,
            self.exploration_engine,
            self.intention_engine
        )
        self.one_shot_learner = OneShotLearner(self.recorder, self.api_manager)
        
        # ===== 第十六步：创建多模态视觉模块（最关键）=====
        self.multimodal_vision = MultimodalVision(self.api_manager)
        self.pixel_perfect_click = PixelPerfectClick(
            self.multimodal_vision,
            self.ocr
        )
        self.task_planner = TaskPlanner(
            self.api_manager,
            self.multimodal_vision,
            self.screenshot
        )
        self.action_recorder = ActionRecorder(self.mouse, self.keyboard if hasattr(self, 'keyboard') else None)
        
        # ===== 第十七步：应用底层控制（后门模式，说明书驱动，不依赖视觉）=====
        try:
            from appctl import AppControlHub
            self.app_hub = AppControlHub()
            self.logger.info("✅ 应用控制层就绪（UIA 后门模式）")
        except Exception as e:
            self.app_hub = None
            self.logger.warning(f"应用控制层不可用: {e}")
        
        # ===== 状态管理 =====
        self.learning_mode = False
        self.last_command_time = time.time()
        
        self.logger.info(f"✅ 代理初始化完成，用户: {user_id}")
        self._show_system_status()
        
        # 记录启动问候
        if self.conversation_memory:
            self.conversation_memory.add_assistant_message("你好！我是PersonalAI，有什么可以帮你的吗？")

    def _show_system_status(self):
        """显示系统状态"""
        print("\n" + "="*60)
        print("📊 系统状态")
        print("="*60)
        print(f"用户ID: {self.user_id}")
        print(f"记忆系统: {self.memory.get_statistics()}")
        print(f"已学软件: {len(self.software_kb.list_software())}个")
        print(f"API状态: {len(self.api_manager.apis)}个配置")
        print("="*60)
    
    async def execute(self, instruction: str) -> Dict[str, Any]:
        """执行用户指令"""
        start_time = time.time()
        self.logger.info(f"📝 执行指令: {instruction}")
        
        # ===== 1. 系统命令 =====
        if instruction.startswith("/app"):
            if not self.app_hub:
                return {"success": False, "error": "应用控制层不可用（需要 uiautomation）"}
            return self.app_hub.handle(instruction[4:].strip())
        if instruction.startswith("应用控制"):
            if not self.app_hub:
                return {"success": False, "error": "应用控制层不可用（需要 uiautomation）"}
            return self.app_hub.handle(instruction[4:].strip())
        if instruction == "状态":
            return self._show_status()
        elif instruction == "帮助":
            return self._show_help()
        elif instruction == "开始学习":
            return self._start_learning()
        elif instruction == "停止学习":
            return self._stop_learning()
        elif instruction == "对话历史":
            return self._show_conversation_history()
        elif instruction.startswith("思考执行"):
            # 使用思考-行动循环执行复杂任务
            if self.think_act_loop:
                task = instruction.replace("思考执行", "").strip()
                return await self.think_act_loop.execute(task)
            else:
                return {"success": False, "error": "思考-行动循环模块不可用"}
        
        # ===== 1.5 说明书优先：已核准的控件级能力直接执行，不进入截图/OCR 链路 =====
        if self.app_hub:
            try:
                hit = self.app_hub.try_natural(instruction)
                if hit and hit.get('success'):
                    return hit
            except Exception as e:
                self.logger.warning(f"应用控制层匹配失败: {e}")
        
        # ===== 2. 检查是否是技能调用 =====
        skill_result = await self._try_skill_execution(instruction)
        if skill_result.get('success'):
            return skill_result
        
        # ===== 3. 使用DeepSeek直接控制 =====
        if self.deepseek_controller:
            try:
                result = await self.deepseek_controller.execute(instruction)
                if result.get('success'):
                    return result
            except Exception as e:
                self.logger.warning(f"DeepSeek控制失败: {e}")
        
        # ===== 4. 使用意图理解 + 技能引擎 =====
        try:
            intention_result = await self.intention_engine.understand(instruction)
            
            if intention_result.get('intent') != 'unknown':
                # 使用技能引擎执行
                skill_result = await self.skill_engine.execute(instruction)
                if skill_result.get('success'):
                    return skill_result
        except Exception as e:
            self.logger.warning(f"意图理解失败: {e}")
        
        # ===== 5. 使用传统方式执行 =====
        return await self._execute_traditional(instruction)
    
    async def _execute_traditional(self, instruction: str) -> Dict[str, Any]:
        """传统执行方式"""
        # 使用NLU解析
        parsed = self.nlu.parse(instruction)
        
        if parsed['intent'] == 'open_app' or parsed['intent'] == 'write_in_word':
            return await self._handle_software_operation(parsed)
        elif parsed['intent'] == 'search_and_summary':
            return await self._handle_knowledge_query(parsed)
        elif parsed['intent'] == 'learning':
            return await self._handle_learning(parsed)
        else:
            # 使用DeepSeek驱动
            return await self.deepseek.execute(instruction)
    
    async def _try_skill_execution(self, instruction: str) -> Dict[str, Any]:
        """尝试执行技能"""
        # 检查是否有匹配的技能
        for skill_name in self.skill_engine.list_skills():
            if skill_name.lower() in instruction.lower():
                return await self.skill_engine.execute(skill_name)
        return {"success": False}
    
    def _show_status(self) -> Dict[str, Any]:
        """显示状态"""
        return {
            "success": True,
            "result": {
                "用户ID": self.user_id,
                "记忆系统": self.memory.get_statistics(),
                "已学软件": len(self.software_kb.list_software()),
                "API状态": f"{len(self.api_manager.apis)}个配置"
            }
        }
    
    def _show_help(self) -> Dict[str, Any]:
        """显示帮助"""
        help_text = """
可用命令:
  状态 - 显示系统状态
  帮助 - 显示此帮助信息
  开始学习 - 开始观察学习模式
  停止学习 - 停止学习模式
  对话历史 - 显示对话历史
  思考执行 <任务> - 使用AI思考-行动循环执行复杂任务
  /app help - 应用底层控制（插件+说明书，不靠视觉识别）
  exit - 退出程序

其他:
  直接输入指令，AI会尝试执行
        """
        return {"success": True, "result": help_text}
    
    def _start_learning(self) -> Dict[str, Any]:
        """开始学习模式"""
        self.learning_mode = True
        return {"success": True, "result": "开始学习模式已启动，我会观察您的操作"}
    
    def _stop_learning(self) -> Dict[str, Any]:
        """停止学习模式"""
        self.learning_mode = False
        return {"success": True, "result": "学习模式已停止"}
    
    def _show_conversation_history(self) -> Dict[str, Any]:
        """显示对话历史"""
        if self.conversation_memory:
            history = self.conversation_memory.get_recent_messages(10)
            return {"success": True, "result": history}
        return {"success": False, "error": "对话记忆不可用"}
    
    async def _handle_software_operation(self, parsed: Dict) -> Dict[str, Any]:
        """处理软件操作"""
        intent = parsed.get('intent')
        params = parsed.get('params', {})
        
        if intent == 'open_app':
            software = params.get('content', 'word')
            success = self.launcher.launch(software)
            return {"success": success, "result": f"{'成功' if success else '失败'}打开{software}"}
        elif intent == 'write_in_word':
            content = params.get('content', '')
            # 这里可以添加写入Word的逻辑
            return {"success": True, "result": f"准备在Word中写入: {content}"}
        
        return {"success": False, "error": f"不支持的操作: {intent}"}
    
    async def _handle_knowledge_query(self, parsed: Dict) -> Dict[str, Any]:
        """处理知识查询"""
        params = parsed.get('params', {})
        software = params.get('content', '')
        info = self.software_kb.get_software_info(software)
        
        if info:
            return {"success": True, "result": info}
        return {"success": False, "error": f"未找到{software}的信息"}
    
    async def _handle_learning(self, parsed: Dict) -> Dict[str, Any]:
        """处理学习请求"""
        return {"success": True, "result": "学习功能已启动"}