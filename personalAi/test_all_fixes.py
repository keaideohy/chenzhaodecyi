# 测试所有修复
import asyncio
from core.agent import PersonalAIAgent

async def test_all_fixes():
    print("=== 测试所有修复 ===")
    
    # 初始化代理
    agent = PersonalAIAgent('test_user')
    
    # 测试1: 打开抖音
    print("\n1. 测试打开抖音:")
    result = await agent.execute("打开抖音")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    # 测试2: 学习模式
    print("\n2. 测试学习模式:")
    print("开始学习任务...")
    result = await agent.execute("学习任务：打开抖音")
    print(f"学习任务结果: {result.get('success')}")
    
    # 模拟等待用户演示
    print("\n3. 模拟等待用户演示（3秒）...")
    await asyncio.sleep(3)
    
    # 测试3: 演示结果指令
    print("\n4. 测试演示结果指令:")
    result = await agent.execute("演示结果")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    # 测试4: 查看学到的任务
    print("\n5. 测试查看学到的任务:")
    result = await agent.execute("查看学到的任务")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    print("\n✅ 所有测试完成！")

if __name__ == "__main__":
    asyncio.run(test_all_fixes())