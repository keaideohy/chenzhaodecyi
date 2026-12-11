#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单OpenClaw集成测试
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

print("=== OpenClaw集成测试 ===")

try:
    from control.mouse_keyboard import MouseKeyboard
    from control.word_controller import WordController
    
    print("1. 初始化控制器...")
    mouse = MouseKeyboard()
    word_ctrl = WordController(mouse)
    
    print("2. 测试OpenClaw连接...")
    if word_ctrl.enable_openclaw():
        print("[OK] OpenClaw连接成功")
        
        print("3. 获取状态...")
        status = word_ctrl.get_openclaw_status()
        print(f"   状态: {status}")
        
        print("4. 测试创建文档...")
        file_path = word_ctrl.create_with_openclaw(
            title="测试文档",
            content="这是一个测试文档，通过OpenClaw集成创建。",
            auto_open=False  # 先不自动打开
        )
        
        if file_path:
            print(f"[OK] 文档创建成功: {file_path}")
            
            print("5. 测试读取文档...")
            content = word_ctrl.read_with_openclaw(file_path)
            if content:
                print(f"[OK] 读取成功，内容长度: {len(content)}")
            else:
                print("[WARN] 读取失败（可能是OpenClaw技能限制）")
            
            print("6. 测试编辑文档...")
            edits = {"add_text": "\n\n---\n编辑测试完成。"}
            if word_ctrl.edit_with_openclaw(file_path, edits):
                print("[OK] 编辑命令发送成功")
            else:
                print("[WARN] 编辑失败（可能是OpenClaw技能限制）")
            
            print("\n=== 测试完成 ===")
            print(f"文档路径: {file_path}")
            print("你可以手动打开查看文档。")
        else:
            print("[ERROR] 文档创建失败")
            print("可能原因:")
            print("1. OpenClaw未运行word-docx技能")
            print("2. API端点不正确")
            print("3. 网络连接问题")
    else:
        print("[ERROR] OpenClaw连接失败")
        print("请确保OpenClaw正在运行:")
        print("  openclaw gateway start")
        
except ImportError as e:
    print(f"[ERROR] 导入失败: {e}")
    print("请检查control目录中的文件")
except Exception as e:
    print(f"[ERROR] 测试异常: {e}")
    import traceback
    traceback.print_exc()

print("\n=== 测试结束 ===")