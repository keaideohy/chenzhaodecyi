# core/exploration_engine.py
"""
自主探索引擎 - AI自己探索如何完成任务
"""
import json
import time
from typing import Dict, List

class ExplorationEngine:
    def __init__(self, api, mouse, vision):
        self.api = api
        self.mouse = mouse
        self.vision = vision
        self.exploration_history = []
    
    async def explore(self, intention: Dict) -> List[Dict]:
        """
        自主探索如何完成任务
        """
        print(f"🔍 探索如何完成: {intention['intent']}")
        
        # 1. 让AI规划探索路径
        prompt = f"""
任务: {intention['intent']}
步骤: {intention['steps']}

你需要自己探索如何完成这个任务。请规划一个探索方案：
1. 先尝试什么？
2. 如果失败，尝试什么？
3. 怎么知道成功了？
4. 怎么知道失败了？

输出JSON：
{{
    "attempts": [
        {{
            "action": "尝试1的描述",
            "method": "click/type/launch/...",
            "target": "目标",
            "success_check": "怎么知道成功了"
        }}
    ]
}}
"""
        
        try:
            response = await self.api.call_api(prompt)
            plan = json.loads(response['result'])
            
            # 2. 执行探索
            results = []
            for attempt in plan.get('attempts', []):
                print(f"  🔄 尝试: {attempt['action']}")
                
                # 执行尝试
                result = await self._try_action(attempt)
                
                # 检查是否成功
                success = await self._check_success(attempt.get('success_check', ''))
                
                if success:
                    print(f"  ✅ 成功！找到了方法")
                    results.append(attempt)
                    break
                else:
                    print(f"  ❌ 失败，继续尝试")
                    time.sleep(0.5)  # 短暂等待
            
            return results
        except Exception as e:
            print(f"  ⚠️ 探索出错: {e}")
            return []
    
    async def _try_action(self, attempt: Dict) -> bool:
        """尝试一个动作"""
        method = attempt.get('method', '')
        target = attempt.get('target', '')
        
        try:
            if method == 'click':
                # 尝试点击
                pos = await self.vision.find_element(target)
                if pos:
                    self.mouse.click(pos[0], pos[1])
                    return True
            
            elif method == 'type':
                # 尝试输入文字
                self.mouse.type_text(target)
                return True
            
            elif method == 'press':
                # 尝试按键
                self.mouse.press_key(target)
                return True
            
            elif method == 'launch':
                # 尝试打开软件 - 这里需要 launcher
                # 暂时返回 False，实际使用时传入 launcher
                print(f"    ℹ️ 需要启动软件: {target}")
                return False
            
            elif method == 'hotkey':
                # 尝试组合键
                keys = target.split('+')
                self.mouse.hotkey(*keys)
                return True
            
            elif method == 'wait':
                # 等待
                seconds = float(target) if target else 1.0
                time.sleep(seconds)
                return True
            
            elif method == 'scroll':
                # 滚动
                lines = int(target) if target else 3
                self.mouse.scroll(lines)
                return True
        
        except Exception as e:
            print(f"    ⚠️ 动作执行失败: {e}")
        
        return False
    
    async def _check_success(self, condition: str) -> bool:
        """检查是否成功"""
        if not condition:
            return False
        
        try:
            # 截图让AI判断
            screenshot = self.vision.capture()
            
            prompt = f"屏幕上是否{condition}？回答是或否，只回答一个字" 
            response = await self.api.call_vision(screenshot, prompt)
            
            result = response.get('answer', '').strip().lower()
            return result in ['是', 'yes', 'true', '成功', 'success']
        except Exception as e:
            print(f"    ⚠️ 成功检查失败: {e}")
            return False
    
    def record_exploration(self, intention: str, attempts: List[Dict], success: bool):
        """记录探索历史"""
        self.exploration_history.append({
            "intention": intention,
            "attempts": attempts,
            "success": success,
            "timestamp": time.time()
        })
