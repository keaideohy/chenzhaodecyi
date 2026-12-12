# -*- coding: utf-8 -*-
"""
PersonalAI 图形控制台

把两件事从命令行搬到窗口里：
1. 控制插件：看插件清单、看能力、直接执行、重新扫描界面
2. 编写说明书：表单化编辑某个能力（用途/参数/步骤），保存走人工审核流程

顺带一个 AI 协作页：配置多个 API（预设或自定义接口，只需 Key + 地址 + 模型），
填一份输入，让它们并行各做各的活。

启动：
    python personalAi/gui/app.py
    python personalAi/main.py --gui
"""
import json
import os
import queue
import sys
import threading
import traceback
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from typing import Any, Dict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from appctl import BUILTIN_CAPABILITIES, aigen, get_hub  # noqa: E402
from appctl import spec as spec_mod  # noqa: E402
from core.multi_ai import (MultiAIHub, PROTOCOL_BY_LABEL, PROTOCOL_LABELS,  # noqa: E402
                           VENDOR_PRESETS, call_provider, has_key, make_provider,
                           provider_protocol)

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    _RootBase = TkinterDnD.Tk
    HAS_DND = True
except Exception:  # 未安装 tkinterdnd2 时降级为普通窗口 + 选择文件
    DND_FILES = None
    _RootBase = tk.Tk
    HAS_DND = False

APP_TITLE = "PersonalAI 控制台"
UI_FONT = ("Microsoft YaHei UI", 10)
UI_FONT_BOLD = ("Microsoft YaHei UI", 10, "bold")
MONO_FONT = ("Consolas", 10)

COLOR_MUTED = "#6b7280"
COLOR_BG = "#f5f6f8"
COLOR_CARD = "#ffffff"

# UIA 后端支持的控件动作（步骤里 action 的取值）
UIA_ACTIONS = ("click", "double_click", "right_click", "set_value", "get_value",
               "get_text", "toggle", "select", "expand", "collapse", "focus",
               "hotkey", "describe")


def pretty(value) -> str:
    """把任意结果渲染成易读文本"""
    if isinstance(value, str):
        return value
    try:
        return json.dumps(value, ensure_ascii=False, indent=2)
    except Exception:
        return str(value)


def json_or_empty(text: str, field: str):
    text = (text or "").strip()
    if not text:
        return {}
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"{field} 不是合法 JSON: {e}") from e


class PersonalAIGui(_RootBase):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1260x820")
        self.minsize(1080, 700)
        self.configure(bg=COLOR_BG)

        self.hub = get_hub()
        self.ai_hub = MultiAIHub()
        self._queue: "queue.Queue" = queue.Queue()
        self._busy = False

        self._setup_style()
        self._build_header()
        self._build_statusbar()

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=(0, 4))

        self.tab_apps = AppsTab(self.notebook, self)
        self.tab_spec = SpecTab(self.notebook, self)
        self.tab_pending = PendingTab(self.notebook, self)
        self.tab_ai = AITab(self.notebook, self)
        self.tab_help = HelpTab(self.notebook, self)

        self.notebook.add(self.tab_apps, text=" 应用控制 ")
        self.notebook.add(self.tab_spec, text=" 说明书编辑 ")
        self.notebook.add(self.tab_pending, text=" 待审审批 ")
        self.notebook.add(self.tab_ai, text=" AI 协作 ")
        self.notebook.add(self.tab_help, text=" 帮助 ")

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(80, self._poll)

        self.log("控制台已启动。插件目录: " + self.hub.registry.apps_dir)
        self.tab_apps.refresh(load=True)
        self.update_pending_badge()

    def update_pending_badge(self):
        """待审页签显示待审插件数量，避免忘了去核准"""
        try:
            count = sum(1 for p in self.hub.registry.all() if p.load_pending())
        except Exception:
            count = 0
        self.notebook.tab(self.tab_pending,
                          text=f" 待审审批（{count}） " if count else " 待审审批 ")

    # ---------- 基础设施 ----------

    def _setup_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("vista")
        except tk.TclError:
            pass
        style.configure(".", font=UI_FONT)
        style.configure("TNotebook", background=COLOR_BG)
        style.configure("TNotebook.Tab", padding=(16, 7), font=UI_FONT)
        style.configure("TFrame", background=COLOR_BG)
        style.configure("Card.TFrame", background=COLOR_CARD)
        style.configure("TLabel", background=COLOR_BG)
        style.configure("Card.TLabel", background=COLOR_CARD)
        style.configure("Muted.TLabel", background=COLOR_BG, foreground=COLOR_MUTED)
        style.configure("Title.TLabel", background=COLOR_BG, font=("Microsoft YaHei UI", 15, "bold"))
        style.configure("Treeview", font=UI_FONT, rowheight=25, background=COLOR_CARD,
                        fieldbackground=COLOR_CARD)
        style.configure("Treeview.Heading", font=UI_FONT_BOLD, padding=(6, 4))
        style.configure("TButton", padding=(10, 5))
        style.configure("Accent.TButton", padding=(12, 6), font=UI_FONT_BOLD)
        style.configure("Status.TLabel", background="#eceef2", foreground="#374151")

    def _build_header(self):
        header = ttk.Frame(self, padding=(14, 10, 14, 6))
        header.pack(fill="x")
        ttk.Label(header, text="PersonalAI 控制台", style="Title.TLabel").pack(side="left")
        ttk.Label(header,
                  text="插件控制 · 说明书人工审核 · 多 AI 并行协作",
                  style="Muted.TLabel").pack(side="left", padx=(14, 0), pady=(6, 0))
        ttk.Button(header, text="刷新全部", command=self.refresh_all).pack(side="right")

    def _build_statusbar(self):
        bar = ttk.Frame(self, padding=(10, 4))
        bar.pack(fill="x", side="bottom")
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(bar, textvariable=self.status_var, style="Status.TLabel",
                  anchor="w").pack(side="left", fill="x", expand=True)
        self.log_box = tk.Text(bar, height=4, font=MONO_FONT, bg="#1f2430", fg="#d7dce6",
                               bd=0, padx=8, pady=6, wrap="word")
        self.log_box.pack(fill="x", pady=(4, 0))
        self.log_box.configure(state="disabled")

    def log(self, message: str):
        self.status_var.set(message.splitlines()[0][:160] if message else "")
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message.rstrip() + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def post(self, callback, payload):
        """从工作线程安全地回到主线程"""
        self._queue.put((callback, payload))

    def submit(self, work, on_done, on_error=None):
        """把阻塞操作丢到后台线程执行（UIA/adb 调用不能卡住窗口）"""
        def runner():
            try:
                result = work()
            except Exception as e:  # noqa: BLE001
                self.post(on_error or (lambda err: self.log(f"操作失败: {err}")), e)
                return
            self.post(on_done, result)

        threading.Thread(target=runner, daemon=True).start()

    def _poll(self):
        while True:
            try:
                callback, payload = self._queue.get_nowait()
            except queue.Empty:
                break
            try:
                callback(payload)
            except Exception:
                self.log("界面回调异常:\n" + traceback.format_exc())
        self.after(80, self._poll)

    def refresh_all(self):
        self.tab_apps.refresh(load=True)
        self.tab_spec.refresh_plugins()
        self.tab_pending.refresh()
        self.tab_ai.refresh()
        self.update_pending_badge()

    def _on_close(self):
        try:
            self.hub.registry.reload()
        except Exception:
            pass
        self.destroy()


class AppsTab(ttk.Frame):
    """插件 + 能力 + 执行"""

    def __init__(self, master, app: PersonalAIGui):
        super().__init__(master, padding=10)
        self.app = app
        self.plugin_ids = {}

        pane = ttk.Panedwindow(self, orient="horizontal")
        pane.pack(fill="both", expand=True)

        # ---- 左：插件列表 ----
        left = ttk.Frame(pane)
        pane.add(left, weight=1)
        ttk.Label(left, text="插件清单", font=UI_FONT_BOLD).pack(anchor="w")
        ttk.Label(left, text="每个软件一个插件目录，目录名即 app_id",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 6))

        cols = ("id", "name", "scope", "caps")
        self.app_tree = ttk.Treeview(left, columns=cols, show="headings", selectmode="browse")
        for col, text, width in (("id", "app_id", 130), ("name", "名称", 120),
                                 ("scope", "层级/后端", 110), ("caps", "可执行/总数", 110)):
            self.app_tree.heading(col, text=text)
            self.app_tree.column(col, width=width, anchor="w")
        self.app_tree.pack(fill="both", expand=True)
        self.app_tree.bind("<<TreeviewSelect>>", self._on_plugin_select)
        self.app_tree.bind("<Button-3>", self._on_app_right_click)

        btns = ttk.Frame(left)
        btns.pack(fill="x", pady=(8, 0))
        row1 = ttk.Frame(btns)
        row1.pack(fill="x")
        ttk.Button(row1, text="刷新", command=lambda: self.refresh(load=True)).pack(side="left")
        self.launch_btn = ttk.Button(row1, text="启动应用", style="Accent.TButton",
                                     command=self.launch_selected)
        self.launch_btn.pack(side="left", padx=6)
        row2 = ttk.Frame(btns)
        row2.pack(fill="x", pady=(4, 0))
        ttk.Button(row2, text="添加应用（拖入 exe）", command=self.add_app).pack(side="left")
        ttk.Button(row2, text="扫描界面", command=self.probe_selected).pack(side="left", padx=6)
        ttk.Button(row2, text="查看说明书", command=self.show_spec).pack(side="left")

        # ---- 右：能力 + 执行 ----
        right = ttk.Frame(pane)
        pane.add(right, weight=3)
        self.title_var = tk.StringVar(value="请选择左侧插件")
        ttk.Label(right, textvariable=self.title_var, font=UI_FONT_BOLD).pack(anchor="w")

        cap_cols = ("name", "title", "status", "steps")
        self.cap_tree = ttk.Treeview(right, columns=cap_cols, show="headings", height=9,
                                     selectmode="browse")
        for col, text, width in (("name", "能力", 190), ("title", "用途", 280),
                                 ("status", "状态", 80), ("steps", "步骤", 220)):
            self.cap_tree.heading(col, text=text)
            self.cap_tree.column(col, width=width, anchor="w")
        self.cap_tree.pack(fill="both", expand=True, pady=(6, 0))
        self.cap_tree.tag_configure("approved", foreground="#0f766e")
        self.cap_tree.tag_configure("draft", foreground="#9a3412")
        self.cap_tree.tag_configure("pending", foreground="#1d4ed8")
        self.cap_tree.tag_configure("rejected", foreground="#b91c1c")
        self.cap_tree.bind("<<TreeviewSelect>>", self._on_cap_select)

        run_box = ttk.LabelFrame(right, text="执行", padding=8)
        run_box.pack(fill="both", padx=0, pady=(10, 0))
        top = ttk.Frame(run_box)
        top.pack(fill="x")
        ttk.Label(top, text="能力").pack(side="left")
        self.cap_var = tk.StringVar()
        self.cap_combo = ttk.Combobox(top, textvariable=self.cap_var, width=34)
        self.cap_combo.pack(side="left", padx=(6, 12))
        ttk.Label(top, text="参数 JSON").pack(side="left")
        self.run_btn = ttk.Button(top, text="执行", style="Accent.TButton", command=self.run_cap)
        self.run_btn.pack(side="right")

        self.params_box = tk.Text(run_box, height=4, font=MONO_FONT, wrap="none")
        self.params_box.pack(fill="x", pady=(6, 0))
        ttk.Label(run_box, text="结果", font=UI_FONT_BOLD).pack(anchor="w", pady=(8, 2))
        self.result_box = tk.Text(run_box, height=9, font=MONO_FONT, wrap="word")
        self.result_box.pack(fill="both", expand=True)

    # ---------- 刷新 ----------

    def refresh(self, load: bool = False):
        if load:
            self.app.hub.registry.reload()
        plugins = self.app.hub.registry.all()
        self.app_tree.delete(*self.app_tree.get_children())
        self.plugin_ids = {}
        for p in plugins:
            scope = p.manifest.get("scope") or "app"
            backend = p.manifest.get("backend") or ("uia" if scope == "app" else "-")
            approved = len(p.capabilities())
            total = len(p.capabilities(include_unapproved=True))
            iid = self.app_tree.insert("", "end", values=(
                p.app_id, p.name, f"{scope}/{backend}", f"{approved}/{total}"))
            self.plugin_ids[iid] = p.app_id
        self.app.log(f"已加载 {len(plugins)} 个插件")

    def _selected_plugin(self):
        sel = self.app_tree.selection()
        if not sel:
            return None
        return self.app.hub.registry.get(self.plugin_ids.get(sel[0], ""))

    def _on_plugin_select(self, _event=None):
        plugin = self._selected_plugin()
        if plugin is None:
            return
        self.title_var.set(f"{plugin.name}（{plugin.app_id}） · {plugin.exe or '无 exe'}")
        self.cap_tree.delete(*self.cap_tree.get_children())
        caps = plugin.capabilities(include_unapproved=True)
        for name, cap in caps.items():
            status = cap.get("status") or "draft"
            steps = " -> ".join(s.get("action", "") for s in cap.get("steps") or [])
            self.cap_tree.insert("", "end", values=(
                name, cap.get("title") or cap.get("description", "")[:40], status, steps),
                tags=(status,))
        self.cap_combo.configure(values=list(BUILTIN_CAPABILITIES) + list(caps))
        self.cap_var.set("")
        self.params_box.delete("1.0", "end")

    def _on_cap_select(self, _event=None):
        plugin = self._selected_plugin()
        sel = self.cap_tree.selection()
        if plugin is None or not sel:
            return
        name = self.cap_tree.item(sel[0], "values")[0]
        cap = plugin.capabilities(include_unapproved=True).get(name) or {}
        self.cap_var.set(name)
        self.params_box.delete("1.0", "end")
        params = cap.get("params") or {}
        if params:
            skeleton = {k: "" for k in params}
            self.params_box.insert("1.0", json.dumps(skeleton, ensure_ascii=False, indent=2))

    # ---------- 操作 ----------

    def launch_selected(self):
        """快捷启动：拉起当前插件的软件窗口，已打开则切到前台"""
        plugin = self._selected_plugin()
        if plugin is None:
            messagebox.showinfo("提示", "先在左侧选择一个插件")
            return
        if (plugin.manifest.get("scope") or "app") != "app":
            messagebox.showinfo("提示", f"{plugin.app_id} 是系统级/设备级插件，没有窗口可启动")
            return

        self.launch_btn.configure(state="disabled")
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", f"正在启动 {plugin.name} ...")
        self.app.log(f"启动应用: {plugin.app_id}")

        def done(result):
            self.launch_btn.configure(state="normal")
            self.result_box.delete("1.0", "end")
            self.result_box.insert("1.0", pretty(result))
            if result.get("success"):
                self.app.log(f"{plugin.app_id}: {result.get('note') or '已启动'}")
            else:
                self.app.log(f"{plugin.app_id} 启动失败: {result.get('error')}")

        def failed(err):
            self.launch_btn.configure(state="normal")
            self.result_box.delete("1.0", "end")
            self.result_box.insert("1.0", f"启动异常: {err}")
            self.app.log(f"启动异常: {err}")

        self.app.submit(
            lambda: self.app.hub.runtime.execute(plugin.app_id, "@launch"),
            done, failed)

    def probe_selected(self):
        plugin = self._selected_plugin()
        if plugin is None:
            messagebox.showinfo("提示", "先在左侧选择一个插件")
            return
        self.app.log(f"正在扫描 {plugin.app_id} 的界面控件（窗口需已打开）...")

        def done(result):
            text = result.get("result") or result.get("error") or pretty(result)
            self.app.log(text)
            count = result.get("count")
            if count is not None and count < 3:
                self.app.log(
                    f"提示: 只扫到 {count} 个可交互控件。Electron/自绘界面（微信、钉钉、"
                    f"VS Code 等）常见这种情况；可写 driver.py、改用系统级后端，"
                    f"或用「查看说明书」手动补能力。")
            self.refresh(load=True)
            self.app.tab_pending.refresh()
            self.app.update_pending_badge()

        self.app.submit(lambda: self.app.hub.handle(f"probe {plugin.app_id}"), done)

    def show_spec(self):
        plugin = self._selected_plugin()
        if plugin is None:
            messagebox.showinfo("提示", "先在左侧选择一个插件")
            return
        _show_text_window(self, f"{plugin.app_id} 说明书", spec_mod.render_text(plugin.spec))

    def add_app(self):
        """拖入 exe / 快捷方式，自动创建插件并扫描说明书草稿"""
        AddAppDialog(self, self.app)

    # ---------- 右键：单条能力编辑 / AI 生成 ----------

    def _on_app_right_click(self, event):
        iid = self.app_tree.identify_row(event.y)
        if not iid:
            return
        self.app_tree.selection_set(iid)
        self._on_plugin_select()
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="添加 / 修改单条能力…", command=self.edit_capability)
        menu.add_command(label="用 AI 生成一条能力…", command=self.ai_generate_capability)
        menu.add_separator()
        menu.add_command(label="查看说明书", command=self.show_spec)
        menu.add_command(label="扫描界面（生成待审草稿）", command=self.probe_selected)
        menu.add_command(label="启动应用", command=self.launch_selected)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _selected_cap_name(self) -> str:
        sel = self.cap_tree.selection()
        if not sel:
            return ""
        values = self.cap_tree.item(sel[0], "values")
        return values[0] if values else ""

    def edit_capability(self):
        """只编辑当前插件的一条能力，不动整份说明书"""
        plugin = self._selected_plugin()
        if plugin is None:
            messagebox.showinfo("提示", "先在左侧插件列表选择一个插件")
            return
        CapabilityDialog(self, self.app, plugin, preselect=self._selected_cap_name())

    def ai_generate_capability(self):
        """自然语言描述 -> AI 生成一条能力，核对后写入待审"""
        plugin = self._selected_plugin()
        if plugin is None:
            messagebox.showinfo("提示", "先在左侧插件列表选择一个插件")
            return
        if (plugin.manifest.get("scope") or "app") != "app":
            messagebox.showinfo(
                "提示",
                f"{plugin.app_id} 是系统级/设备级插件，AI 生成目前只支持窗口类应用；"
                f"可用「添加 / 修改单条能力」手动编写。")
            return
        AIGenerateDialog(self, self.app, plugin)

    def run_cap(self):
        plugin = self._selected_plugin()
        capability = self.cap_var.get().strip()
        if plugin is None or not capability:
            messagebox.showinfo("提示", "先选择插件和能力")
            return
        try:
            params = json_or_empty(self.params_box.get("1.0", "end"), "参数")
        except ValueError as e:
            messagebox.showerror("参数错误", str(e))
            return

        self.run_btn.configure(state="disabled")
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", "正在执行...")
        self.app.log(f"执行 {plugin.app_id} / {capability}")

        def done(result):
            self.run_btn.configure(state="normal")
            self.result_box.delete("1.0", "end")
            self.result_box.insert("1.0", pretty(result))
            flag = "成功" if result.get("success") else "失败"
            self.app.log(f"{plugin.app_id} / {capability}: {flag} "
                         f"({result.get('elapsed', '-')}s)")

        def failed(err):
            self.run_btn.configure(state="normal")
            self.result_box.delete("1.0", "end")
            self.result_box.insert("1.0", f"执行异常: {err}")
            self.app.log(f"执行异常: {err}")

        self.app.submit(
            lambda: self.app.hub.runtime.execute(plugin.app_id, capability, params),
            done, failed)


class AddAppDialog(tk.Toplevel):
    """拖入 exe / 快捷方式 -> 自动创建插件并扫描待审说明书"""

    def __init__(self, master, app: PersonalAIGui):
        super().__init__(master)
        self.app = app
        self.busy = False
        self.title("添加应用插件")
        self.geometry("640x460")
        self.minsize(560, 380)
        self.transient(master.winfo_toplevel())
        self.grab_set()

        frame = ttk.Frame(self, padding=12)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="把软件 exe 或桌面快捷方式拖进来",
                  font=UI_FONT_BOLD).pack(anchor="w")
        ttk.Label(frame,
                  text="拖入后会自动启动软件、定位窗口、扫描控件并生成待审说明书；"
                       "到「待审审批」页核准后能力才可执行。",
                  style="Muted.TLabel", wraplength=600, justify="left").pack(
            anchor="w", pady=(2, 8))

        self.drop_area = tk.Label(
            frame, text=self._drop_text(), bg="#eef2ff", fg="#1d4ed8",
            relief="groove", bd=2, height=5, justify="center",
            font=("Microsoft YaHei UI", 11))
        self.drop_area.pack(fill="x")

        row = ttk.Frame(frame)
        row.pack(fill="x", pady=(10, 0))
        ttk.Label(row, text="文件路径").pack(side="left")
        self.path_var = tk.StringVar()
        self.path_entry = ttk.Entry(row, textvariable=self.path_var)
        self.path_entry.pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(row, text="选择文件…", command=self.browse).pack(side="left")

        btns = ttk.Frame(frame)
        btns.pack(fill="x", pady=(10, 0))
        self.start_btn = ttk.Button(btns, text="开始添加", style="Accent.TButton",
                                    command=self.start)
        self.start_btn.pack(side="left")
        ttk.Button(btns, text="关闭", command=self.destroy).pack(side="right")

        self.status = tk.Text(frame, height=8, font=MONO_FONT, wrap="word")
        self.status.pack(fill="both", expand=True, pady=(10, 0))
        self.status.configure(state="disabled")

        if HAS_DND:
            for widget in (self, self.drop_area, self.path_entry):
                widget.drop_target_register(DND_FILES)
                widget.dnd_bind("<<Drop>>", self._on_drop)

    def _drop_text(self) -> str:
        if HAS_DND:
            return "拖到这里\n支持 .exe 和 .lnk 快捷方式"
        return ("拖拽未启用（未安装 tkinterdnd2）\n"
                "可用下方「选择文件…」或粘贴路径")

    # ---------- 交互 ----------

    def _on_drop(self, event):
        try:
            paths = self.tk.splitlist(event.data)
        except Exception:
            paths = [str(event.data)]
        path = next((p for p in paths if p), "")
        if not path or self.busy:
            return
        self.path_var.set(path)
        self.start()

    def browse(self):
        path = filedialog.askopenfilename(
            parent=self, title="选择程序或快捷方式",
            filetypes=[("程序或快捷方式", "*.exe *.lnk"), ("所有文件", "*.*")])
        if path:
            self.path_var.set(path)
            self.start()

    def _set_status(self, text: str):
        self.status.configure(state="normal")
        self.status.delete("1.0", "end")
        self.status.insert("1.0", text)
        self.status.configure(state="disabled")

    def start(self):
        if self.busy:
            return
        path = self.path_var.get().strip().strip('"')
        if not path:
            messagebox.showinfo("提示", "先拖入或选择一个 exe / 快捷方式", parent=self)
            return
        if not os.path.isfile(path):
            messagebox.showerror("路径错误", f"文件不存在:\n{path}", parent=self)
            return

        self.busy = True
        self.start_btn.configure(state="disabled")
        self._set_status("正在启动软件并扫描界面（最多约 20 秒，请稍候）…\n" + path)
        self.app.log(f"添加应用: {path}")
        self.app.submit(lambda: self.app.hub.install_from_path(path),
                        self._done, self._failed)

    def _done(self, result):
        self.busy = False
        self.start_btn.configure(state="normal")
        if result.get("success"):
            text = result.get("result") or "已添加"
            self._set_status(text + "\n\n插件清单已刷新。")
            self.app.log(text)
            self.app.tab_apps.refresh(load=True)
            self.app.tab_pending.refresh()
            self.app.update_pending_badge()
            app_id = result.get("app_id")
            tree = self.app.tab_apps.app_tree
            for iid, pid in self.app.tab_apps.plugin_ids.items():
                if pid == app_id:
                    tree.selection_set(iid)
                    tree.see(iid)
                    break
        else:
            error = result.get("error") or "添加失败"
            self._set_status(error)
            self.app.log(error)

    def _failed(self, err):
        self.busy = False
        self.start_btn.configure(state="normal")
        message = f"添加异常: {err}"
        self._set_status(message)
        self.app.log(message)


class SpecTab(ttk.Frame):
    """说明书可视化编辑"""

    STATUS_OPTIONS = ("draft", "pending", "approved", "rejected")

    def __init__(self, master, app: PersonalAIGui):
        super().__init__(master, padding=10)
        self.app = app
        self.plugin_labels = {}
        self.current_plugin = None
        self.original_name = ""
        self.steps: list = []

        head = ttk.Frame(self)
        head.pack(fill="x")
        ttk.Label(head, text="插件").pack(side="left")
        self.plugin_var = tk.StringVar()
        self.plugin_combo = ttk.Combobox(head, textvariable=self.plugin_var, width=32,
                                         state="readonly")
        self.plugin_combo.pack(side="left", padx=(6, 16))
        self.plugin_combo.bind("<<ComboboxSelected>>", lambda _e: self.load_plugin())

        ttk.Label(head, text="能力").pack(side="left")
        self.cap_var = tk.StringVar()
        self.cap_combo = ttk.Combobox(head, textvariable=self.cap_var, width=34)
        self.cap_combo.pack(side="left", padx=(6, 6))
        self.cap_combo.bind("<<ComboboxSelected>>", lambda _e: self.load_capability())
        ttk.Button(head, text="载入", command=self.load_capability).pack(side="left")
        ttk.Button(head, text="新建能力", command=self.new_capability).pack(side="left", padx=6)
        ttk.Button(head, text="整份说明书", command=self.show_whole).pack(side="right")

        form = ttk.Frame(self)
        form.pack(fill="both", expand=True, pady=(10, 0))
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        self.name_entry = self._row_entry(form, 0, "能力名", 0)
        self.title_entry = self._row_entry(form, 0, "标题", 2)
        self.keywords_entry = self._row_entry(form, 1, "关键词", 0)
        self.status_var = tk.StringVar(value="draft")
        ttk.Label(form, text="状态").grid(row=1, column=2, sticky="e", padx=(12, 6), pady=4)
        ttk.Combobox(form, textvariable=self.status_var, values=self.STATUS_OPTIONS,
                     state="readonly", width=16).grid(row=1, column=3, sticky="w", pady=4)

        ttk.Label(form, text="用途说明").grid(row=2, column=0, sticky="ne", padx=(0, 6), pady=4)
        self.desc_box = tk.Text(form, height=3, font=UI_FONT, wrap="word")
        self.desc_box.grid(row=2, column=1, columnspan=3, sticky="nsew", pady=4)
        ttk.Label(form, text="关键词用逗号分隔；用途说明会用于语义匹配").grid(
            row=3, column=1, columnspan=3, sticky="w")
        form.rowconfigure(3, weight=0)

        lower = ttk.Frame(self)
        lower.pack(fill="both", expand=True, pady=(8, 0))
        lower.columnconfigure(0, weight=1)
        lower.columnconfigure(1, weight=2)

        ttk.Label(lower, text="参数定义（JSON：参数名 -> {required, description}）").grid(
            row=0, column=0, sticky="w")
        self.params_box = tk.Text(lower, height=9, font=MONO_FONT, wrap="none")
        self.params_box.grid(row=1, column=0, sticky="nsew", padx=(0, 10))

        ttk.Label(lower, text="步骤（按顺序执行，双击编辑）").grid(row=0, column=1, sticky="w")

        step_box = ttk.Frame(lower)
        step_box.grid(row=1, column=1, sticky="nsew")
        step_cols = ("no", "action", "selector", "extra")
        self.step_tree = ttk.Treeview(step_box, columns=step_cols, show="headings", height=9)
        for col, text, width in (("no", "#", 36), ("action", "动作", 110),
                                 ("selector", "控件选择器", 300), ("extra", "附加", 130)):
            self.step_tree.heading(col, text=text)
            self.step_tree.column(col, width=width, anchor="w")
        self.step_tree.pack(fill="both", expand=True)
        self.step_tree.bind("<Double-1>", lambda _e: self.edit_step())

        step_btns = ttk.Frame(step_box)
        step_btns.pack(fill="x", pady=(4, 0))
        ttk.Button(step_btns, text="添加", command=self.add_step).pack(side="left")
        ttk.Button(step_btns, text="编辑", command=self.edit_step).pack(side="left", padx=4)
        ttk.Button(step_btns, text="删除", command=self.del_step).pack(side="left")
        ttk.Button(step_btns, text="上移", command=lambda: self.move_step(-1)).pack(
            side="left", padx=4)
        ttk.Button(step_btns, text="下移", command=lambda: self.move_step(1)).pack(side="left")
        ttk.Button(step_btns, text="JSON 批量", command=self.edit_steps_json).pack(side="right")

        lower.rowconfigure(1, weight=1)

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(10, 0))
        ttk.Label(actions, text="保存为待审 = 写入 spec.pending.json，核准后才生效",
                  style="Muted.TLabel").pack(side="left")
        ttk.Button(actions, text="保存为待审", style="Accent.TButton",
                   command=self.save_pending).pack(side="right")

        self.refresh_plugins()

    def _row_entry(self, parent, row: int, label: str, col: int) -> ttk.Entry:
        ttk.Label(parent, text=label).grid(row=row, column=col, sticky="e", padx=(0, 6), pady=4)
        entry = ttk.Entry(parent)
        entry.grid(row=row, column=col + 1, sticky="ew", pady=4,
                   padx=(0, 12 if col == 0 else 0))
        return entry

    # ---------- 数据加载 ----------

    def refresh_plugins(self):
        plugins = self.app.hub.registry.all()
        values = []
        self.plugin_labels = {}
        for p in plugins:
            label = f"{p.name}（{p.app_id}）"
            values.append(label)
            self.plugin_labels[label] = p.app_id
        self.plugin_combo.configure(values=values)
        if values and self.plugin_var.get() not in values:
            self.plugin_var.set(values[0])
            self.load_plugin()

    def load_plugin(self):
        app_id = self.plugin_labels.get(self.plugin_var.get())
        self.current_plugin = self.app.hub.registry.get(app_id) if app_id else None
        caps = list((self.current_plugin.capabilities(include_unapproved=True)
                     if self.current_plugin else {}).keys())
        self.cap_combo.configure(values=caps)
        self.cap_var.set("")
        self.clear_form()
        self.app.log(f"说明书编辑: {app_id or '-'}，共 {len(caps)} 个能力")

    def clear_form(self):
        self.original_name = ""
        for entry in (self.name_entry, self.title_entry, self.keywords_entry):
            entry.delete(0, "end")
        self.status_var.set("draft")
        for box in (self.desc_box, self.params_box):
            box.delete("1.0", "end")
        self.params_box.insert("1.0", "{}")
        self.steps = []
        self._render_steps()

    def load_capability(self):
        if self.current_plugin is None:
            return
        name = self.cap_var.get().strip()
        cap = self.current_plugin.capabilities(include_unapproved=True).get(name)
        if not cap:
            self.app.log(f"{name}: 新能力，表单为空，填写后保存")
            self.original_name = ""
            self.clear_form()
            self.name_entry.insert(0, name)
            return
        self.clear_form()
        self.original_name = name
        self.name_entry.insert(0, name)
        self.title_entry.insert(0, cap.get("title", ""))
        self.keywords_entry.insert(0, ", ".join(cap.get("keywords") or []))
        self.status_var.set(cap.get("status") or "draft")
        self.desc_box.insert("1.0", cap.get("description", ""))
        self.params_box.delete("1.0", "end")
        self.params_box.insert("1.0", pretty(cap.get("params") or {}))
        self.steps = json.loads(json.dumps(cap.get("steps") or []))
        self._render_steps()
        self.app.log(f"已载入 {name}（状态 {cap.get('status') or 'draft'}）")

    def new_capability(self):
        self.clear_form()
        self.app.log("新建能力：填写能力名、用途和步骤后保存")

    # ---------- 步骤编辑 ----------

    def _render_steps(self, select: int = -1):
        self.step_tree.delete(*self.step_tree.get_children())
        for i, step in enumerate(self.steps):
            selector = step.get("selector") or {}
            sel_text = ", ".join(
                f"{k}={v}" for k, v in selector.items()
                if not isinstance(v, (dict, list)))
            extra = []
            if step.get("params"):
                extra.append("有参数")
            if step.get("wait_after"):
                extra.append(f"等待 {step['wait_after']}s")
            iid = self.step_tree.insert("", "end", values=(
                i + 1, step.get("action", ""), sel_text[:70], " · ".join(extra)))
            if i == select:
                self.step_tree.selection_set(iid)
                self.step_tree.see(iid)

    def _selected_step(self) -> int:
        sel = self.step_tree.selection()
        if not sel:
            return -1
        return self.step_tree.index(sel[0])

    def add_step(self):
        def applied(step):
            self.steps.append(step)
            self._render_steps(len(self.steps) - 1)
            self.app.log(f"已添加步骤: {step.get('action')}")

        StepDialog(self, None, applied)

    def edit_step(self):
        index = self._selected_step()
        if index < 0:
            messagebox.showinfo("提示", "先选中一个步骤")
            return

        def applied(step):
            self.steps[index] = step
            self._render_steps(index)

        StepDialog(self, self.steps[index], applied)

    def del_step(self):
        index = self._selected_step()
        if index < 0:
            return
        step = self.steps.pop(index)
        self._render_steps(min(index, len(self.steps) - 1))
        self.app.log(f"已删除步骤: {step.get('action')}")

    def move_step(self, offset: int):
        index = self._selected_step()
        target = index + offset
        if index < 0 or not (0 <= target < len(self.steps)):
            return
        self.steps[index], self.steps[target] = self.steps[target], self.steps[index]
        self._render_steps(target)

    def edit_steps_json(self):
        def applied(steps):
            self.steps = steps
            self._render_steps()
            self.app.log(f"步骤已更新，共 {len(steps)} 步")

        _StepsJsonDialog(self, self.steps, applied)


    def show_whole(self):
        if self.current_plugin is None:
            return
        _show_text_window(self, f"{self.current_plugin.app_id} 说明书",
                          spec_mod.render_text(self.current_plugin.spec))

    # ---------- 组装与保存 ----------

    def _build_capability(self):
        name = self.name_entry.get().strip()
        if not name:
            raise ValueError("能力名不能为空")
        params = json_or_empty(self.params_box.get("1.0", "end"), "参数定义")
        steps = json.loads(json.dumps(self.steps))
        if not isinstance(params, dict):
            raise ValueError("参数定义必须是 JSON 对象")
        if not steps:
            raise ValueError("至少需要一个步骤，点下方「添加」")
        for i, step in enumerate(steps):
            if not isinstance(step, dict) or not step.get("action"):
                raise ValueError(f"第 {i + 1} 步缺少 action")
        keywords = [k.strip() for k in
                    self.keywords_entry.get().replace("，", ",").split(",") if k.strip()]
        return name, {
            "title": self.title_entry.get().strip() or name,
            "description": self.desc_box.get("1.0", "end").strip(),
            "keywords": keywords,
            "status": self.status_var.get() or "draft",
            "params": params,
            "steps": steps,
        }

    def save_pending(self):
        if self.current_plugin is None:
            messagebox.showinfo("提示", "先选择插件")
            return
        try:
            name, cap = self._build_capability()
        except ValueError as e:
            messagebox.showerror("校验失败", str(e))
            return

        plugin = self.current_plugin
        pending = plugin.load_pending() or json.loads(json.dumps(plugin.spec))
        pending.setdefault("capabilities", {})
        if self.original_name and self.original_name != name:
            pending["capabilities"].pop(self.original_name, None)
        pending["capabilities"][name] = cap
        pending["app_id"] = plugin.app_id
        pending["app_name"] = plugin.name
        pending["updated_by"] = "human"

        errors = spec_mod.validate(pending)
        if errors:
            messagebox.showerror("说明书校验失败", "\n".join(errors[:8]))
            return
        plugin.save_pending(pending)
        self.original_name = name
        self.cap_var.set(name)
        self.cap_combo.configure(values=list(pending["capabilities"].keys()))
        self.app.tab_pending.refresh()
        self.app.update_pending_badge()
        self.app.log(f"{plugin.app_id}: 能力「{name}」已写入待审说明书，尚未生效，"
                     f"请到「待审审批」页核准")
        messagebox.showinfo(
            "已提交待审",
            f"能力「{name}」已写入待审版本，当前还不会生效。\n\n"
            "请切到「待审审批」页，勾选这次改动后点「核准」；核准前执行会被拒绝。")


class PendingTab(ttk.Frame):
    """待审说明书：看差异、勾选、核准或驳回"""

    def __init__(self, master, app: PersonalAIGui):
        super().__init__(master, padding=10)
        self.app = app
        self.rows = {}
        self.checked = set()

        ttk.Label(self, text="待审说明书", font=UI_FONT_BOLD).pack(anchor="w")
        ttk.Label(self, text="AI 扫描/优化生成的能力默认 draft，勾选核准后才可执行。"
                             "未勾选的能力不会合入，待审文件提交后即被删除。",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 8))

        pane = ttk.Panedwindow(self, orient="vertical")
        pane.pack(fill="both", expand=True)

        upper = ttk.Frame(pane)
        pane.add(upper, weight=3)
        cols = ("check", "app", "cap", "change", "title")
        self.tree = ttk.Treeview(upper, columns=cols, show="headings", selectmode="browse")
        for col, text, width in (("check", "核准", 52), ("app", "插件", 130),
                                 ("cap", "能力", 220), ("change", "变更", 80),
                                 ("title", "用途", 360)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.tag_configure("added", foreground="#0f766e")
        self.tree.tag_configure("changed", foreground="#1d4ed8")
        self.tree.tag_configure("removed", foreground="#b91c1c")
        self.tree.bind("<<TreeviewSelect>>", self._show_detail)
        self.tree.bind("<Double-1>", self._toggle_by_event)

        lower = ttk.Frame(pane)
        pane.add(lower, weight=2)
        ttk.Label(lower, text="变更详情（选中行查看）").pack(anchor="w")
        self.detail = tk.Text(lower, height=12, font=MONO_FONT, wrap="word")
        self.detail.pack(fill="both", expand=True)

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(8, 0))
        ttk.Button(actions, text="刷新", command=self.refresh).pack(side="left")
        ttk.Button(actions, text="全选", command=lambda: self._set_all(True)).pack(side="left", padx=6)
        ttk.Button(actions, text="全不选", command=lambda: self._set_all(False)).pack(side="left")
        ttk.Button(actions, text="切换勾选", command=self._toggle_selected).pack(side="left", padx=6)
        ttk.Button(actions, text="驳回", command=self.reject).pack(side="right")
        ttk.Button(actions, text="核准勾选", style="Accent.TButton",
                   command=self.approve).pack(side="right", padx=8)

    # ---------- 数据 ----------

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        self.rows.clear()
        self.checked.clear()
        self.detail.delete("1.0", "end")
        self.app.hub.registry.reload()
        total = 0
        for plugin in self.app.hub.registry.all():
            pending = plugin.load_pending()
            if not pending:
                continue
            diff = spec_mod.diff(plugin.spec, pending)
            caps = pending.get("capabilities") or {}
            for change, names in (("新增", diff["added"]), ("修改", diff["changed"]),
                                  ("删除", diff["removed"])):
                for name in names:
                    cap = caps.get(name) or {}
                    title = (cap.get("title") or cap.get("description") or "")[:80]
                    iid = self.tree.insert("", "end", values=(
                        "☐", plugin.app_id, name, change, title), tags=(change,))
                    self.rows[iid] = {"app": plugin.app_id, "cap": name, "change": change}
                    total += 1
        self.app.log(f"待审条目 {total} 个")

    def _set_checked(self, iid: str, checked: bool):
        values = list(self.tree.item(iid, "values"))
        values[0] = "☑" if checked else "☐"
        self.tree.item(iid, values=values)
        if checked:
            self.checked.add(iid)
        else:
            self.checked.discard(iid)

    def _set_all(self, checked: bool):
        for iid in self.rows:
            self._set_checked(iid, checked)

    def _toggle_selected(self):
        for iid in self.tree.selection():
            self._set_checked(iid, iid not in self.checked)

    def _toggle_by_event(self, event):
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        column = self.tree.identify_column(event.x)
        if column == "#1":
            self._set_checked(iid, iid not in self.checked)

    def _show_detail(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        row = self.rows.get(sel[0])
        if not row:
            return
        plugin = self.app.hub.registry.get(row["app"])
        if plugin is None:
            return
        pending = plugin.load_pending() or {}
        new_cap = (pending.get("capabilities") or {}).get(row["cap"]) or {}
        old_cap = (plugin.spec.get("capabilities") or {}).get(row["cap"]) or {}
        text = [f"【{row['change']}】{row['app']} / {row['cap']}", "", "— 待审版本 —",
                pretty(new_cap), "", "— 当前正式版本 —", pretty(old_cap)]
        self.detail.delete("1.0", "end")
        self.detail.insert("1.0", "\n".join(text))

    # ---------- 审批 ----------

    def approve(self):
        groups = {}
        for iid in self.checked:
            row = self.rows.get(iid)
            if row and row["change"] != "删除":
                groups.setdefault(row["app"], []).append(row["cap"])
        if not groups:
            messagebox.showinfo("提示", "没有勾选任何可合入的能力（删除项不会被合并）")
            return
        if not messagebox.askyesno("确认核准", "将核准以下插件的能力变更：\n" +
                                   "\n".join(f"{k}: {len(v)} 项" for k, v in groups.items())):
            return

        def work():
            out = []
            for app_id, caps in groups.items():
                plugin = self.app.hub.registry.get(app_id)
                if plugin is None:
                    out.append(f"{app_id}: 插件已不存在")
                    continue
                try:
                    merged = plugin.approve(caps)
                    out.append(f"{app_id}: 已核准 {len(caps)} 项，说明书 "
                               f"v{merged.get('spec_version')}，可执行 "
                               f"{len(plugin.capabilities())} 个")
                except Exception as e:  # noqa: BLE001
                    out.append(f"{app_id}: 核准失败 - {e}")
            return out

        def done(lines):
            for line in lines:
                self.app.log(line)
            self.refresh()
            self.app.tab_apps.refresh()

        self.app.submit(work, done)

    def reject(self):
        apps = {self.rows[iid]["app"] for iid in
                (self.tree.selection() or list(self.rows.keys())) if iid in self.rows}
        if not apps:
            messagebox.showinfo("提示", "没有待审说明书")
            return
        reason = simpledialog.askstring("驳回", f"驳回 {', '.join(sorted(apps))} 的待审版本，原因：",
                                        parent=self)
        if reason is None:
            return

        def work():
            out = []
            for app_id in apps:
                plugin = self.app.hub.registry.get(app_id)
                if plugin and plugin.reject_pending(reason):
                    out.append(f"{app_id}: 已驳回")
                else:
                    out.append(f"{app_id}: 没有待审说明书")
            return out

        def done(lines):
            for line in lines:
                self.app.log(line)
            self.refresh()

        self.app.submit(work, done)


class AITab(ttk.Frame):
    """多 API 并行协作"""

    def __init__(self, master, app: PersonalAIGui):
        super().__init__(master, padding=10)
        self.app = app
        self.running = False
        self.editing_original = ""
        self.result_rows = {}

        ttk.Label(self, text="AI 协作", font=UI_FONT_BOLD).pack(anchor="w")
        ttk.Label(self,
                  text="给每个 API 一句「它负责什么」，填一份共同输入，并行执行。"
                       "密钥仅保存在本地 personalAi/data/ai_providers.json（已加入 .gitignore）。",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 8))

        pane = ttk.Panedwindow(self, orient="vertical")
        pane.pack(fill="both", expand=True)

        top = ttk.Frame(pane)
        pane.add(top, weight=3)
        top.columnconfigure(0, weight=3)
        top.columnconfigure(1, weight=2)

        left = ttk.Frame(top)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        cols = ("name", "protocol", "model", "key", "task")
        self.tree = ttk.Treeview(left, columns=cols, show="headings", height=7,
                                 selectmode="extended")
        for col, text, width in (("name", "名称", 130), ("protocol", "协议", 130),
                                 ("model", "模型", 150), ("key", "密钥", 70),
                                 ("task", "任务", 280)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        ttk.Label(left, text="选中一行编辑；Ctrl/Shift 可多选后并行执行",
                  style="Muted.TLabel").pack(anchor="w", pady=(4, 0))
        ttk.Label(left, text="「自定义」可接入任意 OpenAI 兼容 / Anthropic 协议服务",
                  style="Muted.TLabel").pack(anchor="w")

        right = ttk.LabelFrame(top, text="服务商配置（名称 + 协议 + 地址 + 模型 + Key）",
                               padding=8)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(1, weight=1)

        self.name_entry = self._field(right, 0, "名称")
        self.preset_combo = ttk.Combobox(right, values=list(VENDOR_PRESETS.keys()),
                                         state="readonly", width=16)
        self.preset_combo.grid(row=0, column=3, sticky="w", pady=3)
        self.preset_combo.bind("<<ComboboxSelected>>", self._on_preset_change)
        ttk.Label(right, text="接口预设").grid(row=0, column=2, sticky="e", padx=(8, 4))

        ttk.Label(right, text="协议").grid(row=1, column=0, sticky="e", padx=(0, 6), pady=3)
        self.protocol_combo = ttk.Combobox(right, values=list(PROTOCOL_LABELS.values()),
                                           state="readonly", width=16)
        self.protocol_combo.grid(row=1, column=1, sticky="w", pady=3)
        self.protocol_combo.set(PROTOCOL_LABELS["openai"])
        ttk.Label(right, text="自定义接口按服务商文档选择请求协议",
                  style="Muted.TLabel").grid(row=1, column=2, columnspan=2,
                                             sticky="w", padx=(8, 0))

        self.base_entry = self._field(right, 2, "Base URL")
        self.model_entry = self._field(right, 3, "模型")
        self.key_entry = self._field(right, 4, "API Key", show="*")
        self.show_key = tk.BooleanVar(value=False)
        ttk.Checkbutton(right, text="显示", variable=self.show_key,
                        command=self._toggle_key).grid(row=4, column=2, sticky="w")

        ttk.Label(right, text="任务").grid(row=5, column=0, sticky="ne", pady=3)
        self.task_box = tk.Text(right, height=3, font=UI_FONT, wrap="word")
        self.task_box.grid(row=5, column=1, columnspan=3, sticky="nsew", pady=3)
        self.enabled_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(right, text="参与执行", variable=self.enabled_var).grid(
            row=6, column=1, sticky="w")
        right.rowconfigure(5, weight=1)

        btns = ttk.Frame(right)
        btns.grid(row=7, column=0, columnspan=4, sticky="ew", pady=(8, 0))
        ttk.Button(btns, text="新增", command=self.new_provider).pack(side="left")
        ttk.Button(btns, text="保存配置", style="Accent.TButton",
                   command=self.save_provider).pack(side="left", padx=6)
        ttk.Button(btns, text="删除", command=self.delete_provider).pack(side="right")

        bottom = ttk.Frame(pane)
        pane.add(bottom, weight=3)
        bottom.columnconfigure(0, weight=1)
        bottom.columnconfigure(1, weight=2)

        input_card = ttk.LabelFrame(bottom, text="共同输入（资料 / 需求 / 原文）", padding=8)
        input_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        input_card.rowconfigure(0, weight=1)
        input_card.columnconfigure(0, weight=1)
        self.input_box = tk.Text(input_card, height=8, font=UI_FONT, wrap="word")
        self.input_box.grid(row=0, column=0, sticky="nsew")

        run_row = ttk.Frame(input_card)
        run_row.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        self.run_btn = ttk.Button(run_row, text="并行执行选中", style="Accent.TButton",
                                  command=self.run_parallel)
        self.run_btn.pack(side="left")
        ttk.Button(run_row, text="全选服务商", command=self._select_all).pack(side="left", padx=6)

        self.key_state = tk.StringVar(value="")
        ttk.Label(input_card, textvariable=self.key_state, style="Muted.TLabel",
                  wraplength=430, justify="left").grid(row=2, column=0, sticky="w", pady=(6, 0))

        out_card = ttk.LabelFrame(bottom, text="结果", padding=8)
        out_card.grid(row=0, column=1, sticky="nsew")

        status_cols = ("provider", "state", "elapsed")
        self.result_tree = ttk.Treeview(out_card, columns=status_cols, show="headings",
                                        height=4)
        for col, text, width in (("provider", "服务商", 150), ("state", "状态", 110),
                                 ("elapsed", "耗时", 80)):
            self.result_tree.heading(col, text=text)
            self.result_tree.column(col, width=width, anchor="w")
        self.result_tree.pack(fill="x")
        self.output = tk.Text(out_card, height=10, font=MONO_FONT, wrap="word")
        self.output.pack(fill="both", expand=True, pady=(6, 0))

        self.refresh()

    def _field(self, parent, row: int, label: str, show: str = "") -> ttk.Entry:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="e", padx=(0, 6), pady=3)
        entry = ttk.Entry(parent, show=show)
        entry.grid(row=row, column=1, sticky="ew", pady=3)
        return entry

    def _toggle_key(self):
        self.key_entry.configure(show="" if self.show_key.get() else "*")

    # ---------- 配置 ----------

    def refresh(self):
        providers = self.app.ai_hub.providers()
        self.tree.delete(*self.tree.get_children())
        for p in providers:
            protocol = provider_protocol(p)
            self.tree.insert("", "end", iid=p["name"], values=(
                p.get("name", ""), PROTOCOL_LABELS.get(protocol, protocol),
                p.get("model", ""), "已配置" if has_key(p) else "缺失",
                (p.get("task") or "").replace("\n", " ")[:60]))
        if providers and not self.tree.selection():
            self.tree.selection_set(providers[0]["name"])

        enabled = [p for p in providers if p.get("enabled", True)]
        ready = [p for p in enabled if has_key(p)]
        missing = [p.get("name", "") for p in enabled if not has_key(p)]
        if enabled:
            text = f"参与执行 {len(enabled)} 个，已配置密钥 {len(ready)} 个"
            if missing:
                text += "；缺少密钥: " + "、".join(missing)
            self.key_state.set(text)
        else:
            self.key_state.set("还没有启用任何服务商：填好右侧配置后勾选「参与执行」并保存")
        if hasattr(self, "run_btn"):
            self.run_btn.configure(state="normal" if ready and not self.running else "disabled")
        if not ready and not self.output.get("1.0", "end").strip():
            self.output.insert(
                "1.0",
                "当前没有可用的服务商密钥，无法发起调用。\n"
                "在右侧填写 API Key 后点「保存配置」，密钥只保存在本机 "
                "personalAi/data/ai_providers.json，不进版本库。")

    def _select_all(self):
        self.tree.selection_set(self.tree.get_children())

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        provider = self.app.ai_hub.get(sel[0])
        if not provider:
            return
        self.editing_original = provider.get("name", "")
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, provider.get("name", ""))
        vendor = provider.get("vendor") or "custom"
        self.preset_combo.set(vendor if vendor in VENDOR_PRESETS else "custom")
        protocol = provider_protocol(provider)
        self.protocol_combo.set(PROTOCOL_LABELS.get(protocol, PROTOCOL_LABELS["openai"]))
        self.base_entry.delete(0, "end")
        self.base_entry.insert(0, provider.get("base_url", ""))
        self.model_entry.delete(0, "end")
        self.model_entry.insert(0, provider.get("model", ""))
        self.key_entry.delete(0, "end")
        self.key_entry.insert(0, provider.get("api_key", ""))
        self.task_box.delete("1.0", "end")
        self.task_box.insert("1.0", provider.get("task", ""))
        self.enabled_var.set(bool(provider.get("enabled", True)))

    def _on_preset_change(self, _event=None):
        """选择预设只做快速填充：地址/模型为空或仍等于旧预设时才替换"""
        preset = VENDOR_PRESETS.get(self.preset_combo.get()) or VENDOR_PRESETS["custom"]
        base = self.base_entry.get().strip()
        model = self.model_entry.get().strip()
        current_provider = ((self.app.ai_hub.get(self.editing_original) or {})
                            if self.editing_original else {})
        old = VENDOR_PRESETS.get(current_provider.get("vendor") or "") or {}
        if not base or base == old.get("base_url"):
            self.base_entry.delete(0, "end")
            self.base_entry.insert(0, preset["base_url"])
        if not model or model == old.get("model"):
            self.model_entry.delete(0, "end")
            self.model_entry.insert(0, preset["model"])
        self.protocol_combo.set(PROTOCOL_LABELS.get(preset["protocol"],
                                                    PROTOCOL_LABELS["openai"]))

    def new_provider(self):
        self.editing_original = ""
        self.tree.selection_remove(*self.tree.selection())
        for entry in (self.name_entry, self.base_entry, self.model_entry, self.key_entry):
            entry.delete(0, "end")
        self.preset_combo.set("custom")
        self.protocol_combo.set(PROTOCOL_LABELS["openai"])
        self.task_box.delete("1.0", "end")
        self.enabled_var.set(True)
        self.name_entry.focus_set()
        self.app.log("新增服务商：填名称、协议、Base URL、模型、Key 后点「保存配置」")

    def save_provider(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("校验失败", "服务商名称不能为空")
            return
        vendor = self.preset_combo.get() or "custom"
        preset = VENDOR_PRESETS.get(vendor) or VENDOR_PRESETS["custom"]
        base_url = self.base_entry.get().strip() or preset["base_url"]
        model = self.model_entry.get().strip() or preset["model"]
        if not base_url:
            messagebox.showerror("校验失败",
                                 "Base URL 不能为空。自定义接口请填写服务商提供的接口地址，"
                                 "例如 https://api.example.com/v1")
            return
        if not model:
            messagebox.showerror("校验失败", "模型不能为空，请填写服务商文档里的模型名")
            return
        protocol = PROTOCOL_BY_LABEL.get(self.protocol_combo.get(), preset["protocol"])
        provider = make_provider(
            name, vendor,
            api_key=self.key_entry.get().strip(),
            base_url=base_url,
            model=model,
            task=self.task_box.get("1.0", "end").strip(),
            enabled=self.enabled_var.get(),
            protocol=protocol)
        if self.editing_original and self.editing_original != name:
            self.app.ai_hub.remove(self.editing_original)
        self.app.ai_hub.upsert(provider)
        self.editing_original = name
        self.refresh()
        self.tree.selection_set(name)
        self.app.log(f"服务商 {name} 已保存（{PROTOCOL_LABELS.get(protocol)} · {model}）")

    def delete_provider(self):
        sel = self.tree.selection()
        if not sel:
            return
        if not messagebox.askyesno("确认", f"删除服务商 {', '.join(sel)}？"):
            return
        for name in sel:
            self.app.ai_hub.remove(name)
        self.editing_original = ""
        self.refresh()
        self.app.log("已删除选中的服务商")

    # ---------- 并行执行 ----------

    def run_parallel(self):
        if self.running:
            messagebox.showinfo("提示", "上一轮还在执行，请稍等")
            return
        names = list(self.tree.selection())
        if not names:
            messagebox.showinfo("提示", "先在列表里选中要执行的服务商（可多选）")
            return
        text = self.input_box.get("1.0", "end").strip()
        if not text:
            messagebox.showinfo("提示", "请填写共同输入（资料/需求/原文）")
            return
        missing = [n for n in names
                   if not has_key(self.app.ai_hub.get(n) or {})]
        if missing:
            messagebox.showerror("密钥缺失", "以下服务商没有配置 API Key：\n" +
                                 "\n".join(missing))
            return

        self.running = True
        self.run_btn.configure(state="disabled")
        self.output.delete("1.0", "end")
        self.result_tree.delete(*self.result_tree.get_children())
        self.result_rows = {}
        for name in names:
            iid = self.result_tree.insert("", "end", values=(name, "等待中", "-"))
            self.result_rows[name] = iid
        self.app.log(f"并行执行 {len(names)} 个服务商...")

        self.app.ai_hub.run_async(
            names, text,
            on_result=lambda result: self.app.post(self._on_result, result),
            on_done=lambda store: self.app.post(self._on_done, store))

    def _on_result(self, result):
        name = result.get("provider")
        iid = self.result_rows.get(name)
        state = "完成" if result.get("success") else "失败"
        if iid:
            self.result_tree.item(iid, values=(
                name, state, f"{result.get('elapsed', '-')}s"))
        header = f"══ {name} · {state} · {result.get('elapsed', '-')}s ══\n"
        body = result.get("result") if result.get("success") else f"[错误] {result.get('error')}"
        self.output.insert("end", header + (body or "") + "\n\n")
        self.output.see("end")
        if not result.get("success"):
            self.app.log(f"{name} 调用失败: {result.get('error')}")

    def _on_done(self, store):
        self.running = False
        self.run_btn.configure(state="normal")
        ok = sum(1 for r in store.values() if r.get("success"))
        self.app.log(f"并行执行完成: 成功 {ok}/{len(store)}")


class StepListEditor(ttk.Frame):
    """可复用的步骤表格：增删改、上下移、JSON 批量"""

    def __init__(self, master, steps=None, height: int = 8):
        super().__init__(master)
        self.steps: list = json.loads(json.dumps(steps or []))
        cols = ("no", "action", "selector", "extra")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=height)
        for col, text, width in (("no", "#", 36), ("action", "动作", 110),
                                 ("selector", "控件选择器", 300), ("extra", "附加", 130)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _e: self.edit_step())

        btns = ttk.Frame(self)
        btns.pack(fill="x", pady=(4, 0))
        ttk.Button(btns, text="添加", command=self.add_step).pack(side="left")
        ttk.Button(btns, text="编辑", command=self.edit_step).pack(side="left", padx=4)
        ttk.Button(btns, text="删除", command=self.del_step).pack(side="left")
        ttk.Button(btns, text="上移", command=lambda: self.move_step(-1)).pack(
            side="left", padx=4)
        ttk.Button(btns, text="下移", command=lambda: self.move_step(1)).pack(side="left")
        ttk.Button(btns, text="JSON 批量", command=self.edit_json).pack(side="right")

        self._render()

    def get_steps(self) -> list:
        return json.loads(json.dumps(self.steps))

    def set_steps(self, steps):
        self.steps = json.loads(json.dumps(steps or []))
        self._render()

    def _render(self, select: int = -1):
        self.tree.delete(*self.tree.get_children())
        for i, step in enumerate(self.steps):
            selector = step.get("selector") or {}
            sel_text = ", ".join(
                f"{k}={v}" for k, v in selector.items()
                if not isinstance(v, (dict, list)))
            extra = []
            if step.get("params"):
                extra.append("有参数")
            if step.get("wait_after"):
                extra.append(f"等待 {step['wait_after']}s")
            iid = self.tree.insert("", "end", values=(
                i + 1, step.get("action", ""), sel_text[:70], " · ".join(extra)))
            if i == select:
                self.tree.selection_set(iid)
                self.tree.see(iid)

    def _selected(self) -> int:
        sel = self.tree.selection()
        return self.tree.index(sel[0]) if sel else -1

    def add_step(self):
        def applied(step):
            self.steps.append(step)
            self._render(len(self.steps) - 1)

        StepDialog(self, None, applied)

    def edit_step(self):
        index = self._selected()
        if index < 0:
            messagebox.showinfo("提示", "先选中一个步骤", parent=self)
            return

        def applied(step):
            self.steps[index] = step
            self._render(index)

        StepDialog(self, self.steps[index], applied)

    def del_step(self):
        index = self._selected()
        if index < 0:
            return
        self.steps.pop(index)
        self._render(min(index, len(self.steps) - 1))

    def move_step(self, offset: int):
        index = self._selected()
        target = index + offset
        if index < 0 or not (0 <= target < len(self.steps)):
            return
        self.steps[index], self.steps[target] = self.steps[target], self.steps[index]
        self._render(target)

    def edit_json(self):
        def applied(steps):
            self.set_steps(steps)

        _StepsJsonDialog(self, self.steps, applied)


class CapabilityDialog(tk.Toplevel):
    """单条能力编辑：新增或修改某一条能力，统一写入待审说明书"""

    def __init__(self, master, app: PersonalAIGui, plugin, preselect: str = "",
                 initial=None, ai_note: str = ""):
        super().__init__(master)
        self.app = app
        self.plugin = plugin
        self.original_name = ""
        self._extra: Dict[str, Any] = {}

        self.title(f"单条能力编辑 — {plugin.name}（{plugin.app_id}）")
        self.geometry("940x780")
        self.minsize(840, 660)
        self.transient(master.winfo_toplevel())
        self.grab_set()

        head = ttk.Frame(self, padding=(12, 10, 12, 0))
        head.pack(fill="x")
        ttk.Label(head, text=f"插件：{plugin.name}（{plugin.app_id}）",
                  font=UI_FONT_BOLD).pack(side="left")
        ttk.Label(head, text="只改这一条能力，其余能力不受影响",
                  style="Muted.TLabel").pack(side="left", padx=(12, 0))

        picker = ttk.Frame(self, padding=(12, 8, 12, 0))
        picker.pack(fill="x")
        ttk.Label(picker, text="编辑已有能力").pack(side="left")
        self.cap_var = tk.StringVar()
        self.cap_combo = ttk.Combobox(picker, textvariable=self.cap_var, width=34,
                                      state="readonly")
        self.cap_combo.pack(side="left", padx=6)
        self.cap_combo.bind("<<ComboboxSelected>>",
                            lambda _e: self.load_capability(self.cap_var.get()))
        ttk.Button(picker, text="新建能力", command=self.new_capability).pack(side="left")
        ttk.Label(picker, text="（选择已有能力即可修改；要换能力名请点「新建能力」）",
                  style="Muted.TLabel").pack(side="left", padx=10)

        if ai_note:
            ttk.Label(self, text=ai_note, foreground="#1d4ed8", wraplength=880,
                      justify="left", padding=(12, 8, 12, 0)).pack(fill="x")

        form = ttk.Frame(self, padding=(12, 8, 12, 0))
        form.pack(fill="x")
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        self.name_entry = self._row_entry(form, 0, "能力名", 0)
        self.title_entry = self._row_entry(form, 0, "标题", 2)
        self.keywords_entry = self._row_entry(form, 1, "关键词", 0)
        ttk.Label(form, text="当前状态").grid(row=1, column=2, sticky="e", padx=(12, 6))
        self.status_label = ttk.Label(form, text="—", style="Muted.TLabel")
        self.status_label.grid(row=1, column=3, sticky="w")

        ttk.Label(form, text="用途说明").grid(row=2, column=0, sticky="ne", pady=4)
        self.desc_box = tk.Text(form, height=3, font=UI_FONT, wrap="word")
        self.desc_box.grid(row=2, column=1, columnspan=3, sticky="ew", pady=4)
        ttk.Label(form, text="关键词用逗号分隔；用途说明会用于语义匹配",
                  style="Muted.TLabel").grid(row=3, column=1, columnspan=3, sticky="w")

        lower = ttk.Frame(self, padding=(12, 8, 12, 0))
        lower.pack(fill="both", expand=True)
        lower.columnconfigure(0, weight=1)
        lower.columnconfigure(1, weight=2)
        lower.rowconfigure(1, weight=1)

        ttk.Label(lower, text="参数定义（JSON：参数名 -> {required, description}）").grid(
            row=0, column=0, sticky="w")
        self.params_box = tk.Text(lower, height=8, font=MONO_FONT, wrap="none")
        self.params_box.grid(row=1, column=0, sticky="nsew", padx=(0, 10))

        ttk.Label(lower, text="步骤（按顺序执行，双击编辑）").grid(row=0, column=1, sticky="w")
        self.steps_editor = StepListEditor(lower)
        self.steps_editor.grid(row=1, column=1, sticky="nsew")

        actions = ttk.Frame(self, padding=(12, 8, 12, 12))
        actions.pack(fill="x")
        ttk.Label(actions, text="保存为待审 = 写入 spec.pending.json，核准后才生效",
                  style="Muted.TLabel").pack(side="left")
        ttk.Button(actions, text="关闭", command=self.destroy).pack(side="right")
        ttk.Button(actions, text="保存为待审", style="Accent.TButton",
                   command=self.save_pending).pack(side="right")

        self.refresh_cap_list()
        if initial:
            name, cap = initial
            self._fill(name, cap, "draft（AI 生成，待核对）")
        elif preselect:
            self.load_capability(preselect)
        else:
            self.clear_form()

    @staticmethod
    def _row_entry(parent, row: int, label: str, col: int) -> ttk.Entry:
        ttk.Label(parent, text=label).grid(row=row, column=col, sticky="e",
                                           padx=(0, 6), pady=4)
        entry = ttk.Entry(parent)
        entry.grid(row=row, column=col + 1, sticky="ew", pady=4,
                   padx=(0, 12 if col == 0 else 0))
        return entry

    # ---------- 数据 ----------

    def _cap_sources(self) -> Dict[str, tuple]:
        caps: Dict[str, tuple] = {}
        for name, cap in (self.plugin.capabilities(include_unapproved=True) or {}).items():
            caps[name] = ("正式", cap)
        pending = self.plugin.load_pending() or {}
        for name, cap in (pending.get("capabilities") or {}).items():
            caps[name] = ("待审", cap)
        return caps

    def refresh_cap_list(self):
        self.cap_combo.configure(values=sorted(self._cap_sources().keys()))

    def clear_form(self):
        self.original_name = ""
        self._extra = {}
        self.name_entry.configure(state="normal")
        for entry in (self.name_entry, self.title_entry, self.keywords_entry):
            entry.delete(0, "end")
        self.status_label.configure(text="—")
        for box in (self.desc_box, self.params_box):
            box.delete("1.0", "end")
        self.params_box.insert("1.0", "{}")
        self.steps_editor.set_steps([])
        self.cap_var.set("")

    def new_capability(self):
        self.clear_form()
        self.name_entry.focus_set()

    def load_capability(self, name: str):
        name = (name or "").strip()
        source = self._cap_sources().get(name)
        if not name:
            return
        if not source:
            self.clear_form()
            self.name_entry.insert(0, name)
            return
        origin, cap = source
        status = f"{cap.get('status') or 'draft'}（{origin}）"
        self._fill(name, cap, status)

    def _fill(self, name: str, cap: Dict[str, Any], status_text: str):
        self.clear_form()
        self.original_name = name
        self._extra = {k: v for k, v in cap.items()
                       if k not in ("title", "description", "keywords",
                                     "status", "params", "steps")}
        self.name_entry.insert(0, name)
        self.title_entry.insert(0, cap.get("title", ""))
        self.keywords_entry.insert(0, ", ".join(cap.get("keywords") or []))
        self.status_label.configure(text=status_text)
        self.desc_box.insert("1.0", cap.get("description", ""))
        self.params_box.delete("1.0", "end")
        self.params_box.insert("1.0", pretty(cap.get("params") or {}))
        self.steps_editor.set_steps(cap.get("steps") or [])
        self.cap_var.set(name)
        # 待审合并只增不删，已有能力改名会留下旧键，这里锁定名称
        self.name_entry.configure(
            state="readonly" if name in self._cap_sources() else "normal")

    # ---------- 保存 ----------

    def _build_capability(self):
        name = self.name_entry.get().strip()
        if not name:
            raise ValueError("能力名不能为空")
        if any(ch in name for ch in ' /\\:*?"<>|'):
            raise ValueError('能力名不能包含空格或 / \\ : * ? " < > |')
        params = json_or_empty(self.params_box.get("1.0", "end"), "参数定义")
        if not isinstance(params, dict):
            raise ValueError("参数定义必须是 JSON 对象")
        steps = self.steps_editor.get_steps()
        if not steps:
            raise ValueError("至少需要一个步骤，点「添加」")
        for i, step in enumerate(steps):
            if not isinstance(step, dict) or not step.get("action"):
                raise ValueError(f"第 {i + 1} 步缺少 action")
        keywords = [k.strip() for k in
                    self.keywords_entry.get().replace("，", ",").split(",") if k.strip()]
        cap = dict(self._extra)
        cap.update({
            "title": self.title_entry.get().strip() or name,
            "description": self.desc_box.get("1.0", "end").strip(),
            "keywords": keywords,
            "params": params,
            "steps": steps,
        })
        return name, cap

    def _refresh_app(self):
        app_id = self.plugin.app_id
        self.app.hub.registry.reload()
        self.plugin = self.app.hub.registry.get(app_id) or self.plugin
        self.app.tab_apps.refresh()
        tree = self.app.tab_apps.app_tree
        for iid, pid in self.app.tab_apps.plugin_ids.items():
            if pid == app_id:
                tree.selection_set(iid)
                tree.see(iid)
                self.app.tab_apps._on_plugin_select()
                break
        self.app.tab_spec.refresh_plugins()
        self.app.tab_pending.refresh()
        self.app.update_pending_badge()
        self.plugin = self.app.hub.registry.get(app_id) or self.plugin

    def save_pending(self):
        try:
            name, cap = self._build_capability()
        except ValueError as e:
            messagebox.showerror("校验失败", str(e), parent=self)
            return

        cap["status"] = "draft"
        plugin = self.plugin
        pending = plugin.load_pending() or json.loads(json.dumps(plugin.spec))
        pending.setdefault("capabilities", {})
        if self.original_name and self.original_name != name:
            pending["capabilities"].pop(self.original_name, None)
        pending["capabilities"][name] = cap
        pending["app_id"] = plugin.app_id
        pending["app_name"] = plugin.name
        pending["updated_by"] = "human"

        errors = spec_mod.validate(pending)
        if errors:
            messagebox.showerror("说明书校验失败", "\n".join(errors[:8]), parent=self)
            return
        plugin.save_pending(pending)
        self.original_name = name
        self._extra = {}
        self.cap_var.set(name)
        self.status_label.configure(text="draft（已提交待审）")
        self.name_entry.configure(state="readonly")
        self.refresh_cap_list()
        self._refresh_app()
        self.app.log(f"{plugin.app_id}: 能力「{name}」已写入待审说明书，"
                     f"待「待审审批」页核准")
        messagebox.showinfo(
            "已提交待审",
            f"能力「{name}」已写入待审版本，当前还不会生效。\n\n"
            "请切到「待审审批」页勾选这次改动后点「核准」。",
            parent=self)


class AIGenerateDialog(tk.Toplevel):
    """用自然语言描述，让 AI 生成一条能力并进入待审流程"""

    def __init__(self, master, app: PersonalAIGui, plugin):
        super().__init__(master)
        self.app = app
        self.plugin = plugin
        self.busy = False

        self.title(f"AI 生成能力 — {plugin.name}（{plugin.app_id}）")
        self.geometry("760x600")
        self.minsize(680, 520)
        self.transient(master.winfo_toplevel())
        self.grab_set()

        frame = ttk.Frame(self, padding=12)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="用一句自然语言描述要补进说明书的能力",
                  font=UI_FONT_BOLD).pack(anchor="w")
        ttk.Label(frame, text="例如：「点一下菜单里的保存」「把窗口最大化」"
                             "「在编辑区输入一段文字」",
                  style="Muted.TLabel").pack(anchor="w", pady=(2, 8))

        row = ttk.Frame(frame)
        row.pack(fill="x")
        ttk.Label(row, text="AI 服务商").pack(side="left")
        self.provider_var = tk.StringVar()
        self.provider_combo = ttk.Combobox(row, textvariable=self.provider_var,
                                           state="readonly", width=28)
        self.provider_combo.pack(side="left", padx=6)
        ttk.Button(row, text="刷新", command=self._reload_providers).pack(side="left")
        ttk.Label(row, text="（在「AI 协作」页配置 Key）",
                  style="Muted.TLabel").pack(side="left", padx=8)

        ttk.Label(frame, text="自然语言描述").pack(anchor="w", pady=(10, 2))
        self.instruction_box = tk.Text(frame, height=4, font=UI_FONT, wrap="word")
        self.instruction_box.pack(fill="x")

        self.note_var = tk.StringVar()
        ttk.Label(frame, textvariable=self.note_var, style="Muted.TLabel",
                  wraplength=710, justify="left").pack(anchor="w", pady=(6, 0))

        self.status = tk.Text(frame, height=12, font=MONO_FONT, wrap="word")
        self.status.pack(fill="both", expand=True, pady=(8, 0))
        self.status.configure(state="disabled")

        btns = ttk.Frame(frame)
        btns.pack(fill="x", pady=(10, 0))
        self.gen_btn = ttk.Button(btns, text="生成并预览", style="Accent.TButton",
                                  command=self.start)
        self.gen_btn.pack(side="left")
        ttk.Button(btns, text="关闭", command=self.destroy).pack(side="right")

        self._reload_providers()
        if not self.provider_combo["values"]:
            self._set_status("还没有配置 API Key 的服务商。\n"
                             "请先到「AI 协作」页填写 Key 并保存配置，再回来生成。")

    def _reload_providers(self):
        names = [p.get("name", "") for p in self.app.ai_hub.providers()
                 if p.get("enabled", True) and has_key(p)]
        self.provider_combo.configure(values=names)
        if names and self.provider_var.get() not in names:
            self.provider_var.set(names[0])
        if hasattr(self, "gen_btn"):
            self.gen_btn.configure(state="normal" if names and not self.busy else "disabled")
        self.note_var.set("生成会读取当前窗口的可交互控件作为依据；窗口未打开时"
                          "只能依据已有能力推断，建议先启动软件。")

    def _set_status(self, text: str):
        self.status.configure(state="normal")
        self.status.delete("1.0", "end")
        self.status.insert("1.0", text)
        self.status.configure(state="disabled")

    def start(self):
        if self.busy:
            return
        provider = self.app.ai_hub.get(self.provider_var.get())
        if not provider or not has_key(provider):
            messagebox.showerror("缺少密钥", "所选服务商没有配置 API Key", parent=self)
            return
        instruction = self.instruction_box.get("1.0", "end").strip()
        if not instruction:
            messagebox.showinfo("提示", "先写一句自然语言描述，例如「点一下菜单里的保存」",
                                parent=self)
            return

        self.busy = True
        self.gen_btn.configure(state="disabled")
        self._set_status("正在扫描当前窗口控件并请求 AI 生成，请稍候…")
        self.app.log(f"AI 生成能力: {self.plugin.app_id} / {instruction[:40]}")

        def work():
            return aigen.generate(
                self.plugin, instruction,
                caller=lambda prompt: call_provider(provider, prompt, timeout=150),
                runtime=self.app.hub.runtime)

        self.app.submit(work, lambda result: self._done(result, instruction),
                        self._failed)

    def _done(self, result, instruction: str):
        self.busy = False
        self.gen_btn.configure(state="normal")
        name = result["name"]
        cap = result["capability"]
        context = result.get("context") or {}
        scan_note = context.get("scan_note") or ""
        self.app.log(f"AI 已生成能力「{name}」：{scan_note}")
        self.destroy()
        CapabilityDialog(
            self.master, self.app, self.plugin,
            initial=(name, cap),
            ai_note=f"AI 根据「{instruction}」生成（{scan_note}）。"
                    f"请核对控件选择器和步骤后再保存为待审。")

    def _failed(self, err):
        self.busy = False
        self.gen_btn.configure(state="normal")
        self._set_status(f"生成失败：\n{err}")
        self.app.log(f"AI 生成能力失败: {err}")


class StepDialog(tk.Toplevel):
    """单个步骤编辑：动作 + 控件选择器 + 参数 + 等待"""

    def __init__(self, master, step, on_ok):
        super().__init__(master)
        self.on_ok = on_ok
        step = step or {}
        self.title("编辑步骤" if step else "添加步骤")
        self.geometry("600x500")
        self.transient(master.winfo_toplevel())
        self.grab_set()

        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(3, weight=1)
        frame.rowconfigure(5, weight=1)

        ttk.Label(frame, text="动作").grid(row=0, column=0, sticky="e", padx=(0, 8), pady=4)
        self.action_var = tk.StringVar(value=step.get("action", "click"))
        ttk.Combobox(frame, textvariable=self.action_var, values=UIA_ACTIONS).grid(
            row=0, column=1, columnspan=2, sticky="ew", pady=4)

        ttk.Label(frame, text="wait_after").grid(row=1, column=0, sticky="e", padx=(0, 8))
        self.wait_var = tk.StringVar(value=str(step.get("wait_after") or ""))
        ttk.Entry(frame, textvariable=self.wait_var, width=10).grid(
            row=1, column=1, sticky="w", pady=4)
        ttk.Label(frame, text="秒，可选", style="TLabel").grid(
            row=1, column=2, sticky="w", padx=(6, 0))

        ttk.Label(frame, text="控件选择器（JSON）").grid(
            row=2, column=0, columnspan=3, sticky="w", pady=(8, 2))
        self.selector_box = tk.Text(frame, height=5, font=MONO_FONT, wrap="none")
        self.selector_box.grid(row=3, column=0, columnspan=3, sticky="nsew")
        self.selector_box.insert("1.0", pretty(
            step.get("selector") or {"control_type": "ButtonControl", "name": ""}))

        ttk.Label(frame, text="步内参数（JSON，可用 {{参数名}} 占位）").grid(
            row=4, column=0, columnspan=3, sticky="w", pady=(8, 2))
        self.params_box = tk.Text(frame, height=4, font=MONO_FONT, wrap="none")
        self.params_box.grid(row=5, column=0, columnspan=3, sticky="nsew")
        self.params_box.insert("1.0", pretty(step.get("params") or {}))

        btns = ttk.Frame(frame)
        btns.grid(row=6, column=0, columnspan=3, sticky="e", pady=(10, 0))
        ttk.Button(btns, text="取消", command=self.destroy).pack(side="right")
        ttk.Button(btns, text="确定", style="Accent.TButton",
                   command=self._ok).pack(side="right", padx=8)

    def _ok(self):
        action = self.action_var.get().strip()
        if not action:
            messagebox.showerror("校验失败", "action 不能为空", parent=self)
            return
        try:
            selector = json_or_empty(self.selector_box.get("1.0", "end"), "选择器")
            params = json_or_empty(self.params_box.get("1.0", "end"), "参数")
        except ValueError as e:
            messagebox.showerror("JSON 错误", str(e), parent=self)
            return
        if not isinstance(selector, dict) or not isinstance(params, dict):
            messagebox.showerror("JSON 错误", "选择器和步内参数都必须是 JSON 对象", parent=self)
            return
        step: dict = {"action": action}
        if selector:
            step["selector"] = selector
        if params:
            step["params"] = params
        wait = self.wait_var.get().strip()
        if wait:
            try:
                step["wait_after"] = float(wait)
            except ValueError:
                messagebox.showerror("校验失败", "wait_after 必须是数字", parent=self)
                return
        self.on_ok(step)
        self.destroy()


class _StepsJsonDialog(tk.Toplevel):
    """整段步骤的 JSON 编辑（批量粘贴/核对用）"""

    def __init__(self, master, steps, on_ok):
        super().__init__(master)
        self.on_ok = on_ok
        self.title("步骤 JSON")
        self.geometry("620x520")
        self.transient(master.winfo_toplevel())
        self.grab_set()

        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)
        ttk.Label(frame, text="直接编辑步骤数组，确定后回填到表格").grid(
            row=0, column=0, sticky="w", pady=(0, 6))
        self.box = tk.Text(frame, font=MONO_FONT, wrap="none")
        self.box.grid(row=1, column=0, sticky="nsew")
        self.box.insert("1.0", pretty(steps))

        btns = ttk.Frame(frame)
        btns.grid(row=2, column=0, sticky="e", pady=(10, 0))
        ttk.Button(btns, text="取消", command=self.destroy).pack(side="right")
        ttk.Button(btns, text="确定", style="Accent.TButton",
                   command=self._ok).pack(side="right", padx=8)

    def _ok(self):
        try:
            steps = json.loads(self.box.get("1.0", "end") or "[]")
        except json.JSONDecodeError as e:
            messagebox.showerror("JSON 错误", str(e), parent=self)
            return
        if not isinstance(steps, list):
            messagebox.showerror("JSON 错误", "步骤必须是 JSON 数组", parent=self)
            return
        for i, step in enumerate(steps):
            if not isinstance(step, dict) or not step.get("action"):
                messagebox.showerror("校验失败", f"第 {i + 1} 步缺少 action", parent=self)
                return
        self.on_ok(steps)
        self.destroy()


class HelpTab(ttk.Frame):
    """使用说明"""

    def __init__(self, master, app: PersonalAIGui):
        super().__init__(master, padding=10)
        self.app = app
        text = tk.Text(self, font=UI_FONT, wrap="word", padx=12, pady=10)
        text.pack(fill="both", expand=True)
        text.insert("1.0", self._content())
        text.configure(state="disabled")

    def _content(self) -> str:
        return f"""一、这个窗口是干什么的

把「控制插件」和「编写说明书」从命令行搬到界面上，一共 4 个功能页：

  应用控制   看已装插件、看每个软件有哪些可执行能力，直接在界面里执行
  说明书编辑 用表单改某个能力的标题/用途/关键词/参数/步骤，不必手改 JSON
  待审审批   AI 扫描或优化出来的能力先落在这里，勾选核准后才允许执行
  AI 协作    配多个 API，填一份输入，让它们并行各做各的

二、推荐流程

  0. 应用控制页 -> 点「添加应用（拖入 exe）」，把软件 exe 或桌面快捷方式拖进窗口；
     程序会自动启动软件、定位窗口、扫描控件并生成待审说明书
  1. 打开目标软件窗口
  2. 应用控制页 -> 选中插件 -> 点「扫描界面」，控件清单进入待审
  3. 待审审批页 -> 双击「核准」列勾选 -> 点「核准勾选」
  4. 回应用控制页 -> 选中能力 -> 填参数 -> 执行
  5. 说明写得不准确时，用说明书编辑页改「保存为待审」，再审一次

  说明书编辑页的步骤是表格：可添加/删除/上移下移，双击某步编辑动作和控件选择器，
  「JSON 批量」用于整段粘贴或核对。执行时按表格顺序逐步跑，遇到失败即停。

  也可以在「应用控制」页右键插件列表，只补一条能力：
    · 添加 / 修改单条能力…  只编辑这一条，其余能力不受影响
    · 用 AI 生成一条能力…   用一句自然语言（如「点一下菜单里的保存」
      「把窗口最大化」），AI 结合当前窗口扫描到的控件生成，核对后保存
  这两项默认写入待审版本，仍需到「待审审批」页勾选核准后才可执行。

三、状态的硬规则

  draft     扫描自动生成，不允许执行
  pending   AI 优化后待审，不允许执行
  approved  人工核准通过，可执行
  rejected  被驳回，不允许执行

执行只认 approved，这是防止 AI 乱点界面的闸门。

四、AI 协作怎么配

  每个服务商 = 名称 + 协议 + Base URL + 模型 + API Key + 一句任务说明。
  「接口预设」只是帮你填好 Base URL 和模型（DeepSeek/OpenAI/Gemini/Claude/Kimi/
  智谱/通义/硅基流动/OpenRouter）；接其他服务时选「自定义」，
  填服务商给的 Base URL、模型名和 Key 即可，不需要改代码。
  协议选「OpenAI 兼容」或「Anthropic Messages」，按服务商文档选择。

  填好共同输入后，选中多个服务商点「并行执行选中」，谁先回来谁先显示。

  密钥只写到本地 personalAi/data/ai_providers.json，该文件已被 .gitignore 忽略。

五、命令行入口（功能等价）

  python personalAi/main.py --gui      启动本窗口
  python personalAi/main.py            原来的命令行模式

{self.app.hub.HELP}
"""


def _show_text_window(parent, title: str, content: str):
    win = tk.Toplevel(parent)
    win.title(title)
    win.geometry("820x620")
    text = tk.Text(win, font=MONO_FONT, wrap="word", padx=10, pady=8)
    text.pack(fill="both", expand=True)
    text.insert("1.0", content)
    text.configure(state="disabled")
    ttk.Button(win, text="关闭", command=win.destroy).pack(pady=6)


def launch():
    app = PersonalAIGui()
    app.mainloop()


if __name__ == "__main__":
    launch()
