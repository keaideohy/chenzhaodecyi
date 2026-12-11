# -*- coding: utf-8 -*-
"""
测试修改后的屏幕文字识别功能
"""
import asyncio
from core.agent import PersonalAIAgent

async def test_screen_text_robust():
    """测试屏幕文字识别功能（鲁棒性）"""
    print("="*60)
    print("测试修改后的屏幕文字识别功能")
    print("="*60)
    
    # 创建 Agent 实例
    agent = PersonalAIAgent("test_user")
    print("✅ Agent 创建成功")
    
    # 测试 1: 测试获取屏幕文字
    print("\n【测试1】测试获取屏幕文字")
    print("-"*60)
    
    try:
        # 直接调用 DeepSeek 驱动的 _get_screen_text 方法
        screen_text = await agent.deepseek._get_screen_text()
        if screen_text:
            print(f"✅ 成功获取屏幕文字")
            print(f"识别到的文字长度: {len(screen_text)} 字符")
            print(f"前200字符: {screen_text[:200]}...")
        else:
            print("⚠️ 未识别到文字（可能是OCR未安装）")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试 2: 测试点击文字功能
    print("\n【测试2】测试点击文字功能")
    print("-"*60)
    
    try:
        # 测试点击 "开始" 按钮（Windows）
        clicked = await agent.deepseek._click_by_text("开始")
        print(f"点击 '开始' 按钮: {'成功' if clicked else '失败（可能是OCR未安装）'}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    # 测试 3: 测试剪贴板操作
    print("\n【测试3】测试剪贴板操作")
    print("-"*60)
    
    try:
        # 测试复制到剪贴板
        test_text = "测试剪贴板功能"
        await agent.deepseek._copy_to_clipboard(test_text)
        print(f"✅ 已复制文字到剪贴板: {test_text}")
        
        # 测试获取选中文字
        selected = await agent.deepseek._get_selected_text()
        if selected:
            print(f"✅ 获取选中文字: {selected}")
        else:
            print("⚠️ 未获取到选中文字（请先选中一些文字）")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    # 测试 4: 测试其他新增功能
    print("\n【测试4】测试其他新增功能")
    print("-"*60)
    
    try:
        # 测试粘贴功能
        await agent.deepseek._paste_from_clipboard()
        print("✅ 已执行粘贴操作")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    # 测试 5: 测试 launch 方法的智能识别
    print("\n【测试5】测试软件启动智能识别")
    print("-"*60)
    
    try:
        # 测试启动 Word
        from control.software_launcher import SoftwareLauncher
        launcher = SoftwareLauncher()
        # 测试智能识别软件名
        success = launcher.launch("word")
        print(f"启动 Word: {'成功' if success else '失败'}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    print("\n" + "="*60)
    print("✅ 所有测试完成！")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_screen_text_robust())