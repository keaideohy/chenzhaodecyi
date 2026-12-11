# -*- coding: utf-8 -*-
print("测试帮助信息更新...")
from core.agent import PersonalAIAgent

try:
    agent = PersonalAIAgent("test_user")
    print("✅ Agent 创建成功")
    
    result = agent._show_help()
    
    if result.get("success"):
        help_text = result.get("result", "")
        print("\n📚 帮助信息:")
        print("="*60)
        print(help_text)
        print("="*60)
        
        # 检查关键内容
        checks = [
            ("【学习相关】" in help_text, "学习相关部分"),
            ("学习结果" in help_text, "学习结果命令"),
            ("执行学习" in help_text, "执行学习命令"),
            ("我会观察您的操作" in help_text, "学习模式说明"),
        ]
        
        print("\n✅ 关键内容检查:")
        for check, desc in checks:
            status = "✅" if check else "❌"
            print(f"  {status} {desc}")
        
        all_passed = all(check for check, _ in checks)
        if all_passed:
            print("\n🎉 所有检查通过！帮助信息已成功更新。")
        else:
            print("\n⚠️ 部分检查未通过。")
    else:
        print(f"❌ 获取帮助信息失败: {result.get('error', '未知错误')}")
        
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()