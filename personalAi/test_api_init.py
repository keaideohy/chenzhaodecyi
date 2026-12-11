# -*- coding: utf-8 -*-
"""
测试 API 管理器初始化
"""
from core.api_manager import APIManager

print("="*60)
print("测试 API 管理器初始化")
print("="*60)

try:
    # 初始化 API 管理器
    api_manager = APIManager()
    print("✅ API 管理器初始化成功")
    
    # 检查当前 API
    current_api = api_manager.get_current_api()
    if current_api:
        print(f"当前 API: {current_api.name} ({current_api.type.value})")
    else:
        print("❌ 没有可用的 API")
    
    # 列出所有 API
    apis = api_manager.list_apis()
    print(f"\nAPI 列表 ({len(apis)}个):")
    for api in apis:
        print(f"  - {api['name']} ({api['type']}) - {api['status']}")
    
    print("\n" + "="*60)
    print("✅ 测试完成！")
    print("="*60)
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()