# -*- coding: utf-8 -*-
"""
说明书（Spec）数据层

一份说明书 = 一个软件的"AI 控制手册"：
- window: 怎么找到这个软件的窗口
- capabilities: 每个按钮/输入框/菜单项的用途、参数、定位方式、动作步骤

状态流转（人工审核是硬闸门）：
    draft    探针扫描自动生成，AI 不能直接执行
    pending  AI 优化后提交待审，不能执行
    approved 人工审核通过，可被执行

文件约定（每个插件目录内）：
    spec.json          已核准说明书（执行只认它）
    spec.pending.json  AI 提交的待审版本
    spec.history/      每次核准前的自动备份
"""
import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

VALID_STATUS = ("draft", "pending", "approved", "rejected")

SPEC_FILE = "spec.json"
PENDING_FILE = "spec.pending.json"
HISTORY_DIR = "spec.history"


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def new_spec(app_id: str, app_name: str = "") -> Dict[str, Any]:
    return {
        "app_id": app_id,
        "app_name": app_name or app_id,
        "schema_version": 1,
        "spec_version": 0,
        "status": "draft",
        "updated_at": now(),
        "updated_by": "human",
        "notes": "",
        "window": {},
        "capabilities": {},
    }


def load(path: str) -> Optional[Dict[str, Any]]:
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"[appctl] 说明书读取失败 {path}: {e}")
        return None
    if isinstance(data, dict):
        data.setdefault("capabilities", {})
        data.setdefault("window", {})
    return data


def save(path: str, spec: Dict[str, Any], backup_dir: str = "") -> bool:
    """保存说明书；若已有旧版本且指定了 backup_dir，先备份"""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if backup_dir and os.path.exists(path):
        os.makedirs(backup_dir, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        try:
            shutil.copy2(path, os.path.join(backup_dir, f"spec_{stamp}.json"))
        except Exception:
            pass
    spec["updated_at"] = now()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)
    return True


def validate(spec: Dict[str, Any]) -> List[str]:
    """校验说明书结构，返回错误列表（空表示通过）"""
    errors: List[str] = []
    if not isinstance(spec, dict):
        return ["说明书不是 JSON 对象"]
    if not spec.get("app_id"):
        errors.append("缺少 app_id")
    # 系统级/设备级能力（scope=system/device）不定位窗口，允许 window 为空
    if spec.get("scope") not in ("system", "device"):
        if not isinstance(spec.get("window"), dict) or not spec["window"]:
            errors.append("缺少 window 定位规则（title_regex / class_name / exe 至少一个）")
    caps = spec.get("capabilities")
    if not isinstance(caps, dict):
        return errors + ["capabilities 必须是对象"]
    for name, cap in caps.items():
        if not isinstance(cap, dict):
            errors.append(f"{name}: 能力定义不是对象")
            continue
        steps = cap.get("steps")
        if not steps:
            errors.append(f"{name}: 缺少 steps")
            continue
        for i, step in enumerate(steps):
            if not isinstance(step, dict) or not step.get("action"):
                errors.append(f"{name}.steps[{i}]: 缺少 action")
    return errors


def diff(base: Optional[Dict[str, Any]], pending: Dict[str, Any]) -> Dict[str, List[str]]:
    """对比正式说明书与待审版本"""
    base_caps = (base or {}).get("capabilities", {}) or {}
    new_caps = pending.get("capabilities", {}) or {}
    added = [k for k in new_caps if k not in base_caps]
    # 探针生成的是"增量"待审文件，缺的条目不代表要删除
    incremental = pending.get("mode") == "incremental"
    removed = [] if incremental else [k for k in base_caps if k not in new_caps]
    changed = [
        k for k in new_caps
        if k in base_caps and json.dumps(new_caps[k], sort_keys=True, ensure_ascii=False)
        != json.dumps(base_caps[k], sort_keys=True, ensure_ascii=False)
    ]
    return {"added": sorted(added), "changed": sorted(changed), "removed": sorted(removed)}


def merge(base: Optional[Dict[str, Any]], pending: Dict[str, Any],
          accept: Optional[List[str]] = None) -> Dict[str, Any]:
    """把待审说明书合并进正式版本

    accept 为空表示全部接受；否则只接受列出的能力名。
    被拒绝的能力保留正式版本中的旧定义。
    """
    result = json.loads(json.dumps(base or new_spec(
        pending.get("app_id", ""), pending.get("app_name", ""))))

    if not result.get("capabilities"):
        result["capabilities"] = {}
    if pending.get("window"):
        result["window"] = pending["window"]
    if pending.get("notes"):
        result["notes"] = pending["notes"]

    for name, cap in (pending.get("capabilities") or {}).items():
        if accept is not None and name not in accept:
            continue
        if cap.get("status") == "rejected":
            continue
        cap = json.loads(json.dumps(cap))
        cap["status"] = "approved"
        result["capabilities"][name] = cap

    result["status"] = "approved"
    result["spec_version"] = int(result.get("spec_version", 0) or 0) + 1
    result["updated_by"] = "human"
    return result


def render_text(spec: Dict[str, Any], show_status: bool = True) -> str:
    """把说明书渲染成人能读的文本"""
    lines = []
    lines.append(f"══ {spec.get('app_name', '')} / {spec.get('app_id', '')} ══")
    lines.append(f"说明书版本: v{spec.get('spec_version', 0)}    更新: {spec.get('updated_at', '')}")
    if show_status:
        lines.append(f"状态: {spec.get('status', '')}")
    win = spec.get("window") or {}
    lines.append(f"窗口定位: {win or '未配置'}")
    if spec.get("notes"):
        lines.append(f"说明: {spec['notes']}")
    caps = spec.get("capabilities") or {}
    lines.append(f"能力数量: {len(caps)}")
    for name, cap in caps.items():
        status = cap.get("status", "draft")
        title = cap.get("title") or cap.get("description") or ""
        lines.append(f"\n  [{name}] {title}")
        if show_status:
            lines.append(f"    状态: {status}")
        if cap.get("description"):
            lines.append(f"    用途: {cap['description']}")
        params = cap.get("params") or {}
        if params:
            desc = ", ".join(
                f"{k}{'*' if (v or {}).get('required') else ''}={(v or {}).get('description', '')}"
                for k, v in params.items()
            )
            lines.append(f"    参数: {desc}")
        steps = cap.get("steps") or []
        if steps:
            lines.append(f"    步骤: {' -> '.join(s.get('action', '') for s in steps)}")
    return "\n".join(lines)


def capability_status_map(spec: Dict[str, Any]) -> Dict[str, str]:
    return {name: (cap.get("status") or "draft")
            for name, cap in (spec.get("capabilities") or {}).items()}


def count_by_status(spec: Dict[str, Any]) -> Dict[str, int]:
    counts = {s: 0 for s in VALID_STATUS}
    for status in capability_status_map(spec).values():
        counts[status if status in counts else "draft"] += 1
    return {k: v for k, v in counts.items() if v}


def split_by_status(spec: Dict[str, Any], status: str) -> Tuple[Dict[str, Any], int]:
    """筛出指定状态的能力，返回 (新spec, 数量)"""
    caps = {k: v for k, v in (spec.get("capabilities") or {}).items()
            if (v.get("status") or "draft") == status}
    out = json.loads(json.dumps(spec))
    out["capabilities"] = caps
    return out, len(caps)
