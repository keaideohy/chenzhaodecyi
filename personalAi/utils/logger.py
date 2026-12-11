# utils/logger.py
# -*- coding: utf-8 -*-
import logging
import os
from datetime import datetime
from typing import Optional

class Logger:
    """
    ��־����
    """
    
    _instances = {}
    
    def __new__(cls, name: str = "PersonalAI"):
        if name not in cls._instances:
            instance = super().__new__(cls)
            instance._initialized = False
            cls._instances[name] = instance
        return cls._instances[name]
    
    def __init__(self, name: str = "PersonalAI", log_dir: str = "./logs"):
        if self._initialized:
            return
        
        self.name = name
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        
        # ����logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # �ļ�������
        log_file = os.path.join(log_dir, f"{name}_{datetime.now().strftime('%Y%m%d')}.log")
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # ����̨������
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # ��ʽ����
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        self._initialized = True
    
    def debug(self, message: str):
        self.logger.debug(message)
    
    def info(self, message: str):
        self.logger.info(message)
    
    def warning(self, message: str):
        self.logger.warning(message)
    
    def error(self, message: str):
        self.logger.error(message)
    
    def critical(self, message: str):
        self.logger.critical(message)
    
    def log_execution(self, instruction: str, result: dict, duration: float):
        """
        ��¼ִ����־
        """
        self.info(f"ִ��: {instruction} | ���: {'�ɹ�' if result.get('success') else 'ʧ��'} | ��ʱ: {duration:.2f}s")
        
        if not result.get('success'):
            self.error(f"����: {result.get('error', 'δ֪����')}")

#### `utils/config.py` - ���ù���

# utils/config.py
import os
import yaml
import json
from typing import Any, Dict, Optional
from dotenv import load_dotenv

class Config:
    """
    ���ù�����
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        # ���ػ�������
        load_dotenv()
        
        # ���������ļ�
        self.config = self._load_config()
        
        self._initialized = True
    
    def _load_config(self) -> Dict:
        """���������ļ�"""
        config_paths = [
            "./config.yaml",
            "./config.yml",
            "./config.json"
        ]
        
        for path in config_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    if path.endswith('.yaml') or path.endswith('.yml'):
                        return yaml.safe_load(f)
                    elif path.endswith('.json'):
                        return json.load(f)
        
        # ����Ĭ������
        return {
            "ai": {
                "name": "PersonalAI",
                "version": "1.0.0",
                "learning_mode": True
            },
            "api": {
                "default_provider": "deepseek",
                "timeout": 30,
                "retry_count": 2
            },
            "paths": {
                "data_dir": "./data",
                "logs_dir": "./logs",
                "temp_dir": "./temp"
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        ��ȡ����ֵ��֧�ֵ�ŷָ�
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def get_api_key(self, provider: str = "deepseek") -> Optional[str]:
        """
        ��ȡAPI��Կ
        """
        env_key = f"{provider.upper()}_API_KEY"
        return os.getenv(env_key)
    
    def set(self, key: str, value: Any):
        """
        ��������ֵ
        """
        keys = key.split('.')
        target = self.config
        
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]
        
        target[keys[-1]] = value
    
    def save(self):
        """
        �������õ��ļ�
        """
        config_path = "./config.yaml"
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config, f, allow_unicode=True, indent=2)
    
    def get_all(self) -> Dict:
        """
        ��ȡ��������
        """
        return self.config

