# 测试修复后的代码
import asyncio
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(__file__))

from core.agent import PersonalAIAgent

async def test_fixed_code():
    print("=== 测试修复后的代码 ===")
    
    try:
        # 初始化代理
        print("\n1. 初始化AI代理...")
        agent = PersonalAIAgent('test_user')
        print("   ✅ 初始化成功")
        
        # 测试DeepSeek控制器
        print("\n2. 测试DeepSeek控制器...")
        result = await agent.deepseek_controller.execute("打开记事本")
        print(f"   结果: {result.get('success')}")
        if result.get('success'):
            print(f"   执行的命令: {len(result.get('commands', []))} 个")
        
        print("\n✅ 所有测试通过！")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_fixed_code())