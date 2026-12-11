# -*- coding: utf-8 -*-
"""
说明书 AI 优化器

人写累了就让 AI 补：把控件清单交给模型，让它写出"这个按钮是干什么的"、
口语关键词。结果只写入 spec.pending.json，必须人工 /app approve 才生效。
"""
import json
import os
from typing import Any, Dict, List, Tuple

BATCH_SIZE = 30

SYSTEM_PROMPT = """你是桌面软件的 UI 说明书工程师。用户会给你一份从 Windows UI Automation 扫描到的控件清单（JSON）。
请为每个控件补充：这个控件在软件中通常用来做什么、用户什么场景会用它、以及用户可能说出的口语关键词。
只输出 JSON，格式：
{"capabilities": {"<控件key>": {"title": "简短中文名称", "description": "一到两句功能说明，具体、可执行", "keywords": ["口语词", "同义词"]}}}
要求：
1. 不要编造与控件名称/类型/所在位置矛盾的功能；
2. description 面向"人让 AI 去做这个操作"的场景，讲清结果；
3. 只输出 JSON，不要任何解释。"""


class SpecOptimizer:
    def __init__(self, api_key: str = None, base_url: str = None, model: str = None):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY") or ""
        self.base_url = base_url or os.getenv("DEEPSEEK_BASE_URL") or "https://api.deepseek.com"
        self.model = model or os.getenv("APPCTL_MODEL") or os.getenv("MODEL") or "deepseek-chat"
        self._client = None

    def available(self) -> bool:
        if not self.api_key or len(self.api_key) < 12:
            return False
        try:
            import openai  # noqa: F401
            return True
        except ImportError:
            return False

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        return self._client

    @staticmethod
    def _payload(spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        app = spec.get("app_name") or spec.get("app_id")
        items = []
        for name, cap in (spec.get("capabilities") or {}).items():
            step = (cap.get("steps") or [{}])[0]
            selector = step.get("selector") or {}
            items.append({
                "key": name,
                "app": app,
                "control_type": selector.get("control_type", ""),
                "control_name": selector.get("name", ""),
                "automation_id": selector.get("automation_id", ""),
                "action": step.get("action", ""),
                "path": " > ".join(
                    str(p.get("name") or p.get("automation_id") or p.get("control_type", ""))
                    for p in (selector.get("path") or [])
                ),
                "current_description": cap.get("description", ""),
            })
        return items

    def _optimize_batch(self, app_name: str, batch: List[Dict[str, Any]]) -> Dict[str, Any]:
        prompt = (
            f"软件: {app_name}\n"
            f"控件清单:\n{json.dumps(batch, ensure_ascii=False, indent=1)}"
        )
        response = self._get_client().chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        content = response.choices[0].message.content or "{}"
        data = json.loads(content)
        caps = data.get("capabilities") or data
        return caps if isinstance(caps, dict) else {}

    def optimize(self, spec: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
        """返回 (优化后的说明书, 被优化的能力数)"""
        result = json.loads(json.dumps(spec))
        items = self._payload(result)
        app_name = result.get("app_name") or result.get("app_id") or ""
        updated = 0
        for start in range(0, len(items), BATCH_SIZE):
            batch = items[start:start + BATCH_SIZE]
            try:
                suggestions = self._optimize_batch(app_name, batch)
            except Exception as e:
                print(f"[appctl] AI 优化批次失败: {e}")
                continue
            for key, suggestion in suggestions.items():
                cap = result["capabilities"].get(key)
                if not isinstance(suggestion, dict) or cap is None:
                    continue
                title = suggestion.get("title")
                description = suggestion.get("description")
                keywords = suggestion.get("keywords")
                if title:
                    cap["title"] = str(title)
                if description:
                    cap["description"] = str(description)
                if keywords:
                    cap["keywords"] = [str(k) for k in keywords if k]
                cap["optimized_by"] = "ai"
                updated += 1
        result["updated_by"] = "ai"
        result["pending_reason"] = f"AI 优化了 {updated} 个能力的说明，等待人工审核"
        return result, updated
