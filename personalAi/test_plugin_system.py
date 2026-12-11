# 测试插件系统
import asyncio
import sys
import os

# 添加插件目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'plugins'))

from plugins import PluginManager, AutoLearnPlugin, GenericSoftwarePlugin

async def test_plugin_system():
    print("=== 测试插件系统 ===")
    
    # 初始化插件管理器
    print("\n1. 初始化插件管理器...")
    plugin_manager = PluginManager()
    
    # 显示已加载的插件
    print("\n2. 已加载的插件:")
    for plugin in plugin_manager.get_all_plugins():
        print(f"   - {plugin.name}: {plugin.aliases}")
    
    # 测试通用软件插件
    print("\n3. 测试通用软件插件:")
    generic_plugin = plugin_manager.get_plugin("GenericSoftware")
    if generic_plugin:
        print(f"   ✅ 找到通用软件插件")
        print(f"   支持的扩展名: {generic_plugin.supported_extensions}")
        print(f"   缓存的软件数量: {len(generic_plugin.software_cache)}")
        
        # 测试处理指令
        test_instructions = [
            "打开 抖音",
            "关闭 Chrome",
            "最小化 VSCode"
        ]
        
        for instruction in test_instructions:
            can_handle = generic_plugin.can_handle(instruction)
            print(f"   指令 '{instruction}': {'✅ 可处理' if can_handle else '❌ 不可处理'}")
    
    # 测试自动学习插件
    print("\n4. 测试自动学习插件:")
    auto_learn_plugin = plugin_manager.get_plugin("AutoLearn")
    if auto_learn_plugin:
        print(f"   ✅ 找到自动学习插件")
        print(f"   别名: {auto_learn_plugin.aliases}")
        
        # 测试学习软件
        test_software = "抖音"
        print(f"\n   开始学习软件: {test_software}")
        result = await auto_learn_plugin.execute(f"学习 {test_software}", {})
        print(f"   学习结果: {result.get('success')}")
        
        if result.get('success'):
            print(f"   软件路径: {result.get('path')}")
            print(f"   识别特征: {len(result.get('features', {}))} 个")
    
    # 显示插件帮助
    print("\n5. 插件帮助信息:")
    print(plugin_manager.get_plugin_help())
    
    print("\n✅ 插件系统测试完成！")

if __name__ == "__main__":
    asyncio.run(test_plugin_system())