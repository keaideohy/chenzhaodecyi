# -*- coding: utf-8 -*-
"""
AISOFT Framework - AI Software Operation Framework
解决"软件没有AI使用手册，如何让AI操控它"的问题

架构:
- Discovery Layer (探索层): 自动发现软件能力
- Adapter Layer (适配层): 转换为软件原生指令
- Executor Layer (执行层): JSON-RPC 执行
- Manifest Store (缓存层): 持久化能力清单
- Guard Layer (安全层): 危险操作防护
- State Manager (状态层): 软件状态追踪
"""

__version__ = "1.0.0"
__author__ = "PersonalAI"