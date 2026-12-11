# 插件管理器
import os
import importlib
import glob
from typing import Dict, List, Optional, Any
from plugin_base import SoftwarePlugin

class PluginManager:
    """插件管理器 - 自动发现和管理软件插件"""
    
    def __init__(self, plugin_dir: str = None):
        self.plugins: Dict[str, SoftwarePlugin] = {}
        self.plugin_dir = plugin_dir or os.path.dirname(__file__)
        self.auto_discover()
    
    def auto_discover(self):
        """自动发现插件"""
        # 查找所有插件文件
        plugin_files = glob.glob(os.path.join(self.plugin_dir, "*_plugin.py"))
        
        for plugin_file in plugin_files:
            try:
                # 动态导入插件模块
                module_name = os.path.basename(plugin_file)[:-3]  # 移除.py
                module = importlib.import_module(f"plugins.{module_name}")
                
                # 查找插件类
                for attr_name in dir(module):
                    attr = getattr(module, attr_name)
                    if (isinstance(attr, type) and 
                        issubclass(attr, SoftwarePlugin) and 
                        attr != SoftwarePlugin):
                        # 实例化插件
                        plugin = attr()
                        self.register_plugin(plugin)
                        print(f"✅ 已加载插件: {plugin.name}")
            except Exception as e:
                print(f"❌ 加载插件失败 {plugin_file}: {e}")
    
    def register_plugin(self, plugin: SoftwarePlugin):
        """注册插件"""
        self.plugins[plugin.name.lower()] = plugin
    
    def get_plugin(self, name: str) -> Optional[SoftwarePlugin]:
        """获取插件"""
        name_lower = name.lower()
        
        # 直接匹配
        if name_lower in self.plugins:
            return self.plugins[name_lower]
        
        # 通过别名匹配
        for plugin in self.plugins.values():
            if name_lower in [alias.lower() for alias in plugin.aliases]:
                return plugin
        
        return None
    
    def find_plugin_for_instruction(self, instruction: str) -> Optional[SoftwarePlugin]:
        """为指令找到合适的插件"""
        for plugin in self.plugins.values():
            if plugin.can_handle(instruction):
                return plugin
        return None
    
    def get_all_plugins(self) -> List[SoftwarePlugin]:
        """获取所有插件"""
        return list(self.plugins.values())
    
    def get_plugin_help(self) -> str:
        """获取所有插件的帮助信息"""
        help_text = "\n" + "="*60 + "\n"
        help_text += "🔌 可用插件\n"
        help_text += "="*60 + "\n"
        
        for plugin in self.plugins.values():
            help_text += f"\n【{plugin.name}】\n"
            help_text += f"别名: {', '.join(plugin.aliases)}\n"
            help_text += f"帮助: {plugin.get_help()}\n"
        
        help_text += "\n" + "="*60 + "\n"
        return help_text
    
    async def execute_instruction(self, instruction: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """使用插件执行指令"""
        plugin = self.find_plugin_for_instruction(instruction)
        
        if plugin:
            return await plugin.execute(instruction, context)
        else:
            return {
                "success": False,
                "error": f"没有找到能处理该指令的插件: {instruction}"
            }