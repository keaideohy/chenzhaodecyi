# -*- coding: utf-8 -*-
"""
测试帮助信息更新
"""
from core.agent import PersonalAIAgent

def test_help_update():
    """测试帮助信息更新"""
    print("="*60)
    print("测试帮助信息更新")
    print("="*60)
    
    agent = PersonalAIAgent("test_user")
    
    # 获取帮助信息
    result = agent._show_help()
    
    if result.get("success"):
        help_text = result.get("result", "")
        
        print("\n📚 帮助信息:")
        print("="*60)
        print(help_text)
        print("="*60)
        
        # 检查关键内容
        checks = [
            ("【学习相关】" in help_text, "包含学习相关部分"),
            ("学习结果" in help_text, "包含学习结果命令"),
            ("学了什么" in help_text, "包含学了什么命令"),
            ("执行学习" in help_text, "包含执行学习命令"),
            ("操作学习结果" in help_text, "包含操作学习结果命令"),
            ("我会观察您的操作" in help_text, "包含学习模式说明"),
            ("【Word控制】" in help_text, "包含Word控制部分"),
            ("【软件控制】" in help_text, "包含软件控制部分"),
            ("【其他】" in help_text, "包含其他部分"),
        ]
        
        print("\n✅ 内容检查:")
        print("-"*60)
        for check, desc in checks:
            status = "✅" if check else "❌"
            print(f"  {status} {desc}")
        
        # 检查是否移除了不需要的内容
        removed_checks = [
            ("【鼠标控制】" not in help_text, "已移除鼠标控制部分"),
            ("【键盘控制】" not in help_text, "已移除键盘控制部分"),
            ("【窗口控制】" not in help_text, "已移除窗口控制部分"),
            ("【智能工作流】" not in help_text, "已移除智能工作流部分"),
            ("学习教程 [URL]" not in help_text, "已移除学习教程命令"),
        ]
        
        print("\n✅ 移除内容检查:")
        print("-"*60)
        for check, desc in removed_checks:
            status = "✅" if check else "❌"
            print(f"  {status} {desc}")
        
        # 统计命令数量
        learning_commands = [
            "开始学习", "结束学习", "学习结果", "学了什么",
            "执行学习", "操作学习结果", "学习总结",
            "查看习惯", "查看模式", "查看知识"
        ]
        
        print("\n📊 学习相关命令统计:")
        print("-"*60)
        print(f"  总计: {len(learning_commands)} 个命令")
        for cmd in learning_commands:
            if cmd in help_text:
                print(f"  ✅ {cmd}")
            else:
                print(f"  ❌ {cmd}")
        
        print("\n" + "="*60)
        print("✅ 帮助信息更新测试完成！")
        print("="*60)
        
        # 总结
        all_passed = all(check for check, _ in checks) and all(check for check, _ in removed_checks)
        if all_passed:
            print("\n🎉 所有检查通过！帮助信息已成功更新。")
        else:
            print("\n⚠️ 部分检查未通过，请检查帮助信息。")
    else:
        print(f"❌ 获取帮助信息失败: {result.get('error', '未知错误')}")

if __name__ == "__main__":
    test_help_update()