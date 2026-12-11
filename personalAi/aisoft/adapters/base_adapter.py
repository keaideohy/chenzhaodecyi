# -*- coding: utf-8 -*-
"""
适配器基类
"""
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseAdapter(ABC):
    """适配器抽象基类"""
    
    @abstractmethod
    def execute(self, capability: str, params: Dict) -> Dict:
        """执行能力"""
        pass
    
    @abstractmethod
    def to_native_format(self, capability: str, params: Dict) -> Any:
        """转换为软件原生格式"""
        pass
    
    def validate_params(self, params: Dict, required: list) -> bool:
        """验证参数"""
        for key in required:
            if key not in params:
                return False
        return True