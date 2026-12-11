# 修复代码错误
import re

# 修复 agent.py 中的错误
agent_file = "d:/PersonalAI/personalAi/core/agent.py"

with open(agent_file, 'r', encoding='utf-8') as f:
    content = f.read()

# 修复1: 移除多余的 return prompt
content = re.sub(
    r'result = await self\.deepseek_controller\.execute\(instruction\)\s+return result\s+return prompt',
    'result = await self.deepseek_controller.execute(instruction)\n        return result',
    content
)

# 写回文件
with open(agent_file, 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ 已修复 agent.py 中的错误")

# 检查 deepseek_controller.py 是否有错误
controller_file = "d:/PersonalAI/personalAi/core/deepseek_controller.py"

with open(controller_file, 'r', encoding='utf-8') as f:
    content = f.read()

# 检查是否有语法错误
try:
    compile(content, controller_file, 'exec')
    print("✅ deepseek_controller.py 语法正确")
except SyntaxError as e:
    print(f"❌ deepseek_controller.py 语法错误: {e}")
    print(f"   行号: {e.lineno}")
    print(f"   错误: {e.msg}")

print("\n🔍 检查完成！")