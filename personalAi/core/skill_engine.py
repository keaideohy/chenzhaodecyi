# core/skill_engine.py
"""
通用技能引擎 - 不需要为每个技能写代码
"""
import time
from typing import Dict, List

class SkillEngine:
    def __init__(self, api, mouse, vision, explorer, intention_engine=None):
        self.api = api
        self.mouse = mouse
        self.vision = vision
        self.explorer = explorer
        self.intention = intention_engine
        self.skills = {}  # 存储学到的技能
    
    async def execute(self, user_input: str) -> Dict:
        """
        执行任何任务，不需要预定义技能
        """
        # 1. 理解意图
        if self.intention:
            intention = await self.intention.understand(user_input)
        else:
            intention = {"intent": user_input, "steps": [user_input], "complexity": "unknown"}
        
        if intention.get('intent') == 'unknown':
            return {"success": False, "error": "不太明白你的意思"}
        
        # 2. 检查是否有现成技能
        intent_key = intention.get('intent', '')
        if intent_key in self.skills:
            print(f"🎯 使用已学技能: {intent_key}")
            return await self._use_skill(intent_key)
        
        # 3. 没有现成技能，自主探索
        print(f"🔍 探索新任务: {intent_key}")
        exploration = await self.explorer.explore(intention)
        
        if exploration:
            # 探索成功，保存为技能
            self.skills[intent_key] = {
                "steps": intention.get('steps', []),
                "exploration": exploration,
                "learned_at": time.time(),
                "success_count": 1
            }
            print(f"✅ 学会了新技能: {intent_key}")
            return {"success": True, "message": f"学会了如何{intent_key}", "skill": intent_key}
        
        # 4. 让AI帮忙想别的办法
        return await self._ask_ai_help(user_input)
    
    async def _use_skill(self, skill_name: str) -> Dict:
        """使用已学技能"""
        skill = self.skills[skill_name]
        
        print(f"🎯 执行技能: {skill_name}")
        results = []
        
        for i, step in enumerate(skill['exploration'], 1):
            print(f"  步骤 {i}: {step.get('action', '执行动作')}")
            # 执行步骤
            result = await self.explorer._try_action(step)
            results.append(result)
            
            if not result:
                print(f"  ⚠️ 步骤 {i} 执行失败")
                break
            
            time.sleep(0.3)  # 短暂等待
        
        # 更新成功次数
        if all(results):
            skill['success_count'] = skill.get('success_count', 0) + 1
            print(f"  ✅ 技能执行成功 (累计成功 {skill['success_count']} 次)")
        else:
            print(f"  ❌ 技能执行失败")
        
        return {
            "success": all(results),
            "skill": skill_name,
            "steps_executed": len(results),
            "steps_successful": sum(results)
        }
    
    async def _ask_ai_help(self, user_input: str) -> Dict:
        """让AI提供指导"""
        prompt = f"""
用户说: "{user_input}"

我无法直接完成这个操作，请提供详细的指导：
1. 应该怎么做？
2. 需要按什么键？
3. 点击哪里？

请用简单易懂的方式回答。
"""
        try:
            response = await self.api.call_api(prompt)
            return {
                "success": True,
                "guide": response.get('result', '暂无指导'),
                "type": "manual_guide"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"获取指导失败: {e}"
            }
    
    def list_skills(self) -> List[str]:
        """列出所有已学技能"""
        return list(self.skills.keys())
    
    def get_skill_info(self, skill_name: str) -> Dict:
        """获取技能详细信息"""
        if skill_name in self.skills:
            skill = self.skills[skill_name]
            return {
                "name": skill_name,
                "steps": skill.get('steps', []),
                "learned_at": skill.get('learned_at'),
                "success_count": skill.get('success_count', 0),
                "exploration_count": len(skill.get('exploration', []))
            }
        return {}
    
    def delete_skill(self, skill_name: str) -> bool:
        """删除技能"""
        if skill_name in self.skills:
            del self.skills[skill_name]
            print(f"🗑️ 删除技能: {skill_name}")
            return True
        return False
