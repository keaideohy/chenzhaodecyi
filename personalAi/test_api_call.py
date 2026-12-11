# -*- coding: utf-8 -*-
"""
测试 API 调用功能
"""
import asyncio
from core.api_manager import APIManager

async def test_api_call():
    """测试 API 调用"""
    print("="*60)
    print("测试 API 调用功能")
    print("="*60)
    
    # 初始化 API 管理器
    api_manager = APIManager()
    
    # 检查当前 API
    current_api = api_manager.get_current_api()
    if current_api:
        print(f"当前 API: {current_api.name} ({current_api.type.value})")
    else:
        print("❌ 没有可用的 API")
        return
    
    # 测试简单的 API 调用
    print("\n测试 API 调用...")
    prompt = "你好，这是一个测试"
    
    try:
        result = await api_manager.call_api(prompt)
        print(f"调用结果: {result.get('success', False)}")
        if result.get('success'):
            print(f"返回内容: {result.get('result', '无')}")
        else:
            print(f"错误: {result.get('error', '未知')}")
    except Exception as e:
        print(f"异常: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)
    print("测试完成！")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_api_call())