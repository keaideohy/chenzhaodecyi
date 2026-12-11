# -*- coding: utf-8 -*-
print("测试 DeepSeek 驱动集成...")
from core.agent import PersonalAIAgent

try:
    agent = PersonalAIAgent("test_user")
    print("✅ Agent 创建成功")
    
    # 验证 DeepSeek 驱动
    if hasattr(agent, 'deepseek'):
        print("✅ DeepSeek 驱动初始化成功")
    else:
        print("❌ DeepSeek 驱动初始化失败")
    
    # 测试执行方法
    print("\n测试执行方法...")
    import asyncio
    
    async def test_execute():
        print("执行命令: 打开记事本")
        
        # 添加超时处理
        try:
            # 限制执行时间为10秒
            result = await asyncio.wait_for(
                agent.execute("打开记事本"),
                timeout=10.0
            )
            print(f"执行结果: {result.get('success', False)}")
            if result.get('success'):
                print(f"结果内容: {result.get('result', '无')}")
            else:
                print(f"错误: {result.get('error', '未知')}")
        except asyncio.TimeoutError:
            print("❌ 执行超时，可能是API调用失败")
        except Exception as e:
            print(f"❌ 执行异常: {e}")
            import traceback
            traceback.print_exc()
    
    asyncio.run(test_execute())
    
    print("✅ 测试完成")
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()