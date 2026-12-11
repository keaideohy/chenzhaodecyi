# -*- coding: utf-8 -*-
import sys
import traceback

print("开始测试 Agent NLU 集成...")

try:
    from core.agent_nlu import PersonalAIAgent
    
    # 创建 PersonalAIAgent 实例
    agent = PersonalAIAgent("test_user")
    print("✅ PersonalAIAgent 创建成功")
    
    # 检查 NLU 是否正确初始化
    if hasattr(agent, 'nlu'):
        print("✅ NLU 模块已正确初始化")
        print(f"   NLU 类型: {type(agent.nlu).__name__}")
    else:
        print("❌ NLU 模块未正确初始化")
    
    # 测试 NLU 理解功能
    print("\n测试 NLU 理解功能...")
    test_instructions = [
        "打开Word",
        "在Word中写：测试内容",
        "搜索人工智能并总结",
        "保存文件"
    ]
    
    for instruction in test_instructions:
        understanding = agent.nlu.understand(instruction)
        print(f"   '{instruction}' -> {understanding['intent']} (置信度: {understanding['confidence']:.2f})")
    
    print("\n✅ 所有测试通过！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    traceback.print_exc()
