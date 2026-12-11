# -*- coding: utf-8 -*-
"""
缓存层 - Manifest 持久化存储
"""
import json
import os
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime, timedelta

class ManifestStore:
    """Manifest 缓存存储"""
    
    def __init__(self, cache_dir: str = None):
        if cache_dir:
            self.cache_dir = Path(cache_dir)
        else:
            # 默认使用项目目录下的 aisoft_cache
            self.cache_dir = Path(__file__).parent.parent.parent.parent / "aisoft_cache"
        
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def save(self, software_id: str, manifest: Dict) -> bool:
        """保存 Manifest"""
        try:
            filepath = self.cache_dir / f"{software_id}.json"
            
            # 添加元数据
            manifest["_cached_at"] = datetime.now().isoformat()
            manifest["_version"] = manifest.get("version", "1.0")
            
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(manifest, f, ensure_ascii=False, indent=2)
            
            print(f"[AISOFT] Manifest 已保存: {filepath}")
            return True
            
        except Exception as e:
            print(f"[AISOFT] 保存 Manifest 失败: {e}")
            return False
    
    def load(self, software_id: str) -> Optional[Dict]:
        """加载 Manifest"""
        filepath = self.cache_dir / f"{software_id}.json"
        
        if not filepath.exists():
            return None
        
        try:
            with open(filepath, encoding="utf-8") as f:
                manifest = json.load(f)
            return manifest
        except Exception as e:
            print(f"[AISOFT] 加载 Manifest 失败: {e}")
            return None
    
    def exists(self, software_id: str) -> bool:
        """检查 Manifest 是否存在"""
        filepath = self.cache_dir / f"{software_id}.json"
        return filepath.exists()
    
    def needs_update(self, software_id: str, max_age_hours: int = 24) -> bool:
        """检查是否需要更新"""
        filepath = self.cache_dir / f"{software_id}.json"
        
        if not filepath.exists():
            return True
        
        try:
            mtime = datetime.fromtimestamp(filepath.stat().st_mtime)
            age = datetime.now() - mtime
            return age > timedelta(hours=max_age_hours)
        except:
            return True
    
    def delete(self, software_id: str) -> bool:
        """删除缓存"""
        filepath = self.cache_dir / f"{software_id}.json"
        if filepath.exists():
            filepath.unlink()
            return True
        return False
    
    def list_software_ids(self) -> list:
        """列出所有缓存的软件 ID"""
        return [f.stem for f in self.cache_dir.glob("*.json")]
    
    def clear_all(self) -> int:
        """清空所有缓存"""
        count = 0
        for f in self.cache_dir.glob("*.json"):
            f.unlink()
            count += 1
        return count