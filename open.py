# -*- coding: utf-8 -*-
"""PersonalAI 控制台启动入口

用法：
    python open.py          命令行启动（已在本项目虚拟环境里时直接开窗口）
    双击 open.py            用 .venv 里的 pythonw 拉起，不带控制台窗口
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
VENV_ROOT = os.path.join(ROOT, ".venv")
VENV_PYTHONW = os.path.join(VENV_ROOT, "Scripts", "pythonw.exe")


def main() -> int:
    # 不在项目虚拟环境里运行（例如系统 Python 或双击）时，换用 .venv 的 pythonw 重开，
    # 避免缺依赖、也避免弹控制台窗口
    if os.path.exists(VENV_PYTHONW) and os.path.normcase(sys.prefix) != os.path.normcase(VENV_ROOT):
        subprocess.Popen([VENV_PYTHONW, os.path.abspath(__file__)],
                         cwd=ROOT, close_fds=True)
        return 0

    sys.path.insert(0, os.path.join(ROOT, "personalAi"))
    from gui.app import launch
    launch()
    return 0


if __name__ == "__main__":
    sys.exit(main())
