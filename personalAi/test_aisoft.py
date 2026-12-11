# -*- coding: utf-8 -*-
"""
AISOFT Framework 功能测试
"""
import sys
import os
import time

sys.path.insert(0, r"D:\PersonalAI\personalAi")

from aisoft.framework import AISOFTFramework, create_gui_software
from aisoft.adapters import GUIAdapter, RESTAdapter

def test_gui_adapter():
    """测试 GUI 适配器"""
    print("\n" + "="*50)
    print("测试 1: GUI 适配器")
    print("="*50)
    
    adapter = GUIAdapter("记事本")
    
    # 测试 click
    print("\n[1] 测试 click...")
    result = adapter.execute("click", {"x": 500, "y": 500})
    print(f"    结果: {result}")
    
    # 测试 type_text
    print("\n[2] 测试 type_text...")
    result = adapter.execute("type_text", {"text": "Hello from AISOFT!"})
    print(f"    结果: {result}")
    
    # 测试 hotkey
    print("\n[3] 测试 hotkey (Ctrl+A)...")
    result = adapter.execute("hotkey", {"keys": ["ctrl", "a"]})
    print(f"    结果: {result}")
    
    # 测试 move_to
    print("\n[4] 测试 move_to...")
    result = adapter.execute("move_to", {"x": 300, "y": 300, "duration": 0.5})
    print(f"    结果: {result}")
    
    # 测试 press_key
    print("\n[5] 测试 press_key (Enter)...")
    result = adapter.execute("press_key", {"key": "enter"})
    print(f"    结果: {result}")
    
    return True

def test_rest_adapter():
    """测试 REST 适配器（模拟）"""
    print("\n" + "="*50)
    print("测试 2: REST 适配器")
    print("="*50)
    
    # 使用 Mock 适配器测试
    from aisoft.adapters import MockAdapter
    
    mock = MockAdapter({
        "get_user": {"id": 1, "name": "Test User", "success": True},
        "create_user": {"id": 2, "name": "New User", "success": True}
    })
    
    print("\n[1] 测试 get_user...")
    result = mock.execute("get_user", {"id": 1})
    print(f"    结果: {result}")
    
    print("\n[2] 测试 create_user...")
    result = mock.execute("create_user", {"name": "New User"})
    print(f"    结果: {result}")
    
    print("\n[3] 测试未知能力...")
    result = mock.execute("unknown_action", {})
    print(f"    结果: {result}")
    
    return True

def test_framework_gui():
    """测试完整框架 (GUI)"""
    print("\n" + "="*50)
    print("测试 3: 完整框架 (GUI)")
    print("="*50)
    
    # 创建 Notepad 框架
    framework = create_gui_software("notepad", "记事本")
    
    # 获取框架信息
    print("\n[1] 框架信息:")
    info = framework.get_framework_info()
    for key, value in info.items():
        print(f"    {key}: {value}")
    
    # 获取能力清单
    print("\n[2] Manifest 能力清单:")
    manifest = framework.get_manifest()
    print(f"    软件ID: {manifest.get('id')}")
    print(f"    能力数量: {len(manifest.get('capabilities', []))}")
    
    # 测试直接执行
    print("\n[3] 测试 execute_direct...")
    result = framework.execute_direct("gui.type_text", {"text": "AISOFT Framework Test!"})
    print(f"    结果: {result}")
    
    # 获取状态
    print("\n[4] 状态管理:")
    state = framework.get_state()
    print(f"    当前状态: {state}")
    
    return True

def test_jsonrpc():
    """测试 JSON-RPC 执行"""
    print("\n" + "="*50)
    print("测试 4: JSON-RPC 执行")
    print("="*50)
    
    framework = create_gui_software("notepad", "记事本")
    
    # JSON-RPC 命令
    command = '''
    {
        "jsonrpc": "2.0",
        "method": "gui.click",
        "params": {"x": 400, "y": 400},
        "id": 1
    }
    '''
    
    print("\n[1] 发送 JSON-RPC 命令...")
    print(f"    命令: {command.strip()}")
    result = framework.execute(command, user_context={"user_id": "test_user"})
    print(f"    结果: {result}")
    
    # 测试安全检查
    print("\n[2] 安全检查...")
    audit = framework.get_audit_log()
    print(f"    审计日志条数: {len(audit)}")
    if audit:
        print(f"    最新记录: {audit[-1]}")
    
    return True

def test_state_manager():
    """测试状态管理"""
    print("\n" + "="*50)
    print("测试 5: 状态管理器")
    print("="*50)
    
    from aisoft.state import StateManager
    
    sm = StateManager()
    
    # 初始状态
    print("\n[1] 初始状态...")
    state1 = {"app": "notepad", "window": "active", "cursor": {"x": 0, "y": 0}}
    diff1 = sm.update(state1, {"action": "init"})
    print(f"    状态: {state1}")
    print(f"    差量: {diff1}")
    
    # 更新状态
    print("\n[2] 更新状态...")
    state2 = {"app": "notepad", "window": "active", "cursor": {"x": 100, "y": 200}, "text": "hello"}
    diff2 = sm.update(state2, {"action": "move_and_type"})
    print(f"    状态: {state2}")
    print(f"    差量: {diff2}")
    
    # 获取历史
    print("\n[3] 历史摘要...")
    history = sm.get_history_summary()
    for h in history:
        print(f"    快照 {h['snapshot_id']}: {h['timestamp']} - {h['diff_keys']}")
    
    # 回滚测试
    print("\n[4] 回滚测试...")
    sm.rollback(0)
    rolled_state = sm.get_state()
    print(f"    回滚后状态: {rolled_state}")
    
    return True

def test_guard():
    """测试安全防护"""
    print("\n" + "="*50)
    print("测试 6: 安全防护 (Guard)")
    print("="*50)
    
    from aisoft.security import Guard
    
    guard = Guard()
    
    # 测试普通操作
    print("\n[1] 普通操作检查...")
    result = guard.check("type_text", {"text": "hello"})
    print(f"    type_text: {result}")
    
    # 测试危险操作
    print("\n[2] 危险操作检查...")
    result = guard.check("drop_database", {"table": "users"})
    print(f"    drop_database: {result}")
    
    # 测试需确认的操作
    print("\n[3] 需确认操作检查...")
    result = guard.check("batch_delete", {"ids": [1,2,3]})
    print(f"    batch_delete: {result}")
    
    # 查看审计日志
    print("\n[4] 审计日志...")
    audit = guard.get_audit_log()
    print(f"    记录数: {len(audit)}")
    
    return True

def main():
    print("="*60)
    print("AISOFT Framework 功能测试")
    print("="*60)
    
    tests = [
        ("GUI 适配器", test_gui_adapter),
        ("REST 适配器 (Mock)", test_rest_adapter),
        ("完整框架 (GUI)", test_framework_gui),
        ("JSON-RPC 执行", test_jsonrpc),
        ("状态管理器", test_state_manager),
        ("安全防护", test_guard),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            print(f"\n{'='*60}")
            print(f"测试: {name}")
            print(f"{'='*60}")
            
            if test_func():
                print(f"\n✅ {name} 测试通过")
                passed += 1
            else:
                print(f"\n❌ {name} 测试失败")
                failed += 1
                
        except Exception as e:
            print(f"\n❌ {name} 测试异常: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
        
        # 每个测试后暂停
        time.sleep(0.5)
    
    print("\n" + "="*60)
    print(f"测试结果: {passed} 通过, {failed} 失败")
    print("="*60)

if __name__ == "__main__":
    main()