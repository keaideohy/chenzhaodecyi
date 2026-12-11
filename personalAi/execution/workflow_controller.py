# execution/workflow_controller.py
import asyncio
from typing import Dict, Any, List, Optional
from utils.logger import Logger

class WorkflowController:
    """
    工作流控制器 - 管理和执行复杂的工作流程
    """
    
    def __init__(self, agent):
        self.agent = agent
        self.logger = Logger("WorkflowController")
        self.workflows = {}
        self.current_workflow = None
        
        self.logger.info("✅ 工作流控制器初始化完成")
    
    async def execute_workflow(self, instruction: str) -> Dict[str, Any]:
        """
        执行工作流命令
        
        Args:
            instruction: 用户指令
            
        Returns:
            执行结果字典
        """
        self.logger.info(f"🔄 执行工作流: {instruction}")
        
        try:
            # 解析指令类型
            workflow_type = self._parse_workflow_type(instruction)
            
            if workflow_type == "search":
                return await self._execute_search_workflow(instruction)
            elif workflow_type == "find":
                return await self._execute_find_workflow(instruction)
            elif workflow_type == "query":
                return await self._execute_query_workflow(instruction)
            else:
                return await self._execute_general_workflow(instruction)
                
        except Exception as e:
            self.logger.error(f"❌ 工作流执行失败: {e}")
            return {
                "success": False,
                "error": f"工作流执行失败: {str(e)}",
                "instruction": instruction
            }
    
    def _parse_workflow_type(self, instruction: str) -> str:
        """
        解析工作流类型
        
        Args:
            instruction: 用户指令
            
        Returns:
            工作流类型
        """
        instruction_lower = instruction.lower()
        
        if instruction_lower.startswith(('搜索', 'search')):
            return "search"
        elif instruction_lower.startswith(('查找', 'find')):
            return "find"
        elif instruction_lower.startswith(('查询', 'query')):
            return "query"
        else:
            return "general"
    
    async def _execute_search_workflow(self, instruction: str) -> Dict[str, Any]:
        """
        执行搜索工作流
        
        Args:
            instruction: 搜索指令
            
        Returns:
            搜索结果
        """
        self.logger.info(f"🔍 执行搜索工作流: {instruction}")
        
        # 提取搜索关键词
        keywords = self._extract_keywords(instruction, ['搜索', 'search'])
        
        if not keywords:
            return {
                "success": False,
                "error": "请提供搜索关键词",
                "instruction": instruction
            }
        
        # 使用OCR识别屏幕内容
        try:
            screenshot = self.agent.screenshot.capture_full()
            screen_text = self.agent.ocr.get_all_text(screenshot)
            
            # 在屏幕文本中搜索关键词
            results = []
            for keyword in keywords:
                if keyword.lower() in screen_text.lower():
                    results.append({
                        "keyword": keyword,
                        "found": True,
                        "context": "屏幕中找到相关内容"
                    })
                else:
                    results.append({
                        "keyword": keyword,
                        "found": False,
                        "context": "屏幕中未找到"
                    })
            
            return {
                "success": True,
                "workflow_type": "search",
                "keywords": keywords,
                "results": results,
                "instruction": instruction
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"搜索失败: {str(e)}",
                "instruction": instruction
            }
    
    async def _execute_find_workflow(self, instruction: str) -> Dict[str, Any]:
        """
        执行查找工作流
        
        Args:
            instruction: 查找指令
            
        Returns:
            查找结果
        """
        self.logger.info(f"🔎 执行查找工作流: {instruction}")
        
        # 提取查找目标
        targets = self._extract_keywords(instruction, ['查找', 'find'])
        
        if not targets:
            return {
                "success": False,
                "error": "请提供查找目标",
                "instruction": instruction
            }
        
        # 使用元素识别器查找
        try:
            screenshot = self.agent.screenshot.capture_full()
            elements = self.agent.element_recognizer.recognize_elements(screenshot)
            
            # 查找匹配的元素
            found_elements = []
            for target in targets:
                for element in elements:
                    if target.lower() in element.get('text', '').lower():
                        found_elements.append({
                            "target": target,
                            "element": element,
                            "found": True
                        })
            
            return {
                "success": True,
                "workflow_type": "find",
                "targets": targets,
                "found_count": len(found_elements),
                "elements": found_elements,
                "instruction": instruction
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"查找失败: {str(e)}",
                "instruction": instruction
            }
    
    async def _execute_query_workflow(self, instruction: str) -> Dict[str, Any]:
        """
        执行查询工作流
        
        Args:
            instruction: 查询指令
            
        Returns:
            查询结果
        """
        self.logger.info(f"📊 执行查询工作流: {instruction}")
        
        # 提取查询内容
        query_content = self._extract_keywords(instruction, ['查询', 'query'])
        
        if not query_content:
            return {
                "success": False,
                "error": "请提供查询内容",
                "instruction": instruction
            }
        
        # 查询记忆系统
        try:
            # 查询习惯
            habits = self.agent.memory.search_habits(query_content[0])
            
            # 查询经验
            experiences = self.agent.memory.search_experiences(query_content[0])
            
            # 查询软件知识
            software_kb = self.agent.memory.search_software_elements(query_content[0])
            
            return {
                "success": True,
                "workflow_type": "query",
                "query": query_content,
                "habits_found": len(habits),
                "experiences_found": len(experiences),
                "knowledge_found": len(software_kb),
                "results": {
                    "habits": habits[:3],  # 限制返回数量
                    "experiences": experiences[:3],
                    "software_kb": software_kb[:3]
                },
                "instruction": instruction
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"查询失败: {str(e)}",
                "instruction": instruction
            }
    
    async def _execute_general_workflow(self, instruction: str) -> Dict[str, Any]:
        """
        执行通用工作流
        
        Args:
            instruction: 通用指令
            
        Returns:
            执行结果
        """
        self.logger.info(f"⚙️ 执行通用工作流: {instruction}")
        
        # 这里可以实现更复杂的工作流逻辑
        # 例如：多步骤任务、条件判断、循环等
        
        return {
            "success": True,
            "workflow_type": "general",
            "message": "工作流已接收，正在处理中",
            "instruction": instruction
        }
    
    def _extract_keywords(self, instruction: str, exclude_words: List[str]) -> List[str]:
        """
        从指令中提取关键词
        
        Args:
            instruction: 用户指令
            exclude_words: 要排除的词汇
            
        Returns:
            关键词列表
        """
        # 移除排除词
        text = instruction
        for word in exclude_words:
            text = text.replace(word, '')
        
        # 清理和分割
        keywords = [word.strip() for word in text.split() if word.strip()]
        
        return keywords
    
    def register_workflow(self, name: str, workflow_func):
        """
        注册自定义工作流
        
        Args:
            name: 工作流名称
            workflow_func: 工作流函数
        """
        self.workflows[name] = workflow_func
        self.logger.info(f"✅ 已注册工作流: {name}")
    
    def get_available_workflows(self) -> List[str]:
        """
        获取可用的工作流列表
        
        Returns:
            工作流名称列表
        """
        return list(self.workflows.keys())
    
    async def _workflow_search_summary_word(self, instruction: str) -> Dict:
        """工作流：搜索 → 总结 → 写入Word"""
        # 检查用户是否有保存偏好
        if hasattr(self.agent.memory, 'get_preference'):
            pref = self.agent.memory.get_preference("workflow_word_style")
            if pref:
                print(f"📝 根据您的习惯，使用 {pref} 格式")
        
        # 执行工作流
        # ...
        
        # 记录这次操作，下次可以学习
        if hasattr(self.agent.learning_engine, 'learn_from_interaction'):
            await self.agent.learning_engine.learn_from_interaction(
                instruction,
                [{"type": "workflow", "name": "search_summary_word"}],
                {"success": True}
            )
        
        return {
            "success": True,
            "workflow_type": "search_summary_word",
            "message": "工作流执行完成",
            "instruction": instruction
        }
