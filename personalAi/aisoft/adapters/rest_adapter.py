# -*- coding: utf-8 -*-
"""
REST API 适配器
"""
import requests
from typing import Dict
from .base_adapter import BaseAdapter

class RESTAdapter(BaseAdapter):
    """REST API 适配器"""
    
    def __init__(self, base_url: str, headers: Dict = None):
        self.base_url = base_url.rstrip("/")
        self.headers = headers or {}
        self.route_map = {}  # 可动态扩展
    
    def register_route(self, capability: str, method: str, path: str):
        """注册路由映射"""
        self.route_map[capability] = {
            "method": method.upper(),
            "path": path
        }
    
    def execute(self, capability: str, params: Dict) -> Dict:
        """执行 REST 调用"""
        route = self.route_map.get(capability)
        if not route:
            return {"error": f"Unknown capability: {capability}"}
        
        method = route["method"]
        path = route["path"]
        url = f"{self.base_url}{path}"
        
        try:
            if method == "GET":
                resp = requests.get(url, params=params, headers=self.headers, timeout=30)
            elif method == "POST":
                resp = requests.post(url, json=params, headers=self.headers, timeout=30)
            elif method == "PUT":
                resp = requests.put(url, json=params, headers=self.headers, timeout=30)
            elif method == "DELETE":
                resp = requests.delete(url, headers=self.headers, timeout=30)
            elif method == "PATCH":
                resp = requests.patch(url, json=params, headers=self.headers, timeout=30)
            else:
                return {"error": f"Unsupported method: {method}"}
            
            return {
                "status_code": resp.status_code,
                "data": resp.json() if resp.headers.get("content-type", "").startswith("application/json") else resp.text,
                "success": True
            }
            
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "success": False}
    
    def to_native_format(self, capability: str, params: Dict) -> Dict:
        """REST 格式已经直接可用"""
        return params


class MockAdapter(BaseAdapter):
    """Mock 适配器 - 用于测试"""
    
    def __init__(self, responses: Dict = None):
        self.responses = responses or {}
    
    def execute(self, capability: str, params: Dict) -> Dict:
        """返回预设的响应"""
        if capability in self.responses:
            return self.responses[capability]
        return {"error": f"No mock for {capability}", "success": False}
    
    def to_native_format(self, capability: str, params: Dict) -> Dict:
        return params