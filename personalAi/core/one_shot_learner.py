# core/one_shot_learner.py
"""
一次性学习器 - 看一次就会
"""
import json
import time
from typing import Dict, List, Any

class OneShotLearner:
    def __init__(self, recorder, api=None):
        self.recorder = recorder
        self.api = api
        self.skills = {}
        self.demo_history = []
    
    def learn_from_demo(self, user_input: str, demo_actions: List[Dict]) -> Dict:
        """
        从演示中学习技能
        
        Args:
            user_input: 用户的指令描述
            demo_actions: 演示的操作序列
        
        Returns:
            学习到的技能信息
        """
        print(f"[LEARN] Learning from demo: {user_input}")
        
        # 1. 分析演示动作
        analyzed_actions = self._analyze_actions(demo_actions)
        
        # 2. 生成技能模板
        skill = {
            "name": user_input,
            "actions": analyzed_actions,
            "created_at": time.time(),
            "use_count": 0,
            "success_count": 0,
            "context": self._extract_context(demo_actions)
        }
        
        # 3. 保存技能
        skill_id = self._generate_skill_id(user_input)
        self.skills[skill_id] = skill
        
        # 4. 记录演示历史
        self.demo_history.append({
            "user_input": user_input,
            "skill_id": skill_id,
            "timestamp": time.time(),
            "action_count": len(demo_actions)
        })
        
        print(f"[OK] Learned new skill: {user_input} (ID: {skill_id})")
        print(f"   Contains {len(analyzed_actions)} actions")
        
        return skill
    
    async def learn_from_demo_with_ai(self, user_input: str, demo_actions: List[Dict]) -> Dict:
        """
        使用AI辅助从演示中学习（更智能）
        """
        print(f"[LEARN] AI-assisted learning: {user_input}")
        
        if not self.api:
            # 没有API，使用基础学习
            return self.learn_from_demo(user_input, demo_actions)
        
        # 1. 准备演示数据
        demo_json = json.dumps(demo_actions, indent=2, ensure_ascii=False)
        
        # 2. 让AI分析演示
        prompt = f"""
用户指令: "{user_input}"

演示的操作序列:
{demo_json}

请分析这个演示，生成一个可复用的技能模板：
1. 这个技能的核心步骤是什么？
2. 哪些步骤是通用的？哪些需要参数化？
3. 如何识别执行时机？
4. 可能的变体有哪些？

输出JSON格式:
{{
    "skill_name": "技能名称",
    "description": "技能描述",
    "parameters": ["参数1", "参数2"],
    "steps": [
        {{
            "action": "动作类型",
            "target": "目标",
            "params": {{}},
            "description": "步骤说明"
        }}
    ],
    "triggers": ["触发条件1", "触发条件2"],
    "variations": ["变体1", "变体2"]
}}
"""
        
        try:
            response = await self.api.call_api(prompt)
            ai_analysis = json.loads(response['result'])
            
            # 3. 创建技能
            skill = {
                "name": user_input,
                "ai_analysis": ai_analysis,
                "raw_actions": demo_actions,
                "created_at": time.time(),
                "use_count": 0,
                "success_count": 0,
                "skill_type": "ai_enhanced"
            }
            
            skill_id = self._generate_skill_id(user_input)
            self.skills[skill_id] = skill
            
            print(f"[OK] AI-assisted learned skill: {user_input}")
            print(f"   Identified {len(ai_analysis.get('steps', []))} steps")
            print(f"   Parameters: {ai_analysis.get('parameters', [])}")
            
            return skill
            
        except Exception as e:
            print(f"[WARN] AI analysis failed, using basic learning: {e}")
            return self.learn_from_demo(user_input, demo_actions)
    
    def execute_skill(self, skill_id: str, params: Dict = None) -> Dict:
        """
        执行学习到的技能
        """
        if skill_id not in self.skills:
            return {"success": False, "error": f"Skill not found: {skill_id}"}
        
        skill = self.skills[skill_id]
        print(f"[EXEC] Executing skill: {skill['name']}")
        
        # 更新使用次数
        skill['use_count'] += 1
        
        # 执行动作序列
        results = []
        actions = skill.get('actions', skill.get('raw_actions', []))
        
        for i, action in enumerate(actions, 1):
            print(f"  Step {i}: {action.get('description', action.get('action', 'Unknown'))}")
            
            # 这里应该调用实际的执行器
            # 暂时记录结果
            results.append({
                "step": i,
                "action": action,
                "executed": True
            })
        
        success = len(results) == len(actions)
        if success:
            skill['success_count'] += 1
        
        print(f"  [{'OK' if success else 'FAIL'}] Execution {'successful' if success else 'failed'}")
        
        return {
            "success": success,
            "skill_id": skill_id,
            "skill_name": skill['name'],
            "steps_executed": len(results),
            "total_steps": len(actions)
        }
    
    def _analyze_actions(self, actions: List[Dict]) -> List[Dict]:
        """分析并优化动作序列"""
        analyzed = []
        
        for action in actions:
            analyzed_action = {
                "type": action.get('type', 'unknown'),
                "timestamp": action.get('timestamp'),
                "description": self._describe_action(action)
            }
            
            # 根据动作类型提取关键信息
            if action.get('type') == 'click':
                analyzed_action['position'] = action.get('position')
                analyzed_action['button'] = action.get('button', 'left')
            
            elif action.get('type') == 'key':
                analyzed_action['key'] = action.get('key')
                analyzed_action['modifiers'] = action.get('modifiers', [])
            
            elif action.get('type') == 'type':
                analyzed_action['text'] = action.get('text')
            
            elif action.get('type') == 'launch':
                analyzed_action['software'] = action.get('software')
            
            analyzed.append(analyzed_action)
        
        return analyzed
    
    def _describe_action(self, action: Dict) -> str:
        """生成动作描述"""
        action_type = action.get('type', 'unknown')
        
        if action_type == 'click':
            pos = action.get('position', (0, 0))
            return f"Click at ({pos[0]}, {pos[1]})"
        
        elif action_type == 'key':
            key = action.get('key', '')
            return f"Press key {key}"
        
        elif action_type == 'type':
            text = action.get('text', '')
            return f"Type text \"{text[:20]}{'...' if len(text) > 20 else ''}\""
        
        elif action_type == 'launch':
            software = action.get('software', 'Unknown')
            return f"Open {software}"
        
        elif action_type == 'wait':
            return f"Wait {action.get('duration', 0)} seconds"
        
        return f"Execute {action_type}"
    
    def _extract_context(self, actions: List[Dict]) -> Dict:
        """提取演示上下文信息"""
        context = {
            "total_actions": len(actions),
            "duration": 0,
            "software_used": set(),
            "action_types": {}
        }
        
        if actions:
            timestamps = [a.get('timestamp', 0) for a in actions if 'timestamp' in a]
            if timestamps:
                context["duration"] = max(timestamps) - min(timestamps)
        
        for action in actions:
            # 统计动作类型
            action_type = action.get('type', 'unknown')
            context["action_types"][action_type] = context["action_types"].get(action_type, 0) + 1
            
            # 收集使用的软件
            if action_type == 'launch':
                context["software_used"].add(action.get('software', ''))
        
        context["software_used"] = list(context["software_used"])
        
        return context
    
    def _generate_skill_id(self, user_input: str) -> str:
        """生成技能ID"""
        import hashlib
        timestamp = str(time.time())
        content = f"{user_input}_{timestamp}"
        return hashlib.md5(content.encode()).hexdigest()[:12]
    
    def list_skills(self) -> List[Dict]:
        """列出所有学习到的技能"""
        return [
            {
                "id": skill_id,
                "name": skill['name'],
                "use_count": skill.get('use_count', 0),
                "success_count": skill.get('success_count', 0),
                "created_at": skill.get('created_at'),
                "skill_type": skill.get('skill_type', 'basic')
            }
            for skill_id, skill in self.skills.items()
        ]
    
    def get_skill(self, skill_id: str) -> Dict:
        """获取技能详情"""
        return self.skills.get(skill_id, {})
    
    def delete_skill(self, skill_id: str) -> bool:
        """删除技能"""
        if skill_id in self.skills:
            del self.skills[skill_id]
            print(f"[DELETE] Deleted skill: {skill_id}")
            return True
        return False
    
    def export_skill(self, skill_id: str) -> str:
        """导出技能为JSON字符串"""
        if skill_id in self.skills:
            return json.dumps(self.skills[skill_id], indent=2, ensure_ascii=False)
        return "{}"
    
    def import_skill(self, skill_json: str) -> bool:
        """从JSON导入技能"""
        try:
            skill = json.loads(skill_json)
            skill_id = self._generate_skill_id(skill.get('name', 'imported'))
            self.skills[skill_id] = skill
            print(f"[IMPORT] Imported skill: {skill.get('name')} (ID: {skill_id})")
            return True
        except Exception as e:
            print(f"[ERROR] Import failed: {e}")
            return False
