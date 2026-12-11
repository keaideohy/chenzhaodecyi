# 测试抖音启动修复
import asyncio
from core.agent import PersonalAIAgent

async def test_douyin_launch():
    print("=== 测试抖音启动修复 ===")
    
    # 初始化代理
    agent = PersonalAIAgent('test_user')
    
    # 测试打开抖音
    print("\n1. 测试打开抖音:")
    result = await agent.execute("打开抖音")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    # 测试学习任务后打开抖音
    print("\n2. 测试学习任务后打开抖音:")
    print("开始学习任务...")
    result = await agent.execute("学习任务：打开抖音")
    print(f"学习任务结果: {result.get('success')}")
    
    # 模拟等待用户演示
    print("\n3. 模拟等待用户演示（2秒）...")
    await asyncio.sleep(2)
    
    # 结束学习
    print("\n4. 结束学习...")
    result = await agent.execute("演示结束")
    print(f"结束学习结果: {result.get('success')}")
    
    # 再次测试打开抖音
    print("\n5. 再次测试打开抖音:")
    result = await agent.execute("打开抖音")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    print("\n✅ 测试完成！")

if __name__ == "__main__":
    asyncio.run(test_douyin_launch())