# learning/transfer_learner.py
from typing import Dict, List, Optional
import numpy as np

class TransferLearner:
    """
    迁移学习器 - 将一个软件的知识迁移到另一个软件
    """
    
    def __init__(self, software_kb):
        self.kb = software_kb
        self.transfer_history = []
    
    def find_similar_software(self, software: str) -> List[Dict]:
        """
        查找相似的软件
        """
        if software not in self.kb.knowledge:
            return []
        
        current = self.kb.knowledge[software]
        similarities = []
        
        for other, data in self.kb.knowledge.items():
            if other == software:
                continue
            
            # 计算相似度
            similarity = self._calculate_similarity(current, data)
            if similarity > 0.3:
                similarities.append({
                    "software": other,
                    "similarity": similarity,
                    "category": data.get('category', '')
                })
        
        # 按相似度排序
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        return similarities
    
    def _calculate_similarity(self, soft1: Dict, soft2: Dict) -> float:
        """计算两个软件的相似度"""
        score = 0.0
        total = 0
        
        # 类别相同
        if soft1.get('category') == soft2.get('category'):
            score += 0.3
            total += 1
        
        # 元素相似度
        elements1 = set(soft1.get('elements', {}).keys())
        elements2 = set(soft2.get('elements', {}).keys())
        if elements1 and elements2:
            common = elements1.intersection(elements2)
            score += len(common) / max(len(elements1), len(elements2)) * 0.4
            total += 1
        
        # 快捷键相似度
        shortcuts1 = set(soft1.get('shortcuts', {}).keys())
        shortcuts2 = set(soft2.get('shortcuts', {}).keys())
        if shortcuts1 and shortcuts2:
            common = shortcuts1.intersection(shortcuts2)
            score += len(common) / max(len(shortcuts1), len(shortcuts2)) * 0.3
            total += 1
        
        return score / max(total, 1)
    
    def transfer_knowledge(self, source: str, target: str, 
                          element_types: List[str] = None) -> Dict:
        """
        迁移知识
        """
        if source not in self.kb.knowledge or target not in self.kb.knowledge:
            return {"success": False, "error": "软件不存在"}
        
        source_data = self.kb.knowledge[source]
        target_data = self.kb.knowledge[target]
        
        transferred = {
            "elements": [],
            "shortcuts": [],
            "workflows": []
        }
        
        # 迁移元素
        for elem_name, elem in source_data.get('elements', {}).items():
            if element_types and elem.get('type') not in element_types:
                continue
            
            # 检查是否已存在
            if elem_name not in target_data.get('elements', {}):
                self.kb.add_element(target, elem_name, {
                    "type": elem.get('type'),
                    "function": elem.get('function'),
                    "transferred_from": source,
                    "original_name": elem_name
                })
                transferred['elements'].append(elem_name)
        
        # 迁移快捷键
        for action, shortcut in source_data.get('shortcuts', {}).items():
            if action not in target_data.get('shortcuts', {}):
                self.kb.add_shortcut(target, action, shortcut.get('keys', []))
                transferred['shortcuts'].append(action)
        
        # 迁移工作流
        for workflow in source_data.get('workflows', []):
            # 简单复制，可能需要适配
            self.kb.add_workflow(target, workflow['name'], workflow['steps'])
            transferred['workflows'].append(workflow['name'])
        
        self.transfer_history.append({
            "source": source,
            "target": target,
            "transferred": transferred,
            "time": time.time()
        })
        
        return {
            "success": True,
            "transferred": transferred
        }
    
    def auto_transfer(self, target: str) -> Dict:
        """
        自动为target寻找最佳源并迁移
        """
        similar = self.find_similar_software(target)
        
        if not similar:
            return {"success": False, "error": "未找到相似软件"}
        
        best_source = similar[0]['software']
        
        print(f"🔄 找到最相似的软件: {best_source} (相似度: {similar[0]['similarity']:.2f})")
        
        return self.transfer_knowledge(best_source, target)
    
    def get_transfer_history(self) -> List[Dict]:
        """获取迁移历史"""
        return self.transfer_history



