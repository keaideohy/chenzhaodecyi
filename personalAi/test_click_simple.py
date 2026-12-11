# -*- coding: utf-8 -*-
"""
简单测试点击逻辑的备用方案
"""
import asyncio
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.deepseek_driver import DeepSeekDriver

async def test_click_simple():
    """简单测试点击逻辑的备用方案"""
    print("="*60)
    print("简单测试点击逻辑的备用方案")
    print("="*60)
    
    # 创建一个模拟的鼠标对象
    class MockMouse:
        def click(self, x=None, y=None):
            if x is not None and y is not None:
                print(f"点击坐标: ({x}, {y})")
            else:
                print("点击当前位置")
        
        def type_text(self, text):
            pass
        
        def press_key(self, key):
            pass
        
        def hotkey(self, *keys):
            pass
        
        def get_screen_size(self):
            return (1920, 1080)
    
    # 创建一个模拟的 API 管理器
    class MockAPI:
        async def call_api(self, prompt):
            return {"success": True, "result": "{\"steps\": []}"}
    
    # 创建一个模拟的启动器
    class MockLauncher:
        def launch(self, software):
            print(f"启动软件: {software}")
            return True
    
    # 创建一个模拟的窗口管理器
    class MockWindow:
        def get_active_window(self):
            return {"title": "测试窗口"}
    
    # 创建 DeepSeekDriver 实例
    driver = DeepSeekDriver(
        api_manager=MockAPI(),
        mouse=MockMouse(),
        launcher=MockLauncher(),
        window_manager=MockWindow()
    )
    print("✅ DeepSeekDriver 创建成功")
    
    # 测试 1: 测试坐标点击
    print("\n【测试1】测试坐标点击")
    print("-"*60)
    
    try:
        step = {
            "action": "click",
            "params": {"x": 100, "y": 100},
            "description": "点击坐标 (100, 100)"
        }
        result = await driver._execute_step(step)
        print(f"✅ 坐标点击执行: {result.get('success')}")
        print(f"   结果: {result.get('result')}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试 2: 测试文字点击（应该会使用备用方案）
    print("\n【测试2】测试文字点击")
    print("-"*60)
    
    try:
        step = {
            "action": "click",
            "params": {"text": "开始"},
            "description": "点击'开始'按钮"
        }
        result = await driver._execute_step(step)
        print(f"✅ 文字点击执行: {result.get('success')}")
        print(f"   结果: {result.get('result')}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试 3: 测试默认点击
    print("\n【测试3】测试默认点击")
    print("-"*60)
    
    try:
        step = {
            "action": "click",
            "params": {},
            "description": "点击当前位置"
        }
        result = await driver._execute_step(step)
        print(f"✅ 默认点击执行: {result.get('success')}")
        print(f"   结果: {result.get('result')}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)
    print("✅ 所有测试完成！")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_click_simple())