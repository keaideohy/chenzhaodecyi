# core/nlu.py
import re
import time
from typing import Dict, List, Any
from utils.logger import Logger
from utils.config import Config
from utils.screenshot import ScreenshotTool

class NaturalLanguageUnderstanding:
    """
    自然语言理解模块 - 理解用户意图和提取参数
    """
    
    def __init__(self):
        self.logger = Logger("NLU")
        self.patterns = []
        self.learned_patterns = []
        
        # 初始化基础模式
        self._init_basic_patterns()
        
        self.logger.info("✅ NLU模块初始化完成")
    
    def _init_basic_patterns(self):
        """初始化基础模式"""
        self.intent_patterns = {
            "greeting": [
                r"你好", r"您好", r"嗨", r"hello", r"hi"
            ],
            "open_app": [
                r"打开\s*(.+)",
                r"启动\s*(.+)",
                r"运行\s*(.+)",
                r"打开word",
                r"启动word",
                r"运行word"
            ],
            "type_text": [
                r"输入\s*(.+)",
                r"打字\s*(.+)",
                r"键入\s*(.+)",
                r"输入\s*[:：]?\s*(.+?)(?:$|，|。)",
                r"打字\s*[:：]?\s*(.+?)(?:$|，|。)"
            ],
            "click": [
                r"点击\s*(.+)",
                r"单击\s*(.+)",
                r"点击",
                r"单击"
            ],
            "save": [
                r"保存",
                r"保存文件",
                r"另存为"
            ],
            "close": [
                r"关闭",
                r"退出",
                r"结束"
            ],
            "write_in_word": [
                r"在word中写",
                r"在word里写",
                r"word中写",
                r"word里写"
            ],
            "search_and_summary": [
                r"搜索.*总结",
                r"查找.*总结"
            ]
        }
    
    def understand(self, text: str) -> Dict[str, Any]:
        """
        理解用户意图
        """
        text = text.strip().lower()
        
        # 检查学习到的模式
        for pattern in self.learned_patterns:
            if pattern['text'] in text:
                return {
                    "intent": pattern['intent'],
                    "params": pattern.get('params', {}),
                    "confidence": 0.8,
                    "original": text
                }
        
        # 匹配预定义模式
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    params = {}
                    if match.groups():
                        params['content'] = match.group(1).strip()
                    
                    return {
                        "intent": intent,
                        "params": params,
                        "confidence": 0.7,
                        "original": text
                    }
        
        # 未匹配
        return {
            "intent": "unknown",
            "params": {},
            "confidence": 0.0,
            "original": text
        }
    
    def parse(self, text: str) -> Dict[str, Any]:
        """parse 方法 - 兼容接口"""
        return self.understand(text)
    
    def learn(self, original: str, intent: str, params: Dict):
        """学习新的表达方式"""
        self.learned_patterns.append({
            "text": original,
            "intent": intent,
            "params": params,
            "learned_at": time.time()
        })
        print(f"📚 学会新表达: '{original}' -> {intent}")
    
    def get_learned_patterns(self) -> List[Dict[str, Any]]:
        """获取所有学习到的模式"""
        return self.learned_patterns
    
    def add_intent_pattern(self, intent: str, pattern: str):
        """
        添加新的意图模式
        
        Args:
            intent: 意图名称
            pattern: 正则表达式模式
        """
        if intent not in self.intent_patterns:
            self.intent_patterns[intent] = []
        
        self.intent_patterns[intent].append(pattern)
        self.logger.info(f"📝 添加意图模式: {intent} -> {pattern}")
