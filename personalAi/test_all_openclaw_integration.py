#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试所有OpenClaw集成功能
"""

import os
import sys
import json
sys.path.append(os.path.dirname(__file__))

print("=" * 60)
print("测试PersonalAI所有OpenClaw集成功能")
print("=" * 60)

def test_word_integration():
    """测试Word集成"""
    print("\n[TEST] 1. 测试Word集成")
    from control.mouse_keyboard import MouseKeyboard
    from control.word_controller import WordController
    
    mouse = MouseKeyboard()
    word_ctrl = WordController(mouse)
    
    if word_ctrl.enable_openclaw():
        print("[OK] Word OpenClaw连接成功")
        
        # 测试创建文档
        test_content = """Word集成测试文档

章节1: 介绍
这是通过OpenClaw集成的Word文档创建测试。

章节2: 功能
- 文档创建
- 内容编辑
- 格式设置

章节3: 结论
集成测试成功！"""
        
        file_path = word_ctrl.create_with_openclaw(
            title="Word集成测试",
            content=test_content,
            auto_open=False
        )
        
        if file_path:
            print(f"[OK] Word文档创建指令已生成")
            return True
    else:
        print("[WARN] Word OpenClaw连接失败")
    
    return False

def test_excel_integration():
    """测试Excel集成"""
    print("\n[TEST] 2. 测试Excel集成")
    from control.mouse_keyboard import MouseKeyboard
    from control.excel_controller import ExcelController
    
    mouse = MouseKeyboard()
    excel_ctrl = ExcelController(mouse)
    
    if excel_ctrl.enable_openclaw():
        print("[OK] Excel OpenClaw连接成功")
        
        # 测试数据
        test_data = {
            "销售数据": [
                ["月份", "销售额", "利润"],
                ["1月", 10000, 3000],
                ["2月", 12000, 3600],
                ["3月", 15000, 4500]
            ],
            "汇总": [
                ["总计", "平均值"],
                [37000, 12333]
            ]
        }
        
        file_path = excel_ctrl.create_with_openclaw(
            data=test_data,
            title="Excel集成测试",
            auto_open=False
        )
        
        if file_path:
            print(f"[OK] Excel文件创建指令已生成")
            return True
    else:
        print("[WARN] Excel OpenClaw连接失败")
    
    return False

def test_powerpoint_integration():
    """测试PowerPoint集成"""
    print("\n[TEST] 3. 测试PowerPoint集成")
    from control.mouse_keyboard import MouseKeyboard
    from control.powerpoint_controller import PowerPointController
    
    mouse = MouseKeyboard()
    ppt_ctrl = PowerPointController(mouse)
    
    if ppt_ctrl.enable_openclaw():
        print("[OK] PowerPoint OpenClaw连接成功")
        
        # 测试幻灯片
        test_slides = [
            {
                "title": "OpenClaw集成测试",
                "content": "演示文稿创建测试\nPersonalAI + OpenClaw集成",
                "layout": "title"
            },
            {
                "title": "功能展示",
                "content": "• Word文档创建\n• Excel数据处理\n• PPT演示制作",
                "layout": "title_and_content"
            },
            {
                "title": "技术架构",
                "content": "OpenClaw: 文档创建引擎\nPersonalAI: 自动化操作引擎",
                "layout": "two_content"
            }
        ]
        
        file_path = ppt_ctrl.create_with_openclaw(
            slides=test_slides,
            title="PPT集成测试",
            auto_open=False
        )
        
        if file_path:
            print(f"[OK] PowerPoint文件创建指令已生成")
            return True
    else:
        print("[WARN] PowerPoint OpenClaw连接失败")
    
    return False

def test_software_launcher():
    """测试软件启动器"""
    print("\n[TEST] 4. 测试软件启动器")
    from control.software_launcher import SoftwareLauncher
    
    launcher = SoftwareLauncher()
    
    # 测试查找软件
    print("测试查找软件...")
    software_list = ["word", "excel", "powerpoint", "wps", "chrome"]
    
    for software in software_list:
        path = launcher.find_software(software)
        if path:
            print(f"[OK] 找到 {software}: {path}")
        else:
            print(f"[WARN] 未找到 {software}")
    
    return True

def test_window_manager():
    """测试窗口管理器"""
    print("\n[TEST] 5. 测试窗口管理器")
    from control.window_manager import WindowManager
    
    try:
        wm = WindowManager()
        windows = wm.list_windows()
        
        print(f"当前窗口数量: {len(windows)}")
        if windows:
            print("前3个窗口:")
            for i, win in enumerate(windows[:3]):
                print(f"  {i+1}. {win['title'][:50]}...")
        
        return True
    except Exception as e:
        print(f"[WARN] 窗口管理器测试失败: {e}")
        return False

def create_integration_workflow():
    """创建集成工作流示例"""
    print("\n" + "=" * 60)
    print("集成工作流示例")
    print("=" * 60)
    
    workflow = """
=== PersonalAI + OpenClaw 集成工作流 ===

场景：自动生成项目报告

步骤1: OpenClaw创建文档
  - 创建Word报告文档
  - 创建Excel数据表格  
  - 创建PPT演示文稿

步骤2: PersonalAI处理文档
  - 打开Word，填入项目详情
  - 打开Excel，导入并分析数据
  - 打开PPT，应用公司模板

步骤3: 自动化操作
  - 窗口自动排列
  - 数据自动同步
  - 格式自动统一

步骤4: 最终输出
  - 保存所有文档
  - 打包发送邮件
  - 清理临时文件

=== 工作流结束 ===
"""
    
    print(workflow)
    
    # 创建工作流指令文件
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    workflow_file = os.path.join(desktop, "integration_workflow.txt")
    
    with open(workflow_file, "w", encoding="utf-8") as f:
        f.write(workflow)
        f.write("\n\n=== 具体操作指令 ===\n")
        f.write("""
1. 在OpenClaw中执行:
   使用word-docx技能创建项目报告文档
   使用excel-xlsx技能创建项目数据表格
   使用powerpoint-pptx技能创建项目演示文稿

2. 在PersonalAI中执行:
   打开并编辑Word文档
   打开并处理Excel数据
   打开并美化PPT演示

3. 自动化脚本:
   监控文件变化
   自动执行操作
   生成最终报告
""")
    
    print(f"[OK] 工作流文件已保存: {workflow_file}")
    return workflow_file

def main():
    """主测试函数"""
    print("开始测试所有OpenClaw集成功能...")
    print("请确保OpenClaw正在运行 (openclaw gateway status)")
    print()
    
    results = {
        "word": test_word_integration(),
        "excel": test_excel_integration(),
        "powerpoint": test_powerpoint_integration(),
        "software_launcher": test_software_launcher(),
        "window_manager": test_window_manager()
    }
    
    # 创建集成工作流
    workflow_file = create_integration_workflow()
    
    # 输出测试结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    success_count = sum(1 for r in results.values() if r)
    total_count = len(results)
    
    for name, result in results.items():
        status = "[OK]" if result else "[FAIL]"
        print(f"{name:20} {status}")
    
    print(f"\n成功率: {success_count}/{total_count} ({success_count/total_count*100:.1f}%)")
    
    if success_count > 0:
        print("\n[SUCCESS] OpenClaw集成测试部分成功！")
        print(f"工作流文件: {workflow_file}")
        print("\n下一步:")
        print("1. 按照工作流文件中的指令操作")
        print("2. 测试具体的文档创建和打开功能")
        print("3. 开发自动化脚本实现完整工作流")
    else:
        print("\n[WARN] OpenClaw集成测试失败")
        print("请检查:")
        print("1. OpenClaw是否运行")
        print("2. 网络连接是否正常")
        print("3. 相关技能是否安装")

if __name__ == "__main__":
    main()