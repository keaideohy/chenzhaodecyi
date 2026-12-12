# -*- coding: utf-8 -*-
"""
AI 能力生成

把「点一下菜单里的保存」「把窗口最大化」这类自然语言，结合当前窗口
扫描到的控件，生成说明书里的一条能力（capability）。

生成结果不直接生效：GUI 会先把内容填进单条能力编辑框供人工核对，
保存时写入 spec.pending.json，仍需「待审审批」核准后才可执行。
"""
import json
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

from .probe import slug

WINDOW_ACTIONS = ("activate", "focus", "minimize", "maximize", "restore", "close")
CONTROL_ACTIONS = ("click", "double_click", "right_click", "set_value", "get_value",
                   "get_text", "toggle", "select", "expand", "collapse", "hotkey",
                   "type", "send_keys", "wait", "exists")
ALLOWED_ACTIONS = WINDOW_ACTIONS + CONTROL_ACTIONS
SELECTOR_KEYS = ("automation_id", "name", "name_regex", "control_type",
                 "class_name", "path", "index")

MAX_CONTROLS = 80
MAX_EXISTING = 60


class AIGenerationError(ValueError):
    """AI 输出无法转成能力定义；保留原始输出方便排查"""

    def __init__(self, message: str, raw: str = ""):
        super().__init__(message)
        self.raw = raw


# ---------- 上下文 ----------

def _path_text(item: Dict[str, Any]) -> str:
    parts = []
    for step in item.get("path") or []:
        label = step.get("name") or step.get("automation_id") or step.get("control_type", "")
        if label:
            parts.append(str(label))
    return " > ".join(parts)


def _scan_controls(plugin, runtime, limit: int) -> Tuple[List[Dict[str, Any]], str]:
    """尝试扫描当前窗口控件；窗口没打开时返回空清单和原因"""
    if runtime is None:
        return [], "未接入运行时，本次不扫描控件"
    try:
        win = runtime.get_window(plugin, auto_launch=False, timeout=0.6)
    except Exception as e:  # noqa: BLE001
        return [], f"窗口未打开（{e}）"
    if win is None:
        return [], "窗口未打开，只依据已有说明书推断；建议先启动软件再生成"
    try:
        items = runtime.backend.snapshot(win, only_interactive=True)
    except Exception as e:  # noqa: BLE001
        return [], f"控件扫描失败（{e}）"

    controls: List[Dict[str, Any]] = []
    seen = set()
    for item in items:
        selector = item.get("selector") or {}
        name = " ".join((item.get("name") or "").split())[:60]
        automation_id = selector.get("automation_id") or ""
        control_type = selector.get("control_type") or item.get("control_type") or ""
        if not (name or automation_id):
            continue
        key = (control_type, name, automation_id)
        if key in seen:
            continue
        seen.add(key)
        controls.append({
            "control_type": control_type,
            "name": name,
            "automation_id": automation_id,
            "class_name": selector.get("class_name") or "",
            "path": _path_text(item)[:180],
        })
        if len(controls) >= limit:
            break
    if controls:
        note = f"已扫描到 {len(controls)} 个可引用控件"
    else:
        note = "窗口已打开，但没扫到可用控件（可能是自绘界面），只能依据已有能力推断"
    return controls, note


def _existing_capabilities(plugin, limit: int = MAX_EXISTING) -> Dict[str, Any]:
    """汇总正式 + 待审版本里的能力，避免 AI 重复造一条"""
    merged: Dict[str, Any] = {}
    for source, tag in ((plugin.spec or {}, "正式"),
                        (plugin.load_pending() or {}, "待审")):
        for name, cap in (source.get("capabilities") or {}).items():
            if name in merged:
                continue
            merged[name] = {
                "title": cap.get("title", ""),
                "description": (cap.get("description") or "")[:80],
                "keywords": (cap.get("keywords") or [])[:8],
                "actions": [s.get("action", "") for s in (cap.get("steps") or [])],
                "status": cap.get("status") or "draft",
                "source": tag,
            }
            if len(merged) >= limit:
                return merged
    return merged


def build_context(plugin, runtime=None, max_controls: int = MAX_CONTROLS) -> Dict[str, Any]:
    controls, note = _scan_controls(plugin, runtime, max_controls)
    return {
        "app": f"{plugin.name}（{plugin.app_id}）",
        "window_rule": plugin.window_rule,
        "controls": controls,
        "scan_note": note,
        "existing_capabilities": _existing_capabilities(plugin),
    }


def build_prompt(plugin, instruction: str, context: Dict[str, Any]) -> str:
    controls = json.dumps(context.get("controls") or [], ensure_ascii=False, indent=1)
    existing = json.dumps(context.get("existing_capabilities") or {},
                          ensure_ascii=False, indent=1)
    head = f"""你是 Windows 桌面软件的 UI 自动化说明书生成器。
请把用户的一句自然语言需求，转换成「一条」可执行的能力定义。

软件: {context.get('app', plugin.name)}
窗口定位: {json.dumps(context.get('window_rule') or {}, ensure_ascii=False)}
控件扫描: {context.get('scan_note', '')}

【当前窗口可交互控件】
{controls}

【说明书里已有的能力（避免重复；如果用户想改已有功能，沿用同样的能力名）】
{existing}

【用户需求】
{instruction}

【可用动作 action】
控件动作（必须提供 selector）: {', '.join(CONTROL_ACTIONS)}
窗口动作（不需要 selector）: {', '.join(WINDOW_ACTIONS)}
selector 只能使用这些字段: {', '.join(SELECTOR_KEYS)}
- 优先原样复制控件清单里的 automation_id / name / control_type；
- 菜单项如果不在清单里，可以先一步 click 打开父菜单（wait_after 0.3），再 click 菜单项；
- 需要输入的步骤：action=set_value，params 里写 {{"value": "{{{{text}}}}"}}，并在能力 params 里声明 text；
- 快捷键：action=hotkey，params 里写 {{"keys": "{{Ctrl}}s"}}（SendKeys 语法）；
- 只返回 JSON，不要解释，不要 Markdown 代码块。
"""
    tail = """
【输出 JSON 格式】
{"name": "英文小写短标识", "title": "中文名称", "description": "面向用户说明做什么、什么场景用、结果是什么", "keywords": ["用户可能说的口语词"], "params": {}, "steps": [{"action": "click", "selector": {"control_type": "ButtonControl", "name": "确定"}}]}
"""
    return head + tail


# ---------- 解析与校验 ----------

def _strip_code_fence(text: str) -> str:
    text = (text or "").strip()
    match = re.search(r"```(?:json)?\s*(.*?)```", text, re.S | re.I)
    if match:
        text = match.group(1).strip()
    return text


def _extract_json(text: str) -> Dict[str, Any]:
    text = _strip_code_fence(text)
    try:
        data = json.loads(text)
    except Exception:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            raise ValueError("AI 没有返回 JSON 对象")
        try:
            data = json.loads(text[start:end + 1])
        except Exception as e:  # noqa: BLE001
            raise ValueError(f"AI 返回的 JSON 无法解析: {e}") from e
    if not isinstance(data, dict):
        raise ValueError("AI 返回的顶层不是 JSON 对象")
    return data


def _normalize_name(raw: str) -> str:
    name = slug(str(raw or "").strip(), "ai_capability")
    name = re.sub(r"[^\w\u4e00-\u9fa5]+", "_", name).strip("_").lower()
    return name or "ai_capability"


def _normalize_steps(steps: Any) -> List[Dict[str, Any]]:
    if not isinstance(steps, list) or not steps:
        raise ValueError("AI 返回的能力缺少 steps")
    clean_steps: List[Dict[str, Any]] = []
    for i, step in enumerate(steps):
        if not isinstance(step, dict):
            raise ValueError(f"步骤 {i + 1} 不是对象")
        action = str(step.get("action") or "").strip().lower()
        if action not in ALLOWED_ACTIONS:
            raise ValueError(f"步骤 {i + 1} 的 action「{action}」不受支持；"
                             f"可用: {', '.join(ALLOWED_ACTIONS)}")
        clean: Dict[str, Any] = {"action": action}
        selector = step.get("selector")
        if action not in WINDOW_ACTIONS:
            if not isinstance(selector, dict) or not selector:
                raise ValueError(f"步骤 {i + 1}「{action}」需要 selector，"
                                 f"请让 AI 引用控件清单里的控件")
            if not any(selector.get(k) not in (None, "", []) for k in SELECTOR_KEYS):
                raise ValueError(f"步骤 {i + 1}「{action}」的 selector 缺少可定位字段"
                                 f"（{', '.join(SELECTOR_KEYS)}）")
        if isinstance(selector, dict) and selector:
            clean["selector"] = selector
        params = step.get("params")
        if isinstance(params, dict) and params:
            clean["params"] = params
        wait = step.get("wait_after")
        if wait not in (None, ""):
            try:
                clean["wait_after"] = float(wait)
            except (TypeError, ValueError) as e:
                raise ValueError(f"步骤 {i + 1} 的 wait_after 不是数字") from e
        clean_steps.append(clean)
    return clean_steps


def _normalize_params(params: Any) -> Dict[str, Any]:
    if not isinstance(params, dict):
        return {}
    clean: Dict[str, Any] = {}
    for key, meta in params.items():
        key = str(key)
        if isinstance(meta, dict):
            entry = dict(meta)
            entry.setdefault("required", False)
            clean[key] = entry
        else:
            clean[key] = {"required": False, "description": str(meta)}
    return clean


def parse_capability(text: str) -> Tuple[str, Dict[str, Any]]:
    """把 AI 输出转成 (能力名, 能力定义)，结构不合法直接抛 AIGenerationError"""
    try:
        data = _extract_json(text)
        if isinstance(data.get("capability"), dict):
            cap_data = data["capability"]
            fallback = data.get("name") or cap_data.get("name") or ""
        elif isinstance(data.get("capabilities"), dict) and data["capabilities"]:
            fallback, cap_data = next(iter(data["capabilities"].items()))
        else:
            cap_data = data
            fallback = data.get("name") or data.get("key") or data.get("capability_name") or ""

        if not isinstance(cap_data, dict):
            raise ValueError("能力定义不是 JSON 对象")
        name = _normalize_name(cap_data.get("name") or fallback)
        steps = _normalize_steps(cap_data.get("steps"))
        keywords = cap_data.get("keywords") or []
        if isinstance(keywords, str):
            keywords = [k.strip() for k in re.split(r"[,，]", keywords)]
        cap = {
            "title": str(cap_data.get("title") or name),
            "description": str(cap_data.get("description") or cap_data.get("desc") or ""),
            "status": "draft",
            "keywords": [str(k).strip() for k in keywords if str(k).strip()],
            "params": _normalize_params(cap_data.get("params")),
            "steps": steps,
        }
        return name, cap
    except AIGenerationError:
        raise
    except ValueError as e:
        raise AIGenerationError(f"{e}\n\n原始输出（前 600 字）：\n{text[:600]}", raw=text) from e


def generate(plugin, instruction: str, caller: Callable[[str], str],
             runtime=None, max_controls: int = MAX_CONTROLS) -> Dict[str, Any]:
    """生成一条能力

    caller(prompt) -> AI 返回文本，由调用方决定用哪个服务商。
    返回 {name, capability, prompt, raw, context}。
    """
    instruction = (instruction or "").strip()
    if not instruction:
        raise ValueError("请先填写自然语言描述")
    context = build_context(plugin, runtime, max_controls)
    prompt = build_prompt(plugin, instruction, context)
    try:
        raw = caller(prompt) or ""
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f"AI 调用失败: {e}") from e
    if not raw.strip():
        raise AIGenerationError("AI 返回了空内容", raw=raw)
    name, cap = parse_capability(raw)
    return {
        "name": name,
        "capability": cap,
        "prompt": prompt,
        "raw": raw,
        "context": context,
    }
