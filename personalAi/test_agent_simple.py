# -*- coding: utf-8 -*-
print("测试开始...")
from core.agent import PersonalAIAgent

try:
    agent = PersonalAIAgent("test_user")
    print("Agent 创建成功")
    
    # 测试学习结果查看
    result = agent._show_learning_results()
    print("学习结果:", result.get("success", False))
    print("结果内容:", result.get("result", "")[:100])
    
    print("✅ 测试完成")
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()