# -*- coding: utf-8 -*-
"""
安全层 - 危险操作防护和审计日志
"""
import json
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

class Guard:
    """安全防护和审计"""
    
    DEFAULT_POLICY = {
        "dangerous_capabilities": [
            "drop_database", "delete_all", "format_disk", 
            "shutdown_system", "kill_process", "remove_recursive"
        ],
        "require_confirmation": [
            "update_all", "batch_delete", "bulk_update",
            "execute_script", "install_package"
        ],
        "max_concurrent_ops": 5,
        "rate_limit_per_minute": 60,
        "allowed_software": [],  # 空表示允许所有
        "blocked_software": []
    }
    
    def __init__(self, config_path: str = None):
        self.policy = self.DEFAULT_POLICY.copy()
        self.audit_log: List[Dict] = []
        self._load_policy(config_path)
    
    def _load_policy(self, config_path: str = None):
        """加载安全策略"""
        if config_path and Path(config_path).exists():
            try:
                with open(config_path, encoding="utf-8") as f:
                    user_policy = json.load(f)
                    self.policy.update(user_policy)
                    print(f"[AISOFT] 安全策略已加载: {config_path}")
            except Exception as e:
                print(f"[AISOFT] 策略加载失败: {e}")
    
    def save_policy(self, config_path: str = "security_policy.json"):
        """保存安全策略"""
        try:
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(self.policy, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[AISOFT] 策略保存失败: {e}")
            return False
    
    def check(self, capability: str, params: Dict, user_context: Dict = None) -> Dict:
        """安全检查"""
        user_context = user_context or {}
        
        # 1. 检查是否危险操作
        if capability in self.policy.get("dangerous_capabilities", []):
            return {
                "allowed": False,
                "reason": "dangerous_operation",
                "requires": "explicit_confirmation",
                "capability": capability
            }
        
        # 2. 检查是否需要确认
        if capability in self.policy.get("require_confirmation", []):
            return {
                "allowed": True,
                "requires_confirmation": True,
                "warning": f"Capability '{capability}' may have significant impact"
            }
        
        # 3. 软件白/黑名单检查
        software_id = params.get("software_id") or user_context.get("software_id", "")
        if self.policy.get("blocked_software") and software_id in self.policy["blocked_software"]:
            return {
                "allowed": False,
                "reason": "software_blocked",
                "software_id": software_id
            }
        
        if self.policy.get("allowed_software") and software_id not in self.policy["allowed_software"]:
            return {
                "allowed": False,
                "reason": "software_not_allowed",
                "software_id": software_id
            }
        
        # 4. 记录审计
        self._audit(capability, params, user_context)
        
        return {"allowed": True}
    
    def _audit(self, capability: str, params: Dict, user_context: Dict):
        """记录审计日志"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "capability": capability,
            "params_keys": list(params.keys()),
            "user": user_context.get("user_id", user_context.get("name", "unknown")),
            "session_id": user_context.get("session_id", "")
        }
        
        # 敏感参数脱敏
        safe_params = {}
        sensitive_keys = ["password", "token", "secret", "api_key", "credential"]
        for k, v in params.items():
            if any(s in k.lower() for s in sensitive_keys):
                safe_params[k] = "***"
            else:
                safe_params[k] = v
        
        entry["params"] = safe_params
        self.audit_log.append(entry)
        
        # 保持日志在合理大小
        if len(self.audit_log) > 1000:
            self.audit_log = self.audit_log[-500:]
    
    def get_audit_log(self, limit: int = 100) -> List[Dict]:
        """获取审计日志"""
        return self.audit_log[-limit:]
    
    def export_audit_log(self, filepath: str) -> bool:
        """导出审计日志到文件"""
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(self.audit_log, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[AISOFT] 审计日志导出失败: {e}")
            return False
    
    def add_dangerous(self, capability: str):
        """添加危险能力到黑名单"""
        if "dangerous_capabilities" not in self.policy:
            self.policy["dangerous_capabilities"] = []
        if capability not in self.policy["dangerous_capabilities"]:
            self.policy["dangerous_capabilities"].append(capability)
    
    def remove_dangerous(self, capability: str):
        """从黑名单移除"""
        if capability in self.policy.get("dangerous_capabilities", []):
            self.policy["dangerous_capabilities"].remove(capability)
    
    def clear_audit(self):
        """清空审计日志"""
        self.audit_log = []