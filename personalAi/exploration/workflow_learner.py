# exploration/workflow_learner.py
import time
import json
from typing import Dict, List

class WorkflowLearner:
    """
    工作流学习器 - AI学习如何完成一个完整任务
    """
    
    def __init__(self, explorer, analyzer, memory, api_manager):
        self.explorer = explorer
        self.analyzer = analyzer
        self.memory = memory
        self.api = api_manager
        self.workflows = []
    
    async def learn_workflow(self, task_description: str):
        """
        让AI自己摸索如何完成一个任务
        比如："如何保存文档"、"如何插入图片"
        """
        print(f"\n[学习] 开始学习任务: {task_description}")
        
        # 1. AI先生成一个探索计划
        plan = await self._generate_exploration_plan(task_description)
        
        # 2. 执行计划，记录每一步
        steps = []
        for i, action in enumerate(plan.get('actions', [])):
            print(f"  [步骤 {i+1}] {action.get('description', '执行操作')}")
            step_result = await self._execute_action(action)
            steps.append(step_result)
            
            if step_result.get('success'):
                print(f"    ✅ 成功")
            else:
                print(f"    ❌ 失败: {step_result.get('error', '未知错误')}")
        
        # 3. 生成可重用的工作流
        workflow = {
            "task": task_description,
            "steps": steps,
            "learned_at": time.time(),
            "success_rate": sum(1 for s in steps if s.get('success')) / max(len(steps), 1)
        }
        
        self.workflows.append(workflow)
        
        # 4. 保存到记忆系统
        if hasattr(self.memory, 'remember_habit'):
            self.memory.remember_habit(
                context=f"任务_{task_description}",
                action={"type": "workflow", "steps": steps}
            )
        
        print(f"\n[完成] 学习任务结束，记录了 {len(steps)} 个步骤")
        return workflow
    
    async def _generate_exploration_plan(self, task: str) -> Dict:
        """生成探索计划"""
        prompt = f'''
        你要学习如何完成这个任务: "{task}"
        
        请规划一系列探索动作，例如:
        1. 先打开什么菜单
        2. 点击什么按钮
        3. 输入什么内容
        
        输出JSON格式:
        {{
            "actions": [
                {{
                    "type": "click",
                    "target": "文件菜单",
                    "description": "点击文件菜单"
                }},
                {{
                    "type": "click",
                    "target": "保存",
                    "description": "点击保存按钮"
                }}
            ]
        }}
        '''
        
        response = await self.api.call_api(prompt)
        if response.get('success'):
            try:
                json_str = self._extract_json(response['result'])
                if json_str:
                    return json.loads(json_str)
            except:
                pass
        
        # 默认返回空计划
        return {"actions": []}
    
    def _extract_json(self, text):
        """从文本中提取JSON"""
        import re
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        return json_match.group() if json_match else None
    
    async def _execute_action(self, action: Dict) -> Dict:
        """执行单个探索动作"""
        # 简化实现
        return {
            "success": True,
            "action": action,
            "description": action.get('description', ''),
            "timestamp": time.time()
        }