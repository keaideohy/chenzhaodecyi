# 测试演示结果指令修复
import asyncio
from core.agent import PersonalAIAgent

async def test_demo_result():
    print("=== 测试演示结果指令修复 ===")
    
    # 初始化代理
    agent = PersonalAIAgent('test_user')
    
    # 测试1: 开始学习任务
    print("\n1. 测试开始学习任务:")
    result = await agent.execute("学习任务：打开edge浏览器，搜索excel教程")
    print(f"结果: {result.get('success')}")
    
    # 模拟等待用户操作
    print("\n2. 模拟等待用户演示（2秒）...")
    await asyncio.sleep(2)
    
    # 测试2: 演示结果指令（应该结束学习，而不是打开抖音）
    print("\n3. 测试演示结果指令:")
    result = await agent.execute("演示结果")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    # 测试3: 演示结束指令
    print("\n4. 测试演示结束指令:")
    result = await agent.execute("演示结束")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    print("\n✅ 测试完成！")

if __name__ == "__main__":
    asyncio.run(test_demo_result())