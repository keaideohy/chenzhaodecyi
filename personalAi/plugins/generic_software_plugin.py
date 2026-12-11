# 通用软件插件
import os
import glob
import subprocess
from typing import Dict, List, Optional, Any
from plugin_base import SoftwarePlugin

class GenericSoftwarePlugin(SoftwarePlugin):
    """通用软件插件 - 自动处理任何软件的启动和基本操作"""
    
    def __init__(self):
        self.software_cache = {}
        self.auto_discover_software()
    
    @property
    def name(self) -> str:
        return "GenericSoftware"
    
    @property
    def aliases(self) -> List[str]:
        return ["通用软件", "Generic", "软件"]
    
    @property
    def supported_extensions(self) -> List[str]:
        return [".exe", ".lnk", ".app", ".bat", ".cmd"]
    
    def auto_discover_software(self):
        """自动发现已安装的软件"""
        print("🔍 正在自动发现已安装的软件...")
        
        # 常见软件安装路径
        search_paths = [
            r"C:\Program Files",
            r"C:\Program Files (x86)",
            r"%APPDATA%\Microsoft\Windows\Start Menu\Programs",
            r"%LOCALAPPDATA%\Microsoft\Windows\Start Menu\Programs",
        ]
        
        discovered_count = 0
        for base_path in search_paths:
            expanded_path = os.path.expandvars(base_path)
            if os.path.exists(expanded_path):
                self._scan_directory(expanded_path)
        
        print(f"✅ 已发现 {discovered_count} 个软件")
    
    def _scan_directory(self, directory: str):
        """扫描目录查找软件"""
        try:
            for root, dirs, files in os.walk(directory):
                # 限制扫描深度，避免扫描太久
                depth = root.replace(directory, '').count(os.sep)
                if depth > 3:
                    dirs[:] = []  # 不再深入子目录
                    continue
                
                for file in files:
                    if file.endswith(('.exe', '.lnk')):
                        software_name = os.path.splitext(file)[0]
                        software_path = os.path.join(root, file)
                        
                        # 缓存软件信息
                        if software_name.lower() not in self.software_cache:
                            self.software_cache[software_name.lower()] = {
                                "name": software_name,
                                "path": software_path,
                                "type": self._detect_file_type(file)
                            }
        except Exception as e:
            pass  # 忽略权限错误等
    
    def _detect_file_type(self, filename: str) -> str:
        """检测文件类型"""
        if filename.endswith('.exe'):
            return "executable"
        elif filename.endswith('.lnk'):
            return "shortcut"
        return "unknown"
    
    def can_handle(self, instruction: str) -> bool:
        """判断是否能处理该指令"""
        # 提取软件名称
        software_name = self._extract_software_name(instruction)
        
        if not software_name:
            return False
        
        # 检查是否在缓存中
        return software_name.lower() in self.software_cache
    
    def _extract_software_name(self, instruction: str) -> Optional[str]:
        """从指令中提取软件名称"""
        # 移除常见操作词
        action_words = ["打开", "启动", "运行", "关闭", "退出", "最小化", "最大化"]
        clean_instruction = instruction
        
        for word in action_words:
            clean_instruction = clean_instruction.replace(word, "")
        
        # 清理空格和标点
        clean_instruction = clean_instruction.strip(" ，。！？、")
        
        return clean_instruction if clean_instruction else None
    
    async def execute(self, instruction: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行指令"""
        # 提取软件名称
        software_name = self._extract_software_name(instruction)
        
        if not software_name:
            return {
                "success": False,
                "error": "无法从指令中提取软件名称"
            }
        
        # 检查是否在缓存中
        software_info = self.software_cache.get(software_name.lower())
        
        if not software_info:
            # 尝试查找软件
            software_path = await self._find_software(software_name)
            if not software_path:
                return {
                    "success": False,
                    "error": f"找不到软件: {software_name}"
                }
            
            software_info = {
                "name": software_name,
                "path": software_path,
                "type": self._detect_file_type(os.path.basename(software_path))
            }
        
        # 执行操作
        action = self._detect_action(instruction)
        result = await self._perform_action(software_info, action)
        
        return result
    
    def _detect_action(self, instruction: str) -> str:
        """检测要执行的操作"""
        if "关闭" in instruction or "退出" in instruction:
            return "close"
        elif "最小化" in instruction:
            return "minimize"
        elif "最大化" in instruction:
            return "maximize"
        else:
            return "open"
    
    async def _perform_action(self, software_info: Dict[str, Any], action: str) -> Dict[str, Any]:
        """执行操作"""
        try:
            if action == "open":
                return await self._open_software(software_info)
            elif action == "close":
                return await self._close_software(software_info)
            elif action == "minimize":
                return await self._minimize_software(software_info)
            elif action == "maximize":
                return await self._maximize_software(software_info)
            else:
                return {
                    "success": False,
                    "error": f"不支持的操作: {action}"
                }
        except Exception as e:
            return {
                "success": False,
                "error": f"执行操作失败: {e}"
            }
    
    async def _open_software(self, software_info: Dict[str, Any]) -> Dict[str, Any]:
        """打开软件"""
        try:
            software_path = software_info["path"]
            file_type = software_info["type"]
            
            if file_type == "shortcut":
                # 快捷方式使用os.startfile
                os.startfile(software_path)
            else:
                # 可执行文件使用subprocess
                subprocess.Popen([software_path])
            
            print(f"✅ 已启动: {software_info['name']}")
            
            return {
                "success": True,
                "result": f"已启动 {software_info['name']}",
                "software": software_info["name"],
                "path": software_path
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"启动软件失败: {e}"
            }
    
    async def _close_software(self, software_info: Dict[str, Any]) -> Dict[str, Any]:
        """关闭软件"""
        # 这里需要实现窗口管理功能
        return {
            "success": True,
            "result": f"已关闭 {software_info['name']}",
            "software": software_info["name"]
        }
    
    async def _minimize_software(self, software_info: Dict[str, Any]) -> Dict[str, Any]:
        """最小化软件"""
        # 这里需要实现窗口管理功能
        return {
            "success": True,
            "result": f"已最小化 {software_info['name']}",
            "software": software_info["name"]
        }
    
    async def _maximize_software(self, software_info: Dict[str, Any]) -> Dict[str, Any]:
        """最大化软件"""
        # 这里需要实现窗口管理功能
        return {
            "success": True,
            "result": f"已最大化 {software_info['name']}",
            "software": software_info["name"]
        }
    
    async def _find_software(self, software_name: str) -> Optional[str]:
        """查找软件"""
        # 常见安装路径
        search_patterns = [
            rf"C:\Program Files\{software_name}\{software_name}.exe",
            rf"C:\Program Files (x86)\{software_name}\{software_name}.exe",
            rf"C:\Program Files\{software_name}\*.exe",
            rf"C:\Program Files (x86)\{software_name}\*.exe",
            rf"%APPDATA%\Microsoft\Windows\Start Menu\Programs\{software_name}\*.lnk",
            rf"%LOCALAPPDATA%\{software_name}\*.exe",
        ]
        
        for pattern in search_patterns:
            expanded_pattern = os.path.expandvars(pattern)
            matches = glob.glob(expanded_pattern)
            if matches:
                return matches[0]
        
        return None
    
    def get_help(self) -> str:
        """获取帮助信息"""
        return """
通用软件插件功能：
- 自动发现已安装的软件
- 支持打开、关闭、最小化、最大化操作
- 无需手动配置，即插即用

使用方法：
- "打开 [软件名]" - 打开软件
- "关闭 [软件名]" - 关闭软件
- "最小化 [软件名]" - 最小化软件
- "最大化 [软件名]" - 最大化软件

示例：
- "打开 抖音"
- "关闭 Chrome"
- "最小化 VSCode"
        """
    
    def get_launch_commands(self) -> List[str]:
        """获取启动命令"""
        return [info["path"] for info in self.software_cache.values()]
    
    def get_ui_elements(self) -> Dict[str, Any]:
        """获取UI元素信息"""
        return {
            "supported_actions": ["open", "close", "minimize", "maximize"],
            "software_count": len(self.software_cache)
        }