# -*- coding: utf-8 -*-
"""
测试修复后的软件启动器
"""
from control.software_launcher import SoftwareLauncher

def test_software_launcher():
    """测试软件启动器"""
    print("="*60)
    print("测试修复后的软件启动器")
    print("="*60)
    
    launcher = SoftwareLauncher()
    
    # 测试1: 测试查找软件
    print("\n【测试1】测试查找软件")
    print("-"*60)
    
    test_softwares = ["notepad", "calc", "chrome"]
    for software in test_softwares:
        path = launcher.find_software(software)
        if path:
            print(f"✅ {software}: {path}")
        else:
            print(f"❌ {software}: 未找到")
    
    # 测试2: 测试启动方法
    print("\n【测试2】测试启动方法")
    print("-"*60)
    
    test_commands = ["记事本", "计算器", "chrome"]
    for cmd in test_commands:
        print(f"\n测试: {cmd}")
        try:
            success = launcher.launch(cmd)
            print(f"  结果: {'成功' if success else '失败'}")
        except Exception as e:
            print(f"  异常: {e}")
    
    # 测试3: 测试软件映射
    print("\n【测试3】测试软件映射")
    print("-"*60)
    
    test_mappings = ["打开记事本", "启动计算器", "运行chrome"]
    for cmd in test_mappings:
        print(f"\n测试: {cmd}")
        try:
            success = launcher.launch(cmd)
            print(f"  结果: {'成功' if success else '失败'}")
        except Exception as e:
            print(f"  异常: {e}")
    
    # 测试4: 测试 _launch_path 方法
    print("\n【测试4】测试 _launch_path 方法")
    print("-"*60)
    
    # 测试记事本路径
    notepad_path = launcher.find_software("notepad")
    if notepad_path:
        print(f"记事本路径: {notepad_path}")
        try:
            success = launcher._launch_path(notepad_path)
            print(f"  启动结果: {'成功' if success else '失败'}")
        except Exception as e:
            print(f"  异常: {e}")
    else:
        print("❌ 未找到记事本")
    
    print("\n" + "="*60)
    print("✅ 所有测试完成！")
    print("="*60)

if __name__ == "__main__":
    test_software_launcher()