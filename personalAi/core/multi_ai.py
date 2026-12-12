# -*- coding: utf-8 -*-
"""
多 AI 服务商并行协作

一个服务商 = 一个账号/端点 + 一个默认模型 + 一句"它负责做什么"的任务说明。
多个服务商可以拿着同一份输入并行开工，各自产出不同结果：
    Gemini 搜集资料 -> Claude 分析 -> ChatGPT 写文档 -> DeepSeek 总结方案

配置存放在 personalAi/data/ai_providers.json（已在 .gitignore 中，不入库）。
"""
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Callable, Dict, List, Optional

import requests

DEFAULT_CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "ai_providers.json")

# 接口预设：协议 + 默认端点 + 默认模型
# 预设只用于少填几项；任何 OpenAI 兼容 / Anthropic 协议的服务都可以用「自定义」接入
VENDOR_PRESETS: Dict[str, Dict[str, Any]] = {
    "deepseek": {
        "label": "DeepSeek",
        "protocol": "openai",
        "base_url": "https://api.deepseek.com/v1",
        "model": "deepseek-chat",
    },
    "openai": {
        "label": "OpenAI / ChatGPT",
        "protocol": "openai",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o-mini",
    },
    "gemini": {
        "label": "Google Gemini",
        "protocol": "openai",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-2.0-flash",
    },
    "claude": {
        "label": "Anthropic Claude",
        "protocol": "anthropic",
        "base_url": "https://api.anthropic.com",
        "model": "claude-3-5-sonnet-latest",
    },
    "moonshot": {
        "label": "Kimi / Moonshot",
        "protocol": "openai",
        "base_url": "https://api.moonshot.cn/v1",
        "model": "kimi-k3",
    },
    "zhipu": {
        "label": "智谱 GLM",
        "protocol": "openai",
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "model": "glm-4-flash",
    },
    "dashscope": {
        "label": "通义千问",
        "protocol": "openai",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model": "qwen-plus",
    },
    "siliconflow": {
        "label": "硅基流动",
        "protocol": "openai",
        "base_url": "https://api.siliconflow.cn/v1",
        "model": "deepseek-ai/DeepSeek-V3",
    },
    "openrouter": {
        "label": "OpenRouter",
        "protocol": "openai",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "openai/gpt-4o-mini",
    },
    "custom": {
        "label": "自定义",
        "protocol": "openai",
        "base_url": "",
        "model": "",
    },
}

DEFAULT_PROVIDERS: List[Dict[str, Any]] = [
    {"name": "gemini-搜集", "vendor": "gemini", "task": "搜集并整理资料，输出带出处的要点清单"},
    {"name": "claude-分析", "vendor": "claude", "task": "分析输入资料，找出关键结论、风险与缺口"},
    {"name": "chatgpt-编辑", "vendor": "openai", "task": "把输入整理成结构清晰、可直接使用的文档"},
    {"name": "deepseek-总结", "vendor": "deepseek", "task": "把输入压缩成一份结论明确的方案摘要"},
]

PROTOCOL_LABELS = {"openai": "OpenAI 兼容", "anthropic": "Anthropic Messages"}
PROTOCOL_BY_LABEL = {v: k for k, v in PROTOCOL_LABELS.items()}


def vendor_label(vendor: str) -> str:
    preset = VENDOR_PRESETS.get(vendor or "custom") or VENDOR_PRESETS["custom"]
    return preset["label"]


def provider_protocol(provider: Dict[str, Any]) -> str:
    """服务商实际使用的协议：显式配置优先，否则回落到预设"""
    if provider.get("protocol") in PROTOCOL_LABELS:
        return provider["protocol"]
    preset = VENDOR_PRESETS.get(provider.get("vendor") or "custom") or VENDOR_PRESETS["custom"]
    return preset["protocol"]


def make_provider(name: str, vendor: str = "custom", api_key: str = "",
                  base_url: Optional[str] = None, model: Optional[str] = None,
                  task: str = "", enabled: bool = True,
                  protocol: Optional[str] = None) -> Dict[str, Any]:
    preset = VENDOR_PRESETS.get(vendor) or VENDOR_PRESETS["custom"]
    return {
        "name": name,
        "vendor": vendor,
        "protocol": protocol if protocol in PROTOCOL_LABELS else preset["protocol"],
        "api_key": api_key,
        "base_url": base_url if base_url is not None else preset["base_url"],
        "model": model if model is not None else preset["model"],
        "task": task,
        "enabled": bool(enabled),
    }


def has_key(provider: Dict[str, Any]) -> bool:
    return bool((provider.get("api_key") or "").strip())


class MultiAIHub:
    """多服务商配置 + 并行调用"""

    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or DEFAULT_CONFIG_PATH
        self._providers: List[Dict[str, Any]] = []
        self.load()

    # ---------- 配置 ----------

    def load(self) -> List[Dict[str, Any]]:
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                items = data.get("providers") if isinstance(data, dict) else data
                self._providers = [p for p in (items or []) if isinstance(p, dict) and p.get("name")]
                return self._providers
            except Exception as e:
                print(f"[multi_ai] 配置读取失败 {self.config_path}: {e}")
        self._providers = [make_provider(p["name"], p["vendor"], task=p.get("task", ""))
                           for p in DEFAULT_PROVIDERS]
        self.save()
        return self._providers

    def save(self) -> bool:
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        tmp = self.config_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"providers": self._providers}, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.config_path)
        return True

    def providers(self) -> List[Dict[str, Any]]:
        return list(self._providers)

    def get(self, name: str) -> Optional[Dict[str, Any]]:
        for p in self._providers:
            if p.get("name") == name:
                return p
        return None

    def upsert(self, provider: Dict[str, Any]) -> Dict[str, Any]:
        """按 name 新增或覆盖"""
        if not provider.get("name"):
            raise ValueError("服务商名称不能为空")
        for i, p in enumerate(self._providers):
            if p.get("name") == provider["name"]:
                self._providers[i] = provider
                break
        else:
            self._providers.append(provider)
        self.save()
        return provider

    def remove(self, name: str) -> bool:
        before = len(self._providers)
        self._providers = [p for p in self._providers if p.get("name") != name]
        if len(self._providers) != before:
            self.save()
            return True
        return False

    # ---------- 调用 ----------

    def compose(self, provider: Dict[str, Any], shared_input: str) -> str:
        task = (provider.get("task") or "").strip()
        text = (shared_input or "").strip()
        if task and text:
            return f"你的任务：{task}\n\n【输入资料】\n{text}"
        return task or text

    def run_one(self, provider: Dict[str, Any], shared_input: str,
                timeout: float = 180.0) -> Dict[str, Any]:
        started = time.time()
        name = provider.get("name", "?")
        if not has_key(provider):
            return {"success": False, "provider": name, "error": "未配置 API Key",
                    "elapsed": 0.0}
        prompt = self.compose(provider, shared_input)
        if not prompt:
            return {"success": False, "provider": name, "error": "任务说明和输入都为空",
                    "elapsed": 0.0}
        try:
            content = call_provider(provider, prompt, timeout=timeout)
            return {"success": True, "provider": name,
                    "vendor": provider.get("vendor", ""),
                    "model": provider.get("model", ""),
                    "result": content,
                    "elapsed": round(time.time() - started, 2)}
        except Exception as e:
            return {"success": False, "provider": name, "error": str(e),
                    "elapsed": round(time.time() - started, 2)}

    def run_parallel(self, names: List[str], shared_input: str,
                     on_result: Optional[Callable[[Dict[str, Any]], None]] = None,
                     max_workers: int = 8, timeout: float = 180.0) -> Dict[str, Dict[str, Any]]:
        """同步入口：并行调用，全部完成后返回 {name: result}；每完成一个回调一次"""
        selected = [p for p in self._providers
                    if p.get("name") in set(names) and p.get("enabled", True)]
        results: Dict[str, Dict[str, Any]] = {}
        if not selected:
            return results
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = [pool.submit(self.run_one, p, shared_input, timeout) for p in selected]
            for future in as_completed(futures):
                result = future.result()
                results[result.get("provider", "?")] = result
                if on_result:
                    try:
                        on_result(result)
                    except Exception:
                        pass
        return results

    def run_async(self, names: List[str], shared_input: str,
                  on_result: Callable[[Dict[str, Any]], None],
                  on_done: Optional[Callable[[Dict[str, Dict[str, Any]]], None]] = None,
                  timeout: float = 180.0) -> threading.Thread:
        """异步入口：给 GUI 用，回调在各自工作线程里触发（UI 侧需自行切回主线程）"""
        def worker():
            store: Dict[str, Dict[str, Any]] = {}
            lock = threading.Lock()
            selected = [p for p in self._providers
                        if p.get("name") in set(names) and p.get("enabled", True)]

            def task(p):
                result = self.run_one(p, shared_input, timeout=timeout)
                with lock:
                    store[result.get("provider", p.get("name", "?"))] = result
                try:
                    on_result(result)
                except Exception:
                    pass

            if selected:
                with ThreadPoolExecutor(max_workers=min(8, len(selected))) as pool:
                    list(pool.map(task, selected))
            if on_done:
                try:
                    on_done(store)
                except Exception:
                    pass

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        return thread


def call_provider(provider: Dict[str, Any], prompt: str, timeout: float = 180.0) -> str:
    """按协议发一次请求，返回纯文本结果"""
    preset = VENDOR_PRESETS.get(provider.get("vendor") or "custom") or VENDOR_PRESETS["custom"]
    protocol = provider_protocol(provider)
    base_url = (provider.get("base_url") or preset["base_url"]).rstrip("/")
    model = provider.get("model") or preset["model"]
    key = (provider.get("api_key") or "").strip()
    if not base_url:
        raise ValueError(f"{provider.get('name')}: 未配置 Base URL")
    if not model:
        raise ValueError(f"{provider.get('name')}: 未配置模型")

    if protocol == "anthropic":
        if base_url.endswith("/messages"):
            url = base_url
        elif base_url.endswith("/v1"):
            url = f"{base_url}/messages"
        else:
            url = f"{base_url}/v1/messages"
        headers = {
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload = {
            "model": model,
            "max_tokens": 2048,
            "messages": [{"role": "user", "content": prompt}],
        }
    else:
        # 允许直接填到 /chat/completions 的完整地址，也兼容只填到 /v1 的写法
        url = base_url if base_url.endswith("/chat/completions") else f"{base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3,
            "max_tokens": 2048,
        }

    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    if resp.status_code != 200:
        raise RuntimeError(f"HTTP {resp.status_code}: {resp.text[:300]}")
    data = resp.json()
    if protocol == "anthropic":
        blocks = data.get("content") or []
        return "".join(b.get("text", "") for b in blocks if isinstance(b, dict)).strip()
    return ((data.get("choices") or [{}])[0].get("message") or {}).get("content", "") or ""
