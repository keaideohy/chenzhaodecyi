# core/memory_system.py
import os
import json
import time
from typing import Dict, List, Any, Optional
from datetime import datetime
import chromadb
from chromadb.utils import embedding_functions
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class MemorySystem:
    """
    持久记忆系统 - 记录用户习惯、操作经验和学到的知识
    基于向量数据库实现高效检索
    """
    
    def __init__(self, user_id: str, persist_dir: str = "./data/memory"):
        self.user_id = user_id
        self.persist_dir = os.path.join(persist_dir, user_id)
        os.makedirs(self.persist_dir, exist_ok=True)
        
        # 初始化向量数据库
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        
        # 创建不同的记忆集合
        self.collections = {
            "habits": self._get_or_create_collection("user_habits"),
            "experiences": self._get_or_create_collection("experiences"),
            "software_knowledge": self._get_or_create_collection("software_knowledge"),
            "operation_patterns": self._get_or_create_collection("operation_patterns"),
            "user_preferences": self._get_or_create_collection("user_preferences")
        }
        
        # 嵌入函数
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        # 短期记忆（当前会话）
        self.short_term = []
        
        print(f"✅ 记忆系统初始化完成，用户: {user_id}")
    
    def _get_or_create_collection(self, name: str):
        """获取或创建集合"""
        try:
            return self.client.get_collection(
                name=f"{self.user_id}_{name}",
                embedding_function=self.embedding_fn
            )
        except:
            return self.client.create_collection(
                name=f"{self.user_id}_{name}",
                embedding_function=self.embedding_fn
            )
    
    def remember_habit(self, context: str, action: Dict[str, Any]):
        """
        记住用户习惯
        context: 操作发生的上下文（如"打开WPS时"）
        action: 具体的操作（如{"type": "click", "element": "新建文档"}）
        """
        memory_text = f"当{context}时，用户执行了{action.get('description', '未知操作')}"
        
        self.collections["habits"].add(
            documents=[memory_text],
            metadatas=[{
                "type": "habit",
                "context": context,
                "action": json.dumps(action),
                "timestamp": time.time(),
                "frequency": 1
            }],
            ids=[f"habit_{int(time.time())}"]
        )
        
        # 也存入短期记忆
        self.short_term.append({
            "type": "habit",
            "context": context,
            "action": action,
            "time": datetime.now()
        })
    
    def remember_experience(self, task: str, actions: List[Dict], success: bool, feedback: str = ""):
        """
        记住一次操作经验（成功或失败）
        """
        experience_text = f"任务: {task}\n操作步骤: {json.dumps(actions)}\n结果: {'成功' if success else '失败'}\n反馈: {feedback}"
        
        self.collections["experiences"].add(
            documents=[experience_text],
            metadatas=[{
                "type": "experience",
                "task": task,
                "success": success,
                "timestamp": time.time(),
                "action_count": len(actions)
            }],
            ids=[f"exp_{int(time.time())}"]
        )
        
        if success:
            # 从成功经验中提取模式
            self._extract_pattern(task, actions)
    
    def _extract_pattern(self, task: str, actions: List[Dict]):
        """从成功经验中提取可复用的操作模式"""
        pattern_text = f"任务类型: {self._categorize_task(task)}\n操作序列: {json.dumps(actions)}"
        
        self.collections["operation_patterns"].add(
            documents=[pattern_text],
            metadatas=[{
                "type": "pattern",
                "task_category": self._categorize_task(task),
                "timestamp": time.time(),
                "action_count": len(actions)
            }],
            ids=[f"pattern_{int(time.time())}"]
        )
    
    def _categorize_task(self, task: str) -> str:
        """对任务进行分类"""
        task_lower = task.lower()
        if any(word in task_lower for word in ["打开", "启动", "运行"]):
            return "软件启动"
        elif any(word in task_lower for word in ["搜索", "查找", "查询"]):
            return "信息检索"
        elif any(word in task_lower for word in ["保存", "另存为"]):
            return "文件操作"
        elif any(word in task_lower for word in ["复制", "粘贴", "剪切"]):
            return "编辑操作"
        else:
            return "通用任务"
    
    def remember_software_knowledge(self, software: str, element: Dict[str, Any]):
        """
        记住软件界面的元素知识
        """
        knowledge_text = f"软件: {software}\n元素: {element.get('text', '图标')}\n功能: {element.get('function', '未知')}\n位置: {element.get('bbox', '未知')}"
        
        self.collections["software_knowledge"].add(
            documents=[knowledge_text],
            metadatas=[{
                "type": "software_element",
                "software": software,
                "element_text": element.get('text', ''),
                "function": element.get('function', ''),
                "timestamp": time.time()
            }],
            ids=[f"soft_{software}_{int(time.time())}"]
        )
    
    def remember_preference(self, key: str, value: Any):
        """
        记住用户偏好
        """
        self.collections["user_preferences"].add(
            documents=[f"{key}: {value}"],
            metadatas=[{
                "type": "preference",
                "key": key,
                "value": str(value),
                "timestamp": time.time()
            }],
            ids=[f"pref_{key}_{int(time.time())}"]
        )
    
    def search(self, query: str, n_results: int = 5, memory_type: str = None) -> List[Dict]:
        """
        搜索相关记忆
        """
        results = []
        collections_to_search = [self.collections[memory_type]] if memory_type else self.collections.values()
        
        for collection in collections_to_search:
            try:
                res = collection.query(
                    query_texts=[query],
                    n_results=n_results
                )
                
                for i in range(len(res['documents'][0])):
                    results.append({
                        "content": res['documents'][0][i],
                        "metadata": res['metadatas'][0][i],
                        "distance": res['distances'][0][i] if 'distances' in res else 0
                    })
            except:
                continue
        
        # 按相关度排序
        results.sort(key=lambda x: x.get('distance', 1.0))
        return results[:n_results]
    
    def get_habits_for_context(self, context: str) -> List[Dict]:
        """获取特定上下文的习惯"""
        return self.search(context, memory_type="habits")
    
    def get_successful_patterns(self, task_category: str = None) -> List[Dict]:
        """获取成功的操作模式"""
        if task_category:
            results = self.search(task_category, memory_type="operation_patterns")
        else:
            results = self.search("", memory_type="operation_patterns")
        
        # 过滤出成功经验
        return [r for r in results if r.get('metadata', {}).get('type') == 'pattern']
    
    def get_user_preferences(self) -> Dict:
        """获取所有用户偏好"""
        try:
            prefs = self.collections["user_preferences"].get()
            result = {}
            for i in range(len(prefs['documents'])):
                key = prefs['metadatas'][i].get('key')
                value = prefs['metadatas'][i].get('value')
                if key and value:
                    result[key] = value
            return result
        except:
            return {}
    
    def learn_from_interaction(self, instruction: str, actions: List[Dict], success: bool):
        """
        从一次完整交互中学习
        """
        # 1. 记录经验
        self.remember_experience(instruction, actions, success)
        
        # 2. 如果成功，提取模式
        if success:
            pattern = self._extract_pattern(instruction, actions)
        
        # 3. 更新习惯统计
        for action in actions:
            if action.get('type') == 'click':
                context = f"在{action.get('window', '未知窗口')}中"
                self.remember_habit(context, action)
    
    def get_statistics(self) -> Dict:
        """获取记忆统计"""
        stats = {}
        for name, collection in self.collections.items():
            try:
                count = collection.count()
                stats[name] = count
            except:
                stats[name] = 0
        return stats