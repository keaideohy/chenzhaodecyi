# core/intention_engine.py
"""
意图理解引擎 - 让AI真正理解用户想做什么
"""
import json
from typing import Dict, List

class IntentionEngine:
    def __init__(self, api):
        self.api = api
        self.known_intentions = {}
        self.learned_intentions = {}
    
    async def understand(self, user_input: str) -> Dict:
        """
        理解用户意图，返回：
        - 用户想做什么
        - 需要什么步骤
        - 有没有现成的解决方案
        """
        # 1. 先查已学习的意图
        if user_input in self.learned_intentions:
            return self.learned_intentions[user_input]
        
        # 2. 让AI分析意图
        prompt = f"""
用户说: "{user_input}"

重要提示：
- 这是在Windows电脑上运行的系统
- 请只生成适合Windows电脑的操作步骤
- 不要生成手机、平板等移动设备的操作步骤
- 不要提及解锁设备、主屏幕等移动设备相关内容

请分析：
1. 用户想做什么？（一句话概括）
2. 这个任务可以分为哪些步骤？
3. 需要操作哪些软件/文件？
4. 有没有更简单的表达方式？

输出JSON格式：
{
    "intent": "用户想做什么",
    "steps": ["步骤1", "步骤2", ...],
    "requires": ["软件1", "文件2", ...],
    "keywords": ["关键词1", "关键词2"],
    "complexity": "simple/medium/complex"
}
"""
        
        response = await self.api.call_api(prompt)
        
        if response.get('success'):
            try:
                intention = json.loads(response['result'])
                
                # 记录这个意图，以后可以直接用
                self.learned_intentions[user_input] = intention
                
                return intention
            except json.JSONDecodeError:
                print(f"⚠️ 意图解析失败: {response['result']}")
        
        return {"intent": "unknown", "steps": [], "requires": [], "keywords": [], "complexity": "unknown"}
    
    def learn_new_intention(self, user_input: str, steps: List[str]):
        """学习新的意图表达方式"""
        self.learned_intentions[user_input] = {
            "intent": user_input,
            "steps": steps,
            "learned": True
        }
        print(f"📚 学会新意图: {user_input}")
    
    def get_similar_intention(self, user_input: str) -> Dict:
        """查找相似的已学习意图"""
        for key, value in self.learned_intentions.items():
            # 简单的关键词匹配
            if any(keyword in user_input.lower() for keyword in value.get('keywords', [])):
                return value
        return {}
