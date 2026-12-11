# core/think_act_loop.py
"""
思考-行动循环 - AI每次思考后行动，再思考下一步
"""
import asyncio
from typing import Dict, Any

# 导入新的ActionMapping和ActionExecutor
from knowledge.action_mapping import ActionMapping, ActionExecutor


class ThinkActLoop:
    def __init__(self, api, mouse, vision=None):
        self.api = api
        self.mouse = mouse
        self.vision = vision
        self.action_mapping = ActionMapping()
        self.action_executor = ActionExecutor(mouse)
        self.max_iterations = 10
    
    async def execute(self, instruction: str) -> Dict[str, Any]:
        """
        思考-行动循环执行
        """
        print(f"开始思考如何执行: {instruction}")
        
        # 当前状态
        state = {
            "instruction": instruction,
            "history": [],
            "current_step": 0,
            "screen_before": None
        }
        
        for i in range(self.max_iterations):
            print(f"\n思考第 {i+1} 步...")
            
            # 1. 获取当前屏幕（如果有视觉模块）
            screenshot = None
            if self.vision and hasattr(self.vision, 'capture_full'):
                try:
                    screenshot = self.vision.capture_full()
                except:
                    pass
            
            # 2. 让AI决定下一步做什么
            next_action = await self._think_next(state, screenshot)
            
            if next_action.get('done'):
                print("任务完成")
                return {"success": True, "steps": i+1}
            
            if not next_action.get('action'):
                print("AI无法决定下一步")
                break
            
            # 3. 执行动作
            print(f"执行: {next_action.get('description', '未知操作')}")
            result = await self._act(next_action)
            
            # 4. 记录结果
            state['history'].append({
                "thought": next_action.get('thought'),
                "action": next_action['action'],
                "result": result,
                "success": result.get('success')
            })
            
            # 5. 等待界面变化
            await asyncio.sleep(1)
            
            # 6. 如果失败，让AI分析原因
            if not result.get('success'):
                fix = await self._analyze_failure(state, next_action, result)
                if fix:
                    print(f"尝试修复: {fix.get('description', '修复操作')}")
                    await self._act(fix)
        
        return {"success": False, "error": "达到最大尝试次数"}
    
    async def _think_next(self, state: Dict, screenshot) -> Dict:
        """让AI思考下一步"""
        
        # 获取操作指南
        guide = self.action_mapping.get_full_guide(state['instruction'])
        
        # 获取最近的历史
        recent = state['history'][-3:] if state['history'] else []
        
        prompt = f"""
任务: {state['instruction']}

操作指南:
{guide}

已完成步骤:
{chr(10).join([f"{h['thought']} -> 结果: {'成功' if h['success'] else '失败'}" for h in recent])}

请决定下一步做什么。如果需要点击，请给出坐标。如果需要输入，请给出文字。

输出JSON:
{{
    "thought": "你的思考过程",
    "action": "click/type/launch/press/hotkey/scroll/wait/done",
    "params": {{
        "x": "坐标X（如果是click）",
        "y": "坐标Y（如果是click）",
        "text": "输入的文字（如果是type）",
        "key": "按键名（如果是press）",
        "keys": ["键1", "键2"],
        "seconds": "等待秒数（如果是wait）",
        "software": "软件名（如果是launch）"
    }},
    "description": "这一步做什么",
    "done": false
}}
"""
        
        response = await self.api.call_api(prompt)
        
        if response.get('success'):
            try:
                import json
                import re
                json_match = re.search(r'\{.*\}', response['result'], re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass
        
        return {"action": "wait", "params": {"seconds": 1}, "description": "等待"}
    
    async def _act(self, action: Dict) -> Dict:
        """执行动作"""
        action_type = action.get('action')
        params = action.get('params', {})
        
        # 使用ActionExecutor执行动作
        return self.action_executor.execute(action_type, params)
    
    async def _analyze_failure(self, state: Dict, action: Dict, result: Dict) -> Dict:
        """分析失败原因，给出修复方案"""
        prompt = f"""
任务: {state['instruction']}

执行动作: {action['action']} {action.get('params')}
执行结果: {result.get('error', '失败')}

请分析失败原因，并给出修复方案。

输出JSON:
{{
    "thought": "失败原因分析",
    "action": "修复动作",
    "params": {{}},
    "description": "修复说明"
}}
"""
        
        response = await self.api.call_api(prompt)
        if response.get('success'):
            try:
                import json
                import re
                json_match = re.search(r'\{.*\}', response['result'], re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass
        
        return None
