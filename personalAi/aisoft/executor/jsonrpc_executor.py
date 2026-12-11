# -*- coding: utf-8 -*-
"""
JSON-RPC 执行器
"""
import json
import uuid
from typing import Dict, Optional
from ..adapters.rest_adapter import RESTAdapter, MockAdapter
from ..adapters.gui_adapter import GUIAdapter
from ..adapters.cli_adapter import CLIAdapter, SubprocessAdapter

class JSONRPCExecutor:
    """JSON-RPC 指令执行器"""
    
    def __init__(self, software_config: Dict):
        self.adapters = {}
        self.session_id = str(uuid.uuid4())
        self._init_adapters(software_config)
    
    def _init_adapters(self, config: Dict):
        """根据配置初始化适配器"""
        # REST API
        if config.get("rest_api"):
            base_url = config["rest_api"].get("base_url", "")
            headers = config["rest_api"].get("headers", {})
            adapter = RESTAdapter(base_url, headers)
            
            # 注册路由
            routes = config["rest_api"].get("routes", {})
            for capability, route in routes.items():
                method = route.get("method", "GET")
                path = route.get("path", "")
                adapter.register_route(capability, method, path)
            
            self.adapters["rest"] = adapter
        
        # GUI
        if config.get("gui"):
            window_title = config["gui"].get("window_title", "")
            adapter = GUIAdapter(window_title, config["gui"])
            adapter.initialize()
            self.adapters["gui"] = adapter
        
        # CLI
        if config.get("cli"):
            command = config["cli"].get("command", "")
            working_dir = config["cli"].get("working_dir")
            adapter = CLIAdapter(command, working_dir)
            
            # 注册命令
            commands = config["cli"].get("commands", {})
            for capability, template in commands.items():
                adapter.register_command(capability, template)
            
            self.adapters["cli"] = adapter
        
        # Subprocess (通用)
        self.adapters["subprocess"] = SubprocessAdapter()
    
    def execute(self, json_rpc_request: str) -> str:
        """执行 JSON-RPC 请求"""
        try:
            request = json.loads(json_rpc_request)
        except json.JSONDecodeError:
            return self._error_response(None, -32700, "Invalid JSON")
        
        method = request.get("method", "")
        params = request.get("params", {})
        request_id = request.get("id")
        
        # 解析 adapter.capability 格式
        if "." in method:
            adapter_name, capability = method.split(".", 1)
        else:
            return self._error_response(request_id, -32600, "Invalid method format")
        
        # 获取适配器
        adapter = self.adapters.get(adapter_name)
        if not adapter:
            return self._error_response(request_id, -32001, f"Adapter '{adapter_name}' not found")
        
        # 执行
        try:
            result = adapter.execute(capability, params)
            return json.dumps({
                "jsonrpc": "2.0",
                "id": request_id,
                "result": result
            }, ensure_ascii=False)
        except Exception as e:
            return self._error_response(request_id, -32000, str(e))
    
    def execute_direct(self, adapter_name: str, capability: str, params: Dict) -> Dict:
        """直接执行（不使用 JSON-RPC）"""
        adapter = self.adapters.get(adapter_name)
        if not adapter:
            return {"error": f"Adapter '{adapter_name}' not found"}
        
        try:
            return adapter.execute(capability, params)
        except Exception as e:
            return {"error": str(e)}
    
    def _error_response(self, request_id, code: int, message: str) -> str:
        return json.dumps({
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": code, "message": message}
        }, ensure_ascii=False)
    
    def list_adapters(self) -> list:
        """列出可用适配器"""
        return list(self.adapters.keys())
    
    def list_capabilities(self, adapter_name: str = None) -> Dict:
        """列出能力"""
        if adapter_name:
            adapter = self.adapters.get(adapter_name)
            if hasattr(adapter, 'route_map'):
                return {"capabilities": list(adapter.route_map.keys())}
            elif hasattr(adapter, 'command_map'):
                return {"capabilities": list(adapter.command_map.keys())}
            elif hasattr(adapter, 'element_map'):
                return {"capabilities": list(adapter.element_map.keys())}
            return {"capabilities": []}
        
        result = {}
        for name, adapter in self.adapters.items():
            if hasattr(adapter, 'route_map'):
                caps = list(adapter.route_map.keys())
            elif hasattr(adapter, 'command_map'):
                caps = list(adapter.command_map.keys())
            elif hasattr(adapter, 'element_map'):
                caps = list(adapter.element_map.keys())
            else:
                caps = []
            result[name] = caps
        return result