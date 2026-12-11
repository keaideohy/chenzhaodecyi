# 插件基类
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any

class SoftwarePlugin(ABC):
    """软件插件基类"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """插件名称"""
        pass
    
    @property
    @abstractmethod
    def aliases(self) -> List[str]:
        """软件别名列表"""
        pass
    
    @property
    @abstractmethod
    def supported_extensions(self) -> List[str]:
        """支持的文件扩展名"""
        pass
    
    @abstractmethod
    def can_handle(self, instruction: str) -> bool:
        """判断是否能处理该指令"""
        pass
    
    @abstractmethod
    async def execute(self, instruction: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行指令"""
        pass
    
    @abstractmethod
    def get_help(self) -> str:
        """获取帮助信息"""
        pass
    
    def get_launch_commands(self) -> List[str]:
        """获取启动命令"""
        return []
    
    def get_ui_elements(self) -> Dict[str, Any]:
        """获取UI元素信息"""
        return {}