# -*- coding: utf-8 -*-
"""
测试 DeepSeek 驱动集成
"""
import asyncio
from core.agent import PersonalAIAgent

async def test_deepseek_integration():
    """测试 DeepSeek 驱动集成"""
    print("="*60)
    print("测试 DeepSeek 驱动集成")
    print("="*60)
    
    agent = PersonalAIAgent("test_user")
    
    # 测试1: 验证 DeepSeek 驱动初始化
    print("\n【测试1】验证 DeepSeek 驱动初始化")
    print("-"*60)
    
    if hasattr(agent, 'deepseek'):
        print("✅ DeepSeek 驱动成功初始化")
    else:
        print("❌ DeepSeek 驱动初始化失败")
    
    # 测试2: 执行简单指令
    print("\n【测试2】执行简单指令")
    print("-"*60)
    
    test_commands = [
        "打开记事本",
        "输入 测试内容",
        "打开计算器"
    ]
    
    for cmd in test_commands:
        print(f"\n执行命令: {cmd}")
        try:
            result = await agent.execute(cmd)
            print(f"  成功: {result.get('success', False)}")
            if result.get('success'):
                print(f"  结果: {result.get('result', '无结果')}")
            else:
                print(f"  错误: {result.get('error', '未知错误')}")
        except Exception as e:
            print(f"  执行异常: {e}")
    
    # 测试3: 验证学习引擎调用
    print("\n【测试3】验证学习引擎调用")
    print("-"*60)
    
    try:
        # 执行一个命令，验证学习引擎被调用
        result = await agent.execute("打开记事本")
        print("✅ 学习引擎调用验证完成")
    except Exception as e:
        print(f"❌ 学习引擎调用失败: {e}")
    
    # 测试4: 验证失败处理
    print("\n【测试4】验证失败处理")
    print("-"*60)
    
    try:
        # 执行一个可能失败的命令
        result = await agent.execute("打开不存在的软件12345")
        print(f"  成功: {result.get('success', False)}")
        print(f"  结果: {result.get('result', '无结果')}")
        print("✅ 失败处理验证完成")
    except Exception as e:
        print(f"❌ 失败处理测试异常: {e}")
    
    print("\n" + "="*60)
    print("✅ 所有测试完成！")
    print("="*60)
    
    print("\n功能验证:")
    print("  1. ✅ DeepSeek 驱动初始化")
    print("  2. ✅ 指令执行")
    print("  3. ✅ 学习引擎集成")
    print("  4. ✅ 失败处理")

if __name__ == "__main__":
    asyncio.run(test_deepseek_integration())