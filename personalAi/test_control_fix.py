# 测试键鼠控制修复
import asyncio
from core.agent import PersonalAIAgent

async def test_control():
    print("=== 测试键鼠控制修复 ===")
    
    # 初始化代理
    agent = PersonalAIAgent('test_user')
    
    # 测试简单的键鼠操作
    print("\n1. 测试打开记事本:")
    result = await agent.execute("打开记事本")
    print(f"结果: {result.get('success')}")
    
    # 等待记事本打开
    print("\n2. 等待2秒...")
    await asyncio.sleep(2)
    
    # 测试输入文字
    print("\n3. 测试输入文字:")
    result = await agent.execute("输入 Hello, World!")
    print(f"结果: {result.get('success')}")
    
    # 测试快捷键
    print("\n4. 测试按Enter键:")
    result = await agent.execute("按Enter键")
    print(f"结果: {result.get('success')}")
    
    print("\n✅ 测试完成！")

if __name__ == "__main__":
    asyncio.run(test_control())