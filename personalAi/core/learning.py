# core/learning.py
import asyncio
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import numpy as np

class LearningEngine:
    """
    学习引擎 - 从经验中学习优化
    """
    
    def __init__(self, memory_system, llm=None):
        self.memory = memory_system
        self.llm = llm
        self.learning_log = []
        self.success_patterns = []
        
    async def learn_from_interaction(self, instruction: str, actions: List[Dict], result: Dict):
        """
        从一次交互中学习
        """
        success = result.get('success', False)
        
        # 1. 记录到记忆系统
        if hasattr(self.memory, 'learn_from_interaction'):
            self.memory.learn_from_interaction(instruction, actions, success)
        
        # 2. 分析执行过程
        analysis = await self._analyze_execution(instruction, actions, result)
        
        # 3. 如果失败，学习教训
        if not success:
            lessons = await self._learn_from_failure(instruction, actions, result)
            self.learning_log.append({
                "type": "failure_lesson",
                "instruction": instruction,
                "lessons": lessons,
                "timestamp": datetime.now()
            })
        
        # 4. 如果成功，提炼模式
        else:
            pattern = await self._extract_success_pattern(instruction, actions)
            if pattern:
                self.success_patterns.append(pattern)
                self.learning_log.append({
                    "type": "success_pattern",
                    "instruction": instruction,
                    "pattern": pattern,
                    "timestamp": datetime.now()
                })
        
        return analysis
    
    async def _analyze_execution(self, instruction: str, actions: List[Dict], result: Dict) -> Dict:
        """分析执行过程"""
        analysis = {
            "instruction": instruction,
            "action_count": len(actions),
            "success": result.get('success', False),
            "timestamp": datetime.now().isoformat(),
            "key_moments": self._identify_key_moments(actions)
        }
        
        # 如果有LLM，进行深度分析
        if self.llm and hasattr(self.llm, 'ainvoke'):
            prompt = f"""
            分析以下操作序列的执行效果：
            
            指令: {instruction}
            操作步骤: {json.dumps(actions, ensure_ascii=False, indent=2)}
            结果: {'成功' if result.get('success') else '失败'}
            错误信息: {result.get('error', '无')}
            
            请分析：
            1. 哪些步骤执行得好？
            2. 哪些步骤可以优化？
            3. 整体执行效率如何？
            """
            
            try:
                llm_analysis = await self.llm.ainvoke(prompt)
                analysis["llm_insights"] = llm_analysis
            except:
                pass
        
        return analysis
    
    def _identify_key_moments(self, actions: List[Dict]) -> List[Dict]:
        """识别关键操作时刻"""
        key_moments = []
        
        for i, action in enumerate(actions):
            # 识别重要的操作类型
            if action.get('type') in ['click', 'type', 'launch']:
                # 判断是否为关键操作
                importance = self._calculate_importance(action)
                if importance > 0.7:
                    key_moments.append({
                        "index": i,
                        "action": action,
                        "importance": importance,
                        "reason": "关键操作点"
                    })
        
        return key_moments
    
    def _calculate_importance(self, action: Dict) -> float:
        """计算操作的重要性"""
        base_importance = 0.5
        
        # 根据操作类型调整
        if action.get('type') == 'launch':
            base_importance += 0.3  # 打开软件很重要
        elif action.get('type') == 'click' and '保存' in str(action.get('element', '')):
            base_importance += 0.2  # 保存操作很重要
        
        # 根据上下文调整（可以扩展）
        return min(base_importance, 1.0)
    
    async def _learn_from_failure(self, instruction: str, actions: List[Dict], result: Dict) -> List[str]:
        """从失败中学习"""
        lessons = []
        
        # 分析失败原因
        error_msg = result.get('error', '').lower()
        
        if 'not found' in error_msg or '找不到' in error_msg:
            lessons.append("需要先确认目标元素是否存在")
            lessons.append("可以尝试用其他方式定位元素")
        
        elif 'timeout' in error_msg or '超时' in error_msg:
            lessons.append("操作可能需要更长的等待时间")
            lessons.append("可以分步执行，增加延时")
        
        elif 'permission' in error_msg or '权限' in error_msg:
            lessons.append("需要管理员权限，可以尝试以管理员身份运行")
        
        # 通用学习
        lessons.append(f"失败的操作序列共有{len(actions)}步")
        
        # 如果有LLM，进行深度分析
        if self.llm and hasattr(self.llm, 'ainvoke'):
            prompt = f"""
            以下操作执行失败，请分析原因并给出改进建议：
            
            指令: {instruction}
            操作步骤: {json.dumps(actions, ensure_ascii=False, indent=2)}
            错误: {result.get('error', '未知错误')}
            
            请给出具体的改进建议。
            """
            
            try:
                llm_suggestions = await self.llm.ainvoke(prompt)
                lessons.append(f"AI建议: {llm_suggestions}")
            except:
                pass
        
        return lessons
    
    async def _extract_success_pattern(self, instruction: str, actions: List[Dict]) -> Optional[Dict]:
        """从成功经验中提取可复用的模式"""
        
        # 识别任务类型
        task_type = self._identify_task_type(instruction)
        
        # 提取关键步骤（去除细节，保留核心）
        core_steps = []
        for action in actions:
            # 简化动作描述
            simplified = {
                "type": action.get('type'),
                "target": self._simplify_target(action)
            }
            if simplified not in core_steps:
                core_steps.append(simplified)
        
        pattern = {
            "task_type": task_type,
            "core_steps": core_steps,
            "original_instruction": instruction,
            "action_count": len(actions),
            "created_at": datetime.now().isoformat(),
            "success_rate": 1.0,
            "use_count": 1
        }
        
        return pattern
    
    def _identify_task_type(self, instruction: str) -> str:
        """识别任务类型"""
        instruction_lower = instruction.lower()
        
        if '打开' in instruction_lower or '启动' in instruction_lower:
            return '软件启动'
        elif '搜索' in instruction_lower or '查找' in instruction_lower:
            return '信息检索'
        elif '保存' in instruction_lower:
            return '文件保存'
        elif '复制' in instruction_lower or '粘贴' in instruction_lower:
            return '编辑操作'
        elif '创建' in instruction_lower or '新建' in instruction_lower:
            return '创建文件'
        else:
            return '通用任务'
    
    def _simplify_target(self, action: Dict) -> str:
        """简化操作目标描述"""
        if 'element' in action:
            element = action['element']
            if isinstance(element, dict):
                return element.get('text', element.get('type', 'unknown'))
            return str(element)
        elif 'window' in action:
            return action['window']
        else:
            return action.get('type', 'unknown')
    
    def get_relevant_patterns(self, instruction: str) -> List[Dict]:
        """获取相关的成功模式"""
        task_type = self._identify_task_type(instruction)
        
        relevant = []
        for pattern in self.success_patterns:
            if pattern['task_type'] == task_type:
                relevant.append(pattern)
        
        return relevant
    
    def get_learning_summary(self) -> Dict:
        """获取学习总结"""
        try:
            # 从记忆系统获取统计
            memory_stats = self.memory.get_statistics() if hasattr(self.memory, 'get_statistics') else {}
            
            # 统计学习日志
            total_learnings = len(self.learning_log)
            success_patterns = len(self.success_patterns)
            
            # 按类型统计模式
            patterns_by_type = {}
            for pattern in self.success_patterns:
                task_type = pattern.get('task_type', '通用')
                patterns_by_type[task_type] = patterns_by_type.get(task_type, 0) + 1
            
            # 获取最近的学习记录
            recent_learnings = []
            for item in self.learning_log[-5:]:
                recent_learnings.append({
                    "type": item.get('type', '未知'),
                    "instruction": item.get('instruction', ''),
                    "timestamp": item.get('timestamp', '')
                })
            
            return {
                "total_learnings": total_learnings,
                "success_patterns": success_patterns,
                "patterns_by_type": patterns_by_type,
                "recent_learnings": recent_learnings,
                "memory_stats": memory_stats
            }
            
        except Exception as e:
            print(f"获取学习总结失败: {e}")
            return {
                "total_learnings": 0,
                "success_patterns": 0,
                "patterns_by_type": {},
                "recent_learnings": [],
                "memory_stats": {}
            }
    
    def _count_patterns_by_type(self) -> Dict:
        """按类型统计模式数量"""
        counts = {}
        for pattern in self.success_patterns:
            task_type = pattern['task_type']
            counts[task_type] = counts.get(task_type, 0) + 1
        return counts
    
    def learn_from_nlu_success(self, original: str, intent: str, params: Dict):
        """从成功的NLU理解中学习"""
        if not hasattr(self, 'nlu_patterns'):
            self.nlu_patterns = []
        
        # 记录这个命令模式
        self.nlu_patterns.append({
            "original": original,
            "intent": intent,
            "params": params,
            "success_count": 1,
            "timestamp": datetime.now().isoformat()
        })
        
        # 记录到学习日志
        self.learning_log.append({
            "type": "nlu_success",
            "original": original,
            "intent": intent,
            "params": params,
            "timestamp": datetime.now()
        })
        
        return True
    
    def get_nlu_patterns(self) -> List[Dict]:
        """获取学习到的NLU模式"""
        if not hasattr(self, 'nlu_patterns'):
            self.nlu_patterns = []
        return self.nlu_patterns