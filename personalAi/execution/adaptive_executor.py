# execution/adaptive_executor.py
import asyncio
import time
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

class AdaptiveExecutor:
    """
    自适应执行器 - 能根据历史经验优化执行策略
    """
    
    def __init__(self, memory_system, experience_learner, controller=None):
        self.memory = memory_system
        self.learner = experience_learner
        self.controller = controller
        self.execution_history = []
        self.current_plan = None
        
    async def execute(self, instruction: str, context: Optional[Dict] = None) -> Dict:
        """
        执行指令，并自适应优化
        """
        start_time = time.time()
        
        # 1. 检索相关经验
        habits = []
        experiences = []
        patterns = []
        
        # 安全地获取记忆
        try:
            if hasattr(self.memory, 'search_habits'):
                habits = self.memory.search_habits(instruction)
        except:
            pass
        
        try:
            if hasattr(self.memory, 'search_experiences'):
                experiences = self.memory.search_experiences(instruction)
        except:
            pass
        
        try:
            if hasattr(self.memory, 'get_patterns'):
                patterns = self.memory.get_patterns()
        except:
            pass
        
        # 合并记忆
        relevant_memories = []
        if habits:
            relevant_memories.extend(habits)
        if experiences:
            relevant_memories.extend(experiences)
        
        print(f"📚 找到 {len(habits)} 条相关习惯")
        print(f"📚 找到 {len(experiences)} 条相关经验")
        print(f"💡 找到 {len(patterns)} 个成功模式")
        
        # 2. 生成执行计划
        plan = await self._generate_plan(
            instruction, 
            relevant_memories, 
            patterns,
            context
        )
        
        self.current_plan = plan
        print(f"📋 执行计划: {plan.get('description', '')}")
        
        # 3. 执行计划
        actions = []
        success = True
        error_msg = ""
        
        try:
            for step in plan.get('steps', []):
                action = await self._execute_step(step)
                actions.append(action)
                
                # 根据经验动态调整
                if not action.get('success', True):
                    # 遇到问题，尝试调整
                    adjusted = await self._adjust_plan(step, action)
                    if adjusted:
                        actions.append(adjusted)
        except Exception as e:
            success = False
            error_msg = str(e)
        
        # 4. 记录执行结果
        result = {
            "success": success,
            "error": error_msg,
            "actions": actions,
            "duration": time.time() - start_time
        }
        
        # 5. 学习经验
        try:
            if hasattr(self.learner, 'learn_from_execution'):
                await self.learner.learn_from_execution(instruction, actions, result)
        except:
            pass
        
        # 6. 记录历史
        self.execution_history.append({
            "instruction": instruction,
            "result": result,
            "timestamp": datetime.now()
        })
        
        return result
    
    async def _generate_plan(self, instruction: str, memories: List, patterns: List, context: Optional[Dict]) -> Dict:
        """生成执行计划"""
        
        # 如果有成功模式，优先参考
        if patterns:
            best_pattern = patterns[0] if patterns else None
            if best_pattern:
                steps = self._pattern_to_steps(best_pattern, instruction)
                description = f"基于{best_pattern.get('type', '通用')}的成功模式"
            else:
                steps = self._instruction_to_steps(instruction)
                description = "根据指令生成的计划"
        else:
            # 否则基于指令生成
            steps = self._instruction_to_steps(instruction)
            description = "根据指令生成的计划"
        
        # 融入用户习惯
        if memories:
            steps = self._incorporate_habits(steps, memories)
            description += "，并融入了用户习惯"
        
        return {
            "description": description,
            "steps": steps,
            "created_at": datetime.now().isoformat()
        }
    
    def _pattern_to_steps(self, pattern: Dict, instruction: str) -> List[Dict]:
        """将模式转换为具体步骤"""
        steps = []
        pattern_data = pattern.get('data', {})
        
        if isinstance(pattern_data, dict):
            core_steps = pattern_data.get('core_steps', [])
            for core_step in core_steps:
                step = {
                    "type": core_step.get('type', 'unknown'),
                    "target": core_step.get('target', ''),
                    "description": f"执行{core_step.get('type', '')}操作",
                    "expected_duration": 2.0
                }
                steps.append(step)
        
        return steps
    
    def _instruction_to_steps(self, instruction: str) -> List[Dict]:
        """从指令生成步骤（简单实现）"""
        instruction_lower = instruction.lower()
        steps = []
        
        if '打开' in instruction_lower:
            software = instruction_lower.replace('打开', '').strip()
            steps.append({
                "type": "launch",
                "target": software,
                "description": f"打开{software}",
                "expected_duration": 3.0
            })
        
        if '搜索' in instruction_lower:
            import re
            match = re.search(r'搜索(.*?)(?:并|$)', instruction_lower)
            if match:
                keyword = match.group(1).strip()
                steps.append({
                    "type": "search",
                    "target": keyword,
                    "description": f"搜索{keyword}",
                    "expected_duration": 5.0
                })
        
        if '保存' in instruction_lower:
            steps.append({
                "type": "save",
                "description": "保存文件",
                "expected_duration": 2.0
            })
        
        # 如果没有匹配到任何操作，返回一个默认步骤
        if not steps:
            steps.append({
                "type": "chat",
                "description": f"处理指令: {instruction}",
                "expected_duration": 1.0
            })
        
        return steps
    
    def _incorporate_habits(self, steps: List[Dict], habits: List[Dict]) -> List[Dict]:
        """将用户习惯融入步骤"""
        for habit in habits:
            habit_action = habit.get('action', {})
            if habit_action and isinstance(habit_action, dict):
                # 在适当位置插入习惯操作
                steps.append({
                    "type": "habit",
                    "action": habit_action,
                    "description": f"习惯性操作: {habit_action.get('description', '')}",
                    "expected_duration": 1.0
                })
        return steps
    
    async def _execute_step(self, step: Dict) -> Dict:
        """执行单个步骤"""
        start_time = time.time()
        result = {
            "step": step,
            "success": True,
            "start_time": start_time
        }
        
        try:
            if step['type'] == 'launch' and self.controller:
                # 调用控制器打开软件
                if hasattr(self.controller, 'launch'):
                    self.controller.launch(step.get('target', ''))
            elif step['type'] == 'search':
                # 执行搜索
                await asyncio.sleep(1)  # 模拟
            elif step['type'] == 'save':
                # 执行保存
                await asyncio.sleep(0.5)  # 模拟
            elif step['type'] == 'habit':
                # 执行习惯操作
                await asyncio.sleep(0.3)  # 模拟
            elif step['type'] == 'chat':
                # 聊天类型，直接返回成功
                pass
            
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        result['duration'] = time.time() - start_time
        return result
    
    async def _adjust_plan(self, failed_step: Dict, action_result: Dict) -> Optional[Dict]:
        """根据失败调整计划"""
        print(f"⚠️ 步骤失败，尝试调整: {failed_step}")
        
        # 简单重试
        adjusted = failed_step.copy()
        adjusted['retry'] = True
        adjusted['description'] = f"重试: {failed_step.get('description', '')}"
        
        return adjusted
    
    def get_statistics(self) -> Dict:
        """获取执行统计"""
        if not self.execution_history:
            return {"message": "暂无执行历史"}
        
        total = len(self.execution_history)
        success = sum(1 for h in self.execution_history if h['result'].get('success'))
        
        avg_duration = 0
        if total > 0:
            avg_duration = sum(h['result'].get('duration', 0) for h in self.execution_history) / total
        
        return {
            "total_executions": total,
            "success_rate": f"{(success/total)*100:.1f}%",
            "average_duration": f"{avg_duration:.2f}秒",
            "recent_executions": self.execution_history[-3:]
        }