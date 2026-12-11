# -*- coding: utf-8 -*-
"""PersonalAI 控制台启动入口

用法：
    python open.py          在项目虚拟环境里启动（已带控制台）
    双击桌面「PersonalAI 控制台」快捷方式   用 .venv 里的 pythonw 拉起，不带控制台窗口

注意：直接双击 open.py 会被系统关联到编辑器打开源码，请用快捷方式启动。
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
VENV_ROOT = os.path.join(ROOT, ".venv")
VENV_SCRIPTS = os.path.join(VENV_ROOT, "Scripts")
VENV_PYTHONW = os.path.join(VENV_SCRIPTS, "pythonw.exe")

# 重开标记：子进程带上它就不会再判断一次，避免来回重启
BOOT_FLAG = "PERSONALAI_BOOTED"


def in_project_venv() -> bool:
    """当前解释器是否跑在项目 .venv 里

    注意不能用 sys.executable 判断：Windows 上 .venv 的 pythonw.exe 属于 venv 启动器，
    它会再拉起 C:\\Python314\\pythonw.exe 子进程，子进程的 sys.executable 指向基础安装，
    但 sys.prefix 依然是 .venv。所以这里比的是 sys.prefix。
    """
    return os.path.normcase(sys.prefix) == os.path.normcase(VENV_ROOT)


def main() -> int:
    if not os.environ.get(BOOT_FLAG) and os.path.exists(VENV_PYTHONW) and not in_project_venv():
        # 用系统 Python 或别的解释器跑起来了：换成 .venv 的 pythonw 重开，免缺依赖
        env = dict(os.environ)
        env[BOOT_FLAG] = "1"
        subprocess.Popen([VENV_PYTHONW, os.path.abspath(__file__)],
                         cwd=ROOT, env=env, close_fds=True)
        return 0

    sys.path.insert(0, os.path.join(ROOT, "personalAi"))
    from gui.app import launch
    launch()
    return 0


if __name__ == "__main__":
    sys.exit(main())
