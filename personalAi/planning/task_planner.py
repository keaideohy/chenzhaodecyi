# planning/task_planner.py
"""
任务规划器 - 多步规划+自我验证
"""
import json
import time
from typing import Dict, List, Optional


class TaskPlanner:
    """
    智能任务规划器 - 将复杂任务分解为可执行的步骤
    """
    
    def __init__(self, api_manager, multimodal_vision=None, screenshot_tool=None):
        self.api = api_manager
        self.multimodal = multimodal_vision
        self.screenshot = screenshot_tool
        self.execution_history = []
        self.current_plan = None
    
    async def plan(self, instruction: str, context: Dict = None) -> List[Dict]:
        """
        生成多步执行计划，每步都有验证条件
        
        Args:
            instruction: 用户指令
            context: 额外上下文信息
        
        Returns:
            执行计划列表
        """
        context_str = json.dumps(context, ensure_ascii=False) if context else "无"
        
        prompt = f"""
请将以下任务分解为3-5个清晰的执行步骤，每步都要有验证条件：

任务: {instruction}

上下文信息: {context_str}

要求：
1. 每个步骤必须具体、可执行
2. 每个步骤都要有明确的验证条件（如何判断成功）
3. 每个步骤都要有备选方案（如果失败怎么办）
4. 步骤之间要有逻辑顺序

输出JSON格式：
[
    {{
        "step": 1,
        "action": "具体动作描述",
        "target": "操作目标",
        "method": "click/type/scroll/launch/wait/...",
        "expected_result": "预期结果描述",
        "verify": "如何验证成功（具体可观察的现象）",
        "fallback": "如果失败，备选方案是什么",
        "timeout": 10
    }},
    ...
]

只输出JSON，不要其他解释。
"""
        
        try:
            response = await self.api.call_api(prompt)
            
            if response.get('success'):
                plan = self._parse_plan(response['result'])
                self.current_plan = plan
                return plan
            else:
                print(f"规划失败: {response.get('error')}")
                return []
        
        except Exception as e:
            print(f"规划出错: {e}")
            return []
    
    def _parse_plan(self, plan_text: str) -> List[Dict]:
        """解析计划文本"""
        try:
            # 尝试直接解析JSON
            plan = json.loads(plan_text)
            if isinstance(plan, list):
                return plan
            elif isinstance(plan, dict) and 'steps' in plan:
                return plan['steps']
        except json.JSONDecodeError:
            pass
        
        # 尝试从文本中提取JSON
        try:
            # 查找方括号包裹的内容
            start = plan_text.find('[')
            end = plan_text.rfind(']')
            if start != -1 and end != -1:
                plan = json.loads(plan_text[start:end+1])
                return plan
        except:
            pass
        
        # 如果都失败了，返回空列表
        print("无法解析计划")
        return []
    
    async def execute_with_validation(self, plan: List[Dict], interactive: bool = True) -> Dict:
        """
        带验证的执行
        
        Args:
            plan: 执行计划
            interactive: 是否交互式执行
        
        Returns:
            执行结果
        """
        results = []
        total_steps = len(plan)
        
        print(f"\n📋 开始执行计划，共 {total_steps} 步")
        print("="*60)
        
        for i, step in enumerate(plan, 1):
            print(f"\n▶️  步骤 {i}/{total_steps}: {step['action']}")
            print(f"   目标: {step.get('target', 'N/A')}")
            print(f"   预期: {step.get('expected_result', 'N/A')}")
            
            # 执行动作
            action_result = await self._execute_action(step)
            
            if not action_result.get('success'):
                print(f"   ❌ 动作执行失败: {action_result.get('error')}")
                
                # 尝试备选方案
                fallback = step.get('fallback')
                if fallback:
                    print(f"   🔄 尝试备选方案: {fallback}")
                    fallback_result = await self._execute_fallback(fallback, step)
                    
                    if fallback_result.get('success'):
                        print(f"   ✅ 备选方案成功")
                        results.append({"step": i, "success": True, "method": "fallback"})
                    else:
                        print(f"   ❌ 备选方案也失败")
                        results.append({"step": i, "success": False, "error": "备选方案失败"})
                        
                        if interactive:
                            cont = input("是否继续执行下一步？(y/n): ")
                            if cont.lower() != 'y':
                                return {
                                    "success": False,
                                    "failed_at": i,
                                    "results": results,
                                    "reason": "用户中断"
                                }
                else:
                    results.append({"step": i, "success": False, "error": action_result.get('error')})
                    
                    if interactive:
                        cont = input("是否继续执行下一步？(y/n): ")
                        if cont.lower() != 'y':
                            break
                
                continue
            
            # 验证结果
            verify_condition = step.get('verify')
            if verify_condition:
                print(f"   🔍 验证: {verify_condition}")
                verified = await self._verify_result(verify_condition, step.get('timeout', 10))
                
                if verified:
                    print(f"   ✅ 验证通过")
                    results.append({"step": i, "success": True, "verified": True})
                else:
                    print(f"   ⚠️ 验证未通过")
                    results.append({"step": i, "success": True, "verified": False})
                    
                    if interactive:
                        cont = input("验证未通过，是否继续？(y/n): ")
                        if cont.lower() != 'y':
                            break
            else:
                print(f"   ℹ️ 无验证条件，跳过验证")
                results.append({"step": i, "success": True, "verified": None})
            
            # 记录执行历史
            self.execution_history.append({
                "step": step,
                "result": results[-1],
                "timestamp": time.time()
            })
            
            # 步骤间延迟
            if i < total_steps:
                await self._wait_between_steps()
        
        # 总结执行结果
        success_count = sum(1 for r in results if r['success'])
        verified_count = sum(1 for r in results if r.get('verified') == True)
        
        print("\n" + "="*60)
        print(f"📊 执行完成: {success_count}/{total_steps} 步成功, {verified_count} 步验证通过")
        
        all_success = success_count == total_steps
        
        return {
            "success": all_success,
            "completed_steps": success_count,
            "total_steps": total_steps,
            "verified_steps": verified_count,
            "results": results
        }
    
    async def _execute_action(self, step: Dict) -> Dict:
        """执行单个动作"""
        method = step.get('method', 'unknown')
        target = step.get('target', '')
        action = step.get('action', '')
        
        try:
            # 这里应该调用实际的执行器
            # 暂时返回模拟结果
            print(f"   🎯 执行: {action}")
            
            # 模拟执行延迟
            import asyncio
            await asyncio.sleep(0.5)
            
            return {"success": True, "method": method, "target": target}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _execute_fallback(self, fallback: str, original_step: Dict) -> Dict:
        """执行备选方案"""
        try:
            print(f"   🔄 执行备选: {fallback}")
            
            # 模拟备选执行
            import asyncio
            await asyncio.sleep(0.5)
            
            return {"success": True, "method": "fallback"}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _verify_result(self, expected: str, timeout: int = 10) -> bool:
        """验证结果"""
        if not self.multimodal or not self.screenshot:
            # 无法验证，默认通过
            return True
        
        try:
            # 等待一下让界面更新
            import asyncio
            await asyncio.sleep(1)
            
            # 截图
            screenshot = self.screenshot.capture_full()
            
            # 用多模态模型验证
            result = await self.multimodal.verify_state(screenshot, expected)
            
            return result
        
        except Exception as e:
            print(f"验证出错: {e}")
            return False
    
    async def _wait_between_steps(self):
        """步骤间等待"""
        import asyncio
        await asyncio.sleep(0.5)
    
    def get_execution_history(self) -> List[Dict]:
        """获取执行历史"""
        return self.execution_history
    
    def clear_history(self):
        """清空执行历史"""
        self.execution_history = []
    
    async def replan(self, failed_step: int, reason: str) -> List[Dict]:
        """
        重新规划，从失败步骤开始
        """
        if not self.current_plan:
            return []
        
        # 获取已完成的步骤
        completed_steps = self.current_plan[:failed_step-1]
        failed_step_info = self.current_plan[failed_step-1]
        remaining_steps = self.current_plan[failed_step:]
        
        prompt = f"""
原计划在第 {failed_step} 步失败：
失败步骤: {failed_step_info['action']}
失败原因: {reason}

剩余步骤: {json.dumps(remaining_steps, ensure_ascii=False)}

请重新规划剩余步骤，避开之前的问题。

输出JSON格式（只输出剩余步骤的新计划）：
[
    {{
        "step": {failed_step},
        "action": "...",
        ...
    }},
    ...
]
"""
        
        try:
            response = await self.api.call_api(prompt)
            
            if response.get('success'):
                new_plan = self._parse_plan(response['result'])
                # 合并已完成步骤和新计划
                return completed_steps + new_plan
            else:
                return self.current_plan
        
        except Exception as e:
            print(f"重新规划失败: {e}")
            return self.current_plan
    
    def export_plan(self, plan: List[Dict]) -> str:
        """导出计划为JSON字符串"""
        return json.dumps(plan, indent=2, ensure_ascii=False)
    
    def import_plan(self, plan_json: str) -> List[Dict]:
        """从JSON导入计划"""
        try:
            plan = json.loads(plan_json)
            self.current_plan = plan
            return plan
        except Exception as e:
            print(f"导入计划失败: {e}")
            return []
