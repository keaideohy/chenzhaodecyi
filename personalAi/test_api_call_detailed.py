# -*- coding: utf-8 -*-
"""
测试 API 调用功能（详细版）
"""
import asyncio
import time
from core.api_manager import APIManager

async def test_api_call():
    """测试 API 调用"""
    print("="*60)
    print("测试 API 调用功能（详细版）")
    print("="*60)
    
    start_time = time.time()
    
    # 初始化 API 管理器
    print("1. 初始化 API 管理器...")
    api_manager = APIManager()
    print(f"   耗时: {time.time() - start_time:.2f}秒")
    
    # 检查当前 API
    print("\n2. 检查当前 API...")
    current_api = api_manager.get_current_api()
    if current_api:
        print(f"   当前 API: {current_api.name} ({current_api.type.value})")
        print(f"   模型: {current_api.model}")
        print(f"   基础 URL: {current_api.base_url}")
    else:
        print("   ❌ 没有可用的 API")
        return
    
    # 测试简单的 API 调用
    print("\n3. 测试 API 调用...")
    prompt = "你好，这是一个测试"
    
    try:
        call_start = time.time()
        print(f"   发送请求...")
        result = await api_manager.call_api(prompt, retry_count=0)
        call_end = time.time()
        print(f"   调用耗时: {call_end - call_start:.2f}秒")
        
        print(f"   调用结果: {result.get('success', False)}")
        if result.get('success'):
            print(f"   API: {result.get('api')}")
            print(f"   模型: {result.get('model')}")
            print(f"   返回内容: {result.get('result', '无')}")
        else:
            print(f"   错误: {result.get('error', '未知')}")
    except Exception as e:
        print(f"   ❌ 异常: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"\n总耗时: {time.time() - start_time:.2f}秒")
    print("\n" + "="*60)
    print("测试完成！")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_api_call())