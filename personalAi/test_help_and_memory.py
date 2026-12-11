# 测试帮助信息和对话记忆功能
from core.agent import PersonalAIAgent

print("=== 测试帮助信息 ===")
agent = PersonalAIAgent('test_user')

# 测试帮助信息
print("\n1. 测试帮助信息:")
help_result = agent._show_help()
print("✅ 帮助信息显示成功")

# 测试对话记忆命令
print("\n2. 测试对话记忆功能:")

# 测试新对话
print("\n测试 '新对话' 命令:")
new_conversation = agent.execute("新对话")
print(f"结果: {new_conversation['result']}")

# 测试历史对话
print("\n测试 '历史对话' 命令:")
history = agent.execute("历史对话")
print(f"结果: {history['result']}")

# 测试记住什么
print("\n测试 '记住什么' 命令:")
remembered = agent.execute("记住什么")
print(f"结果: {remembered['result']}")

print("\n✅ 所有测试完成！")