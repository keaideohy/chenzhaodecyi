# -*- coding: utf-8 -*-
"""
状态层 - 软件状态追踪和差量更新
"""
import copy
from datetime import datetime
from typing import Dict, List, Optional, Any

class StateManager:
    """状态管理器"""
    
    def __init__(self, max_history: int = 100):
        self.current_state: Dict = {}
        self.state_history: List[Dict] = []
        self.max_history = max_history
    
    def update(self, new_state: Dict, metadata: Dict = None) -> Dict:
        """更新状态，返回差量"""
        diff = self._compute_diff(self.current_state, new_state)
        
        # 保存历史快照
        snapshot = {
            "timestamp": datetime.now().isoformat(),
            "diff": diff,
            "full_state": copy.deepcopy(new_state),
            "metadata": metadata or {}
        }
        
        self.state_history.append(snapshot)
        
        # 限制历史长度
        if len(self.state_history) > self.max_history:
            self.state_history.pop(0)
        
        # 更新当前状态
        self.current_state = copy.deepcopy(new_state)
        
        return {
            "diff": diff,
            "snapshot_id": len(self.state_history) - 1,
            "timestamp": snapshot["timestamp"]
        }
    
    def _compute_diff(self, old: Dict, new: Dict) -> Dict:
        """计算两个状态的差量"""
        diff = {
            "added": {},
            "removed": {},
            "changed": {}
        }
        
        # 检测新增
        for key in new:
            if key not in old:
                diff["added"][key] = new[key]
            elif old[key] != new[key]:
                diff["changed"][key] = {
                    "old": old[key],
                    "new": new[key]
                }
        
        # 检测删除
        for key in old:
            if key not in new:
                diff["removed"][key] = old[key]
        
        return diff
    
    def get_state(self, snapshot_id: int = None) -> Dict:
        """获取当前状态或指定历史快照"""
        if snapshot_id is None:
            return copy.deepcopy(self.current_state)
        
        if 0 <= snapshot_id < len(self.state_history):
            return copy.deepcopy(self.state_history[snapshot_id]["full_state"])
        
        return {}
    
    def get_diff(self, from_snapshot: int, to_snapshot: int = None) -> Dict:
        """获取两个快照之间的差异"""
        if to_snapshot is None:
            to_snapshot = len(self.state_history) - 1
        
        if not (0 <= from_snapshot < len(self.state_history) and 0 <= to_snapshot < len(self.state_history)):
            return {}
        
        from_state = self.state_history[from_snapshot]["full_state"]
        to_state = self.state_history[to_snapshot]["full_state"]
        
        return self._compute_diff(from_state, to_state)
    
    def rollback(self, snapshot_id: int = None) -> bool:
        """回滚到指定快照"""
        if snapshot_id is not None:
            if 0 <= snapshot_id < len(self.state_history):
                self.current_state = copy.deepcopy(
                    self.state_history[snapshot_id]["full_state"]
                )
                # 截断历史
                self.state_history = self.state_history[:snapshot_id + 1]
                return True
        elif self.state_history:
            # 回滚到上一个
            self.state_history.pop()
            if self.state_history:
                self.current_state = copy.deepcopy(
                    self.state_history[-1]["full_state"]
                )
            else:
                self.current_state = {}
            return True
        
        return False
    
    def get_history_summary(self) -> List[Dict]:
        """获取历史摘要"""
        return [
            {
                "snapshot_id": i,
                "timestamp": h["timestamp"],
                "diff_keys": list(h["diff"].get("changed", {}).keys()) + 
                           list(h["diff"].get("added", {}).keys()),
                "metadata": h.get("metadata", {})
            }
            for i, h in enumerate(self.state_history)
        ]
    
    def clear(self):
        """清空所有状态"""
        self.current_state = {}
        self.state_history = []
    
    def merge_state(self, partial_state: Dict, strategy: str = "update") -> Dict:
        """合并部分状态更新
        
        Args:
            partial_state: 要合并的部分状态
            strategy: 'update'=覆盖, 'merge'=深度合并
        """
        if strategy == "update":
            self.current_state.update(partial_state)
        elif strategy == "merge":
            self.current_state = self._deep_merge(self.current_state, partial_state)
        
        return self.current_state
    
    def _deep_merge(self, old: Dict, new: Dict) -> Dict:
        """深度合并两个字典"""
        result = copy.deepcopy(old)
        for key, value in new.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = copy.deepcopy(value)
        return result