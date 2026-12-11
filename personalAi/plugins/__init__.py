# 插件系统初始化
from plugin_base import SoftwarePlugin
from plugin_manager import PluginManager
from auto_learn_plugin import AutoLearnPlugin
from generic_software_plugin import GenericSoftwarePlugin

__all__ = [
    'SoftwarePlugin',
    'PluginManager',
    'AutoLearnPlugin',
    'GenericSoftwarePlugin'
]