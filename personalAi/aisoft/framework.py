# -*- coding: utf-8 -*-
"""
AISOFT Framework - AI Software Operation Framework
主入口 - 整合所有模块
"""

import json
from typing import Dict, Optional

from .discovery.auto_discover import AutoDiscover
from .executor.jsonrpc_executor import JSONRPCExecutor
from .store.manifest_store import ManifestStore
from .security.guard import Guard
from .state.state_manager import StateManager

class AISOFTFramework:
    """AISOFT Framework 主类"""
    
    def __init__(self, software_config: Dict, options: Dict = None):
        """初始化框架
        
        Args:
            software_config: 软件配置，包含:
                - id: 软件标识
                - type: 软件类型 (rest_api/gui/cli/windows)
                - url: API 地址 (如果是 REST)
                - rest_api: REST API 配置
                - gui: GUI 配置
                - cli: CLI 配置
            options: 可选配置
                - cache_dir: 缓存目录
                - auto_discover: 是否自动发现 (默认 True)
                - max_cache_age: 缓存有效期(小时，默认 24)
        """
        options = options or {}
        
        self.config = software_config
        self.software_id = software_config.get("id", "unknown_software")
        
        # 初始化各层
        self.store = ManifestStore(options.get("cache_dir"))
        self.guard = Guard()
        self.state = StateManager()
        
        # Manifest（能力清单）
        self.manifest = self._get_manifest(
            auto_discover=options.get("auto_discover", True),
            max_age_hours=options.get("max_cache_age", 24)
        )
        
        # 初始化执行器
        self.executor = JSONRPCExecutor(software_config)
        
        print(f"[AISOFT] 框架初始化完成: {self.software_id}")
    
    def _get_manifest(self, auto_discover: bool = True, max_age_hours: int = 24):
        """获取能力清单"""
        # 尝试从缓存加载
        cached = self.store.load(self.software_id)
        
        if cached and not self.store.needs_update(self.software_id, max_age_hours):
            print(f"[AISOFT] 从缓存加载 Manifest: {self.software_id}")
            return cached
        
        # 需要自动发现
        if auto_discover:
            print(f"[AISOFT] 自动发现能力: {self.software_id}...")
            discoverer = AutoDiscover(
                target=self.config.get("url"),
                software_type=self.software_id,
                config=self.config
            )
            manifest = discoverer.discover()
            
            # 保存到缓存
            self.store.save(self.software_id, manifest)
            
            return manifest
        
        return {"id": self.software_id, "version": "1.0", "capabilities": []}
    
    def execute(self, json_rpc_command: str, user_context: Dict = None) -> str:
        """执行 AI 指令
        
        Args:
            json_rpc_command: JSON-RPC 格式的指令
            user_context: 用户上下文（用于安全审计）
        
        Returns:
            JSON-RPC 格式的响应
        """
        user_context = user_context or {}
        
        # 解析指令
        try:
            cmd = json.loads(json_rpc_command)
        except json.JSONDecodeError:
            return json.dumps({
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "Invalid JSON"}
            }, ensure_ascii=False)
        
        method = cmd.get("method", "")
        params = cmd.get("params", {})
        request_id = cmd.get("id")
        
        # 安全检查
        check_result = self.guard.check(method, params, user_context)
        if not check_result.get("allowed", False):
            return json.dumps({
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32099,
                    "message": f"Security check failed: {check_result.get('reason', 'unknown')}"
                }
            }, ensure_ascii=False)
        
        # 执行
        result = self.executor.execute(json_rpc_command)
        
        # 更新状态
        try:
            result_obj = json.loads(result)
            if "result" in result_obj and isinstance(result_obj["result"], dict):
                if "state" in result_obj["result"]:
                    self.state.update(result_obj["result"]["state"], {"method": method})
                elif result_obj["result"].get("success"):
                    # 通用成功状态更新
                    self.state.update({
                        "last_operation": method,
                        "last_success": result_obj["result"].get("success", False),
                        "last_params": params
                    }, {"method": method})
        except:
            pass
        
        return result
    
    def execute_direct(self, adapter_capability: str, params: Dict = None) -> Dict:
        """直接执行（不通过 JSON-RPC）
        
        Args:
            adapter_capability: 格式 "adapter.capability"，如 "gui.click"
            params: 执行参数
        """
        params = params or {}
        
        if "." not in adapter_capability:
            return {"error": "Invalid format, use 'adapter.capability'"}
        
        adapter_name, capability = adapter_capability.split(".", 1)
        
        # 安全检查
        check_result = self.guard.check(capability, params, {})
        if not check_result.get("allowed", False):
            return {"error": f"Security check failed: {check_result.get('reason')}"}
        
        return self.executor.execute_direct(adapter_name, capability, params)
    
    def get_manifest(self) -> Dict:
        """获取能力清单"""
        return self.manifest
    
    def get_state(self) -> Dict:
        """获取当前状态"""
        return self.state.get_state()
    
    def refresh_manifest(self) -> Dict:
        """强制刷新能力清单"""
        print(f"[AISOFT] 强制刷新 Manifest: {self.software_id}")
        
        discoverer = AutoDiscover(
            target=self.config.get("url"),
            software_type=self.software_id,
            config=self.config
        )
        manifest = discoverer.discover()
        
        self.store.save(self.software_id, manifest)
        self.manifest = manifest
        
        return manifest
    
    def get_capabilities(self, adapter_type: str = None) -> Dict:
        """获取能力列表
        
        Args:
            adapter_type: 可选，筛选特定适配器类型
        """
        return self.executor.list_capabilities(adapter_type)
    
    def get_audit_log(self, limit: int = 100) -> list:
        """获取审计日志"""
        return self.guard.get_audit_log(limit)
    
    def get_framework_info(self) -> Dict:
        """获取框架信息"""
        return {
            "software_id": self.software_id,
            "software_type": self.config.get("type"),
            "manifest_version": self.manifest.get("version"),
            "capabilities_count": len(self.manifest.get("capabilities", [])),
            "adapters": self.executor.list_adapters(),
            "cache_valid": not self.store.needs_update(self.software_id),
            "state_history_size": len(self.state.state_history)
        }


# ========== 便捷工厂函数 ==========

def create_rest_software(software_id: str, base_url: str, routes: Dict = None) -> AISOFTFramework:
    """创建 REST API 软件的框架实例"""
    config = {
        "id": software_id,
        "type": "rest_api",
        "url": base_url,
        "rest_api": {
            "base_url": base_url,
            "routes": routes or {}
        }
    }
    return AISOFTFramework(config)


def create_gui_software(software_id: str, window_title: str) -> AISOFTFramework:
    """创建 GUI 软件的框架实例"""
    config = {
        "id": software_id,
        "type": "gui",
        "gui": {
            "window_title": window_title
        }
    }
    return AISOFTFramework(config)


def create_cli_software(software_id: str, command: str, commands: Dict = None) -> AISOFTFramework:
    """创建 CLI 软件的框架实例"""
    config = {
        "id": software_id,
        "type": "cli",
        "cli": {
            "command": command,
            "commands": commands or {}
        }
    }
    return AISOFTFramework(config)