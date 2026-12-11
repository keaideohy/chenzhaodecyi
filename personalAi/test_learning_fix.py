# 测试学习功能修复
import asyncio
from core.agent import PersonalAIAgent

async def test_learning_flow():
    print("=== 测试学习功能修复 ===")
    
    # 初始化代理
    agent = PersonalAIAgent('test_user')
    
    # 测试开始学习
    print("\n1. 测试开始学习任务:")
    result = await agent.execute("学习任务：打开edge浏览器，搜索excel教程")
    print(f"结果
          Hello, World!: {result}")
    
    # 模拟等待用户操作
    print("\n2. 等待2秒模拟用户操作...")
    await asyncio.sleep(2)
    
    # 测试结束学习
    print("\n3. 测试演示结束:")
    result = await agent.execute("演示结束")
    print(f"结果: {result}")
    
    # 测试查看学到的任务
    print("\n4. 测试查看学到的任务:")
    result = await agent.execute("查看学到的任务")
    print(f"结果: {result}")
    
    print("\n✅ 测试完成！")

if __name__ == "__main__":
    asyncio.run(test_learning_flow())