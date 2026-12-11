# knowledge/software_kb.py
import json
import os
from typing import Dict, List, Optional, Any
from datetime import datetime

class SoftwareKnowledgeBase:
    """
    软件知识库 - 存储各软件的使用知识
    """
    
    def __init__(self, base_path: str = "./data/software_kb"):
        self.base_path = base_path
        os.makedirs(base_path, exist_ok=True)
        
        self.knowledge = self._load_all()
    
    def _load_all(self) -> Dict:
        """加载所有软件知识"""
        knowledge = {}
        
        for file in os.listdir(self.base_path):
            if file.endswith('.json'):
                software = file[:-5]
                with open(os.path.join(self.base_path, file), 'r', encoding='utf-8') as f:
                    knowledge[software] = json.load(f)
        
        return knowledge
    
    def _save_software(self, software: str):
        """保存单个软件知识"""
        if software in self.knowledge:
            with open(os.path.join(self.base_path, f"{software}.json"), 'w', encoding='utf-8') as f:
                json.dump(self.knowledge[software], f, ensure_ascii=False, indent=2)
    
    def add_software(self, name: str, version: str = "", category: str = ""):
        """添加新软件"""
        if name not in self.knowledge:
            self.knowledge[name] = {
                "name": name,
                "version": version,
                "category": category,
                "elements": {},
                "shortcuts": {},
                "menus": {},
                "workflows": [],
                "learned_at": datetime.now().isoformat()
            }
            self._save_software(name)
            print(f"✅ 添加软件: {name}")
    
    def add_element(self, software: str, element_name: str, element_info: Dict):
        """添加软件元素"""
        if software not in self.knowledge:
            self.add_software(software)
        
        self.knowledge[software]["elements"][element_name] = {
            **element_info,
            "learned_at": datetime.now().isoformat()
        }
        self._save_software(software)
    
    def add_shortcut(self, software: str, action: str, keys: List[str]):
        """添加快捷键"""
        if software not in self.knowledge:
            self.add_software(software)
        
        self.knowledge[software]["shortcuts"][action] = {
            "keys": keys,
            "description": f"{action}的快捷键",
            "learned_at": datetime.now().isoformat()
        }
        self._save_software(software)
    
    def add_menu(self, software: str, menu_path: str, items: List[str]):
        """添加菜单结构"""
        if software not in self.knowledge:
            self.add_software(software)
        
        self.knowledge[software]["menus"][menu_path] = {
            "items": items,
            "learned_at": datetime.now().isoformat()
        }
        self._save_software(software)
    
    def add_workflow(self, software: str, workflow_name: str, steps: List[Dict]):
        """添加工作流"""
        if software not in self.knowledge:
            self.add_software(software)
        
        self.knowledge[software]["workflows"].append({
            "name": workflow_name,
            "steps": steps,
            "learned_at": datetime.now().isoformat()
        })
        self._save_software(software)
    
    def get_element(self, software: str, element_name: str) -> Optional[Dict]:
        """获取元素信息"""
        if software in self.knowledge:
            return self.knowledge[software]["elements"].get(element_name)
        return None
    
    def find_element_by_function(self, software: str, function: str) -> List[Dict]:
        """根据功能查找元素"""
        results = []
        if software in self.knowledge:
            for name, elem in self.knowledge[software]["elements"].items():
                if function.lower() in elem.get('function', '').lower():
                    results.append({
                        "name": name,
                        **elem
                    })
        return results
    
    def get_shortcut(self, software: str, action: str) -> Optional[List[str]]:
        """获取快捷键"""
        if software in self.knowledge:
            shortcut = self.knowledge[software]["shortcuts"].get(action)
            return shortcut.get('keys') if shortcut else None
        return None
    
    def get_menu_structure(self, software: str) -> Dict:
        """获取菜单结构"""
        if software in self.knowledge:
            return self.knowledge[software]["menus"]
        return {}
    
    def get_workflows(self, software: str, workflow_type: str = None) -> List[Dict]:
        """获取工作流"""
        if software in self.knowledge:
            workflows = self.knowledge[software]["workflows"]
            if workflow_type:
                return [w for w in workflows if workflow_type in w['name']]
            return workflows
        return []
    
    def list_software(self) -> List[str]:
        """列出所有已学习的软件"""
        return list(self.knowledge.keys())
    
    def search_across_software(self, query: str) -> List[Dict]:
        """跨软件搜索"""
        results = []
        
        for software, data in self.knowledge.items():
            # 搜索元素
            for name, elem in data["elements"].items():
                if query.lower() in name.lower() or query.lower() in elem.get('function', '').lower():
                    results.append({
                        "software": software,
                        "type": "element",
                        "name": name,
                        "data": elem
                    })
            
            # 搜索快捷键
            for action, shortcut in data["shortcuts"].items():
                if query.lower() in action.lower():
                    results.append({
                        "software": software,
                        "type": "shortcut",
                        "action": action,
                        "data": shortcut
                    })
        
        return results
    
    def export_knowledge(self, software: str) -> Dict:
        """导出软件知识"""
        if software in self.knowledge:
            return self.knowledge[software]
        return {}
    
    def import_knowledge(self, software: str, knowledge: Dict):
        """导入软件知识"""
        self.knowledge[software] = knowledge
        self._save_software(software)
        print(f"✅ 导入知识: {software}")




