# 修复 agent.py 中的语法错误
import re

agent_file = "d:/PersonalAI/personalAi/core/agent.py"

with open(agent_file, 'r', encoding='utf-8') as f:
    content = f.read()

# 修复：移除 _build_context_prompt 方法中的 await 调用
old_code = '''    def _build_context_prompt(self, instruction: str, context: str, important_info: List) -> str:
        """构建带上下文的提示词"""
        prompt = ""
        
        # 添加上下文
        if context:
            prompt += f"【对话历史】\\n{context}\\n\\n"
        
        # 添加重要信息
        if important_info:
            info_str = "，".join([f"{i['key']}是{i['value']}" for i in important_info])
            prompt += f"【关于用户】{info_str}\\n\\n"
        
        # 添加当前指令
        prompt += f"【当前问题】{instruction}\\n\\n"
        prompt += "请根据以上上下文回答："
        # 让 DeepSeek 控制电脑
        result = await self.deepseek_controller.execute(instruction)
        return result'''

new_code = '''    def _build_context_prompt(self, instruction: str, context: str, important_info: List) -> str:
        """构建带上下文的提示词"""
        prompt = ""
        
        # 添加上下文
        if context:
            prompt += f"【对话历史】\\n{context}\\n\\n"
        
        # 添加重要信息
        if important_info:
            info_str = "，".join([f"{i['key']}是{i['value']}" for i in important_info])
            prompt += f"【关于用户】{info_str}\\n\\n"
        
        # 添加当前指令
        prompt += f"【当前问题】{instruction}\\n\\n"
        prompt += "请根据以上上下文回答："
        
        return prompt'''

content = content.replace(old_code, new_code)

# 写回文件
with open(agent_file, 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed agent.py syntax error")