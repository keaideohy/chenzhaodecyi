# control/software_launcher.py
import subprocess
import os
import glob
from typing import Optional, List
import platform
import winreg  # Windows注册表操�?

class SoftwareLauncher:
    """
    软件启动�?- 查找并启动各种软�?
    """
    
    def __init__(self):
        self.system = platform.system()
        self.software_paths = self._init_common_paths()
        
    def _init_common_paths(self) -> dict:
        """初始化常见软件的路径"""
        return {
            "wps": {
                "windows": [
                    r"C:\Program Files\WPS Office\*\office6\wps.exe",
                    r"C:\Program Files (x86)\WPS Office\*\office6\wps.exe",
                ],
                "darwin": ["/Applications/WPS Office.app"],
            },
            "word": {
                "windows": [
                    r"C:\Program Files\Microsoft Office\root\Office*\WINWORD.EXE",
                    r"C:\Program Files (x86)\Microsoft Office\root\Office*\WINWORD.EXE",
                ],
                "darwin": ["/Applications/Microsoft Word.app"],
            },
            "excel": {
                "windows": [
                    r"C:\Program Files\Microsoft Office\root\Office*\EXCEL.EXE",
                    r"C:\Program Files (x86)\Microsoft Office\root\Office*\EXCEL.EXE",
                ],
                "darwin": ["/Applications/Microsoft Excel.app"],
            },
            "chrome": {
                "windows": [
                    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                ],
                "darwin": ["/Applications/Google Chrome.app"],
            },
            "firefox": {
                "windows": [
                    r"C:\Program Files\Mozilla Firefox\firefox.exe",
                    r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
                ],
                "darwin": ["/Applications/Firefox.app"],
            },
            "edge": {
                "windows": [
                    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                ],
                "darwin": ["/Applications/Microsoft Edge.app"],
            },
            "notepad": {
                "windows": ["notepad.exe"],
            },
            "calc": {
                "windows": ["calc.exe"],
            },
            "douyin": {
                "windows": [
                    r"C:\Program Files\Douyin\douyin.exe",
                    r"C:\Program Files (x86)\Douyin\douyin.exe",
                    r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Douyin\Douyin.lnk",
                ],
            },
            "explorer": {
                "windows": ["explorer.exe"],
            },
        }
    
    def _find_in_registry(self, software_name: str) -> Optional[str]:
        """在Windows注册表中查找软件路径"""
        if self.system != "Windows":
            return None
        
        try:
            # 常见的注册表位置
            registry_paths = [
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths"),
                (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths"),
            ]
            
            for hkey, path in registry_paths:
                try:
                    key = winreg.OpenKey(hkey, path)
                    try:
                        subkey = winreg.OpenKey(key, f"{software_name}.exe")
                        value, _ = winreg.QueryValueEx(subkey, "")
                        winreg.CloseKey(subkey)
                        return value
                    except:
                        pass
                    finally:
                        winreg.CloseKey(key)
                except:
                    continue
        except:
            pass
        
        return None
    
    def find_software(self, name: str) -> Optional[str]:
        """查找软件路径"""
        name_lower = name.lower()
        
        # 1. 先在预定义路径中查找
        if name_lower in self.software_paths:
            paths = self.software_paths[name_lower].get(self.system.lower(), [])
            for pattern in paths:
                # 展开环境变量
                expanded_pattern = os.path.expandvars(pattern)
                matches = glob.glob(expanded_pattern)
                if matches:
                    return matches[0]
        
        # 2. 在注册表中查找（Windows�?
        if self.system == "Windows":
            reg_path = self._find_in_registry(name_lower)
            if reg_path:
                return reg_path
        
        # 3. 在PATH环境变量中查�?
        try:
            if self.system == "Windows":
                result = subprocess.run(
                    ["where", f"{name}.exe"], 
                    capture_output=True, text=True
                )
            else:
                result = subprocess.run(
                    ["which", name], 
                    capture_output=True, text=True
                )
            
            if result.returncode == 0:
                return result.stdout.strip().split('\n')[0]
        except:
            pass
        
        # 4. 全局搜索（Windows�?
        if self.system == "Windows":
            try:
                print(f"🔍 全局搜索软件: {name}")
                # 搜索常见安装目录
                search_dirs = [
                    r"C:\Program Files",
                    r"C:\Program Files (x86)",
                    os.path.expanduser(r"~\AppData\Local"),
                    os.path.expanduser(r"~\AppData\Roaming"),
                ]
                
                for search_dir in search_dirs:
                    if os.path.exists(search_dir):
                        for root, dirs, files in os.walk(search_dir):
                            # 限制搜索深度，提高性能
                            if root.count(os.sep) - search_dir.count(os.sep) > 3:
                                continue
                            
                            # 跳过一些不需要的目录
                            if any(skip in root for skip in ["node_modules", "AppData", "LocalLow"]):
                                continue
                            
                            for file in files:
                                if file.lower() == f"{name}.exe" or file.lower() == f"{name}.lnk":
                                    full_path = os.path.join(root, file)
                                    print(f"�?全局搜索找到: {full_path}")
                                    return full_path
            except Exception as e:
                print(f"⚠️ 全局搜索失败: {e}")
        
        return None
    
    def launch(self, name: str, file_path: Optional[str] = None) -> bool:
        """启动软件 - 智能识别软件�?""
        
        # 软件名映射表
        software_map = {
            'word': ['winword', 'word', 'Microsoft Word', '文档'],
            'excel': ['excel', 'Microsoft Excel', '表格'],
            'ppt': ['powerpnt', 'ppt', 'PowerPoint', '演示文稿'],
            'wps': ['wps', 'WPS Office'],
            'chrome': ['chrome', 'Chrome', '谷歌浏览�?],
            'firefox': ['firefox', 'Firefox', '火狐'],
            'edge': ['edge', 'Edge', '微软浏览�?, 'Microsoft Edge'],
            'notepad': ['notepad', '记事�?],
            'calc': ['calc', '计算�?],
            'douyin': ['douyin', '抖音', 'Douyin'],
        }
        
        # 提取真正的软件名
        clean_name = name.lower().strip()
        
        # 移除常见的干扰词
        remove_words = ['打开', '启动', '运行', '�?, '然后', '并且', '同时', '�?]
        for word in remove_words:
            clean_name = clean_name.replace(word, '')
        
        # 查找匹配的软�?
        for real_software, aliases in software_map.items():
            if any(alias in clean_name or clean_name in alias for alias in aliases):
                path = self.find_software(real_software)
                if path:
                    return self._launch_path(path, file_path)
        
        # 如果没找到映射，直接查找原名�?
        path = self.find_software(clean_name)
        if path:
            return self._launch_path(path, file_path)
        
        print(f"�?找不到软�? {name}")
        print(f"  尝试手动查找:")
        print("  - WPS: C:/Program Files/WPS Office/")
        print("  - Word: C:/Program Files/Microsoft Office/")
        return False
    
    def _launch_path(self, path: str, file_path: Optional[str] = None) -> bool:
        """启动指定路径的软�?""
        try:
            if self.system == "Windows":
                if file_path:
                    # 用指定软件打开文件
                    os.startfile(file_path)
                else:
                    # 直接启动软件
                    if path.endswith('.lnk'):
                        # 对于快捷方式文件，使用os.startfile
                        os.startfile(path)
                    else:
                        # 对于可执行文件，使用subprocess.Popen
                        subprocess.Popen([path])
            else:
                if file_path:
                    subprocess.Popen(["open", "-a", path, file_path])
                else:
                    subprocess.Popen(["open", "-a", path])
            
            print(f"�?已启�? {path}")
            return True
            
        except Exception as e:
            print(f"�?启动失败: {e}")
            return False
    
    def launch_with_file(self, name: str, file_path: str) -> bool:
        """用指定软件打开文件"""
        return self.launch(name, file_path)
    
    def get_installed_software(self) -> List[str]:
        """获取已安装的软件列表"""
        installed = []
        
        # 从开始菜单目录查找（Windows�?
        if self.system == "Windows":
            start_menu = os.path.expanduser(r"~\AppData\Roaming\Microsoft\Windows\Start Menu\Programs")
            if os.path.exists(start_menu):
                for root, dirs, files in os.walk(start_menu):
                    for file in files:
                        if file.endswith('.lnk'):
                            installed.append(file[:-4])
        
        return installed





