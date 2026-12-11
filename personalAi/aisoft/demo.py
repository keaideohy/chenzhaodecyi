# -*- coding: utf-8 -*-
"""
AISOFT Framework 使用示例
"""

import sys
import os

# 添加 PersonalAI 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aisoft.framework import AISOFTFramework, create_gui_software

def demo_gui():
    """GUI 软件演示"""
    print("=" * 60)
    print("AISOFT Framework - GUI 软件演示")
    print("=" * 60)
    
    # 创建 Notepad 的框架
    framework = create_gui_software("notepad", "记事本")
    
    # 获取能力清单
    manifest = framework.get_manifest()
    print(f"\nManifest: {manifest}")
    
    # 执行直接操作
    print("\n执行: 打开记事本")
    result = framework.execute_direct("gui.click", {"x": 100, "y": 100})
    print(f"结果: {result}")
    
    return framework


def demo_rest():
    """REST API 演示"""
    print("=" * 60)
    print("AISOFT Framework - REST API 演示")
    print("=" * 60)
    
    # 创建 REST API 软件（需要配置实际的 API）
    routes = {
        "get_users": {"method": "GET", "path": "/users"},
        "create_user": {"method": "POST", "path": "/users"},
        "get_user": {"method": "GET", "path": "/users/{id}"},
    }
    
    framework = AISOFTFramework({
        "id": "my_api",
        "type": "rest_api",
        "url": "http://localhost:3000",
        "rest_api": {
            "base_url": "http://localhost:3000",
            "routes": routes
        }
    })
    
    # 获取能力清单
    manifest = framework.get_manifest()
    print(f"\nManifest: {manifest}")
    
    return framework


def demo_jsonrpc():
    """JSON-RPC 演示"""
    print("=" * 60)
    print("AISOFT Framework - JSON-RPC 演示")
    print("=" * 60)
    
    framework = create_gui_software("notepad", "记事本")
    
    # JSON-RPC 格式指令
    command = '''
    {
        "jsonrpc": "2.0",
        "method": "gui.click",
        "params": {"x": 200, "y": 200},
        "id": 1
    }
    '''
    
    result = framework.execute(command, user_context={"user_id": "demo_user"})
    print(f"\nJSON-RPC 结果: {result}")
    
    return framework


if __name__ == "__main__":
    print("\n选择演示模式:")
    print("1. GUI 软件 (Notepad)")
    print("2. REST API")
    print("3. JSON-RPC")
    print("4. 全部演示")
    
    choice = input("\n请输入 (1/2/3/4): ").strip()
    
    if choice in ["1", "4"]:
        demo_gui()
    
    if choice in ["2", "4"]:
        demo_rest()
    
    if choice in ["3", "4"]:
        demo_jsonrpc()
    
    print("\n" + "=" * 60)
    print("演示完成!")
    print("=" * 60)