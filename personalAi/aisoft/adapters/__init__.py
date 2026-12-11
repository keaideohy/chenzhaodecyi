# AISOFT Adapter Layer
from .base_adapter import BaseAdapter
from .rest_adapter import RESTAdapter, MockAdapter
from .gui_adapter import GUIAdapter
from .cli_adapter import CLIAdapter, SubprocessAdapter

__all__ = [
    "BaseAdapter",
    "RESTAdapter",
    "MockAdapter", 
    "GUIAdapter",
    "CLIAdapter",
    "SubprocessAdapter"
]