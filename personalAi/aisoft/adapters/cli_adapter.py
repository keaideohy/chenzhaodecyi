# -*- coding: utf-8 -*-
"""
CLI 适配器 - 控制命令行软件
"""
import subprocess
import shlex
from typing import Dict, List
from .base_adapter import BaseAdapter

class CLIAdapter(BaseAdapter):
    """命令行应用适配器"""
    
    def __init__(self, command: str, working_dir: str = None):
        self.command = command
        self.working_dir = working_dir
        self.command_map = {}  # capability -> command template
    
    def register_command(self, capability: str, cmd_template: str):
        """注册命令模板"""
        self.command_map[capability] = cmd_template
    
    def execute(self, capability: str, params: Dict) -> Dict:
        """执行 CLI 命令"""
        cmd_template = self.command_map.get(capability)
        
        if not cmd_template:
            return {"error": f"Unknown capability: {capability}"}
        
        try:
            # 替换模板中的参数
            cmd_str = cmd_template
            for key, value in params.items():
                placeholder = f"{{{key}}}"
                if placeholder in cmd_str:
                    cmd_str = cmd_str.replace(placeholder, str(value))
                else:
                    # 作为位置参数添加
                    cmd_str += f" {value}"
            
            # 执行命令
            result = subprocess.run(
                cmd_str,
                shell=True,
                capture_output=True,
                text=True,
                cwd=self.working_dir,
                timeout=30
            )
            
            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode,
                "success": result.returncode == 0
            }
            
        except subprocess.TimeoutExpired:
            return {"error": "Command timed out", "success": False}
        except Exception as e:
            return {"error": str(e), "success": False}
    
    def to_native_format(self, capability: str, params: Dict) -> str:
        """转换为 shell 命令"""
        return self.command_map.get(capability, "")


class SubprocessAdapter(BaseAdapter):
    """通用子进程适配器"""
    
    def __init__(self):
        self.processes = {}
    
    def execute(self, capability: str, params: Dict) -> Dict:
        """执行进程操作"""
        if capability == "run":
            cmd = params.get("command", "")
            timeout = params.get("timeout", 30)
            
            try:
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
                return {
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "returncode": result.returncode,
                    "success": result.returncode == 0
                }
            except Exception as e:
                return {"error": str(e), "success": False}
        
        elif capability == "start":
            cmd = params.get("command", "")
            name = params.get("name", "process")
            
            try:
                proc = subprocess.Popen(
                    cmd,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                self.processes[name] = proc
                return {"pid": proc.pid, "success": True}
            except Exception as e:
                return {"error": str(e), "success": False}
        
        elif capability == "kill":
            name = params.get("name", "process")
            if name in self.processes:
                self.processes[name].terminate()
                return {"success": True}
            return {"error": "Process not found", "success": False}
        
        return {"error": f"Unknown capability: {capability}", "success": False}
    
    def to_native_format(self, capability: str, params: Dict) -> str:
        return params.get("command", "")