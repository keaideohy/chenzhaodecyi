# core/api_manager.py
import os
import json
import time
import asyncio
import threading
from typing import Dict, List, Optional, Any
from enum import Enum
import aiohttp

# 可选导入（若不可用，按需延迟导入）
try:
    from openai import AsyncOpenAI  # type: ignore
except ImportError:
    AsyncOpenAI = None  # type: ignore

# freeflow_llm 延迟导入以避免强依赖
FreeFlowClient = None  # type: ignore


class APIStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"


class APIType(Enum):
    DEEPSEEK = "deepseek"
    OPENAI = "openai"


class APIConfig:
    def __init__(
        self,
        name: str,
        api_type: APIType,
        api_key: str,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        priority: int = 1,
    ):
        self.name = name
        self.type = api_type
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.priority = priority
        self.status = APIStatus.ACTIVE
        self.total_calls = 0
        self.success_calls = 0
        self.error_count = 0
        self.last_used = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "type": self.type.value,
            "api_key": self.api_key,
            "base_url": self.base_url,
            "model": self.model,
            "priority": self.priority,
            "status": self.status.value,
            "total_calls": self.total_calls,
            "success_calls": self.success_calls,
            "error_count": self.error_count,
            "last_used": self.last_used,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "APIConfig":
        config = cls(
            name=data["name"],
            api_type=APIType(data["type"]),
            api_key=data["api_key"],
            base_url=data.get("base_url"),
            model=data.get("model"),
            priority=int(data.get("priority", 1)),
        )
        config.status = APIStatus(data.get("status", "active"))
        config.total_calls = int(data.get("total_calls", 0))
        config.success_calls = int(data.get("success_calls", 0))
        config.error_count = int(data.get("error_count", 0))
        config.last_used = float(data.get("last_used", 0.0))
        return config


class APIManager:
    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            config_path = os.path.join(base_dir, "data", "api_config.json")

        self.config_path = config_path
        self.apis: Dict[str, APIConfig] = {}
        self.current_api: Optional[str] = None
        # 为兼容外部访问（例如 agent 中使用 self.api_manager.freeflow）
        self.freeflow: Optional["FreeFlowAdapter"] = None

        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        self.load_config()
        if not self.apis:
            self.add_default_configs()

    def load_config(self) -> None:
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                for name, cfg in data.items():
                    self.apis[name] = APIConfig.from_dict(cfg)
                # 设置当前API为第一个可用的
                for name, api in self.apis.items():
                    if api.status == APIStatus.ACTIVE:
                        self.current_api = name
                        break
                print(f"✅ 已加载 {len(self.apis)} 个API配置")
            except Exception as e:
                print(f"⚠️ 加载API配置失败: {e}")
                self.apis = {}

    def save_config(self) -> None:
        try:
            data = {name: api.to_dict() for name, api in self.apis.items()}
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️ 保存API配置失败: {e}")

    def add_default_configs(self) -> None:
        deepseek_key = os.getenv("DEEPSEEK_API_KEY")
        if deepseek_key and deepseek_key != "你的密钥":
            self.add_api(
                name="deepseek-main",
                api_type=APIType.DEEPSEEK,
                api_key=deepseek_key,
                base_url="https://api.deepseek.com/v1",
                model="deepseek-chat",
                priority=1,
            )
            print("✅ 已添加DeepSeek默认配置")

    def add_api(self, name: str, api_type: APIType, api_key: str, **kwargs) -> bool:
        if name in self.apis:
            return False
        self.apis[name] = APIConfig(name=name, api_type=api_type, api_key=api_key, **kwargs)
        if not self.current_api:
            self.current_api = name
        self.save_config()
        return True

    def remove_api(self, name: str) -> bool:
        if name in self.apis:
            del self.apis[name]
            if self.current_api == name:
                self.current_api = next(iter(self.apis.keys())) if self.apis else None
            self.save_config()
            return True
        return False

    def switch_api(self, name: str) -> bool:
        if name not in self.apis:
            return False
        api = self.apis[name]
        if api.status != APIStatus.ACTIVE:
            print(f"⚠️ API {name} 当前状态为 {api.status.value}")
            return False
        self.current_api = name
        self.save_config()
        return True

    def get_current_api(self) -> Optional[APIConfig]:
        if self.current_api and self.current_api in self.apis:
            return self.apis[self.current_api]
        return None

    async def call_api(self, prompt: str, retry_count: int = 1) -> Dict[str, Any]:
        api = self.get_current_api()
        if not api:
            return {"success": False, "error": "没有可用的API"}

        error_msg = "未知错误"
        for attempt in range(retry_count + 1):
            try:
                api.total_calls += 1
                api.last_used = time.time()

                if api.type == APIType.DEEPSEEK:
                    headers = {
                        "Authorization": f"Bearer {api.api_key}",
                        "Content-Type": "application/json",
                    }
                    data = {
                        "model": api.model or "deepseek-chat",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.1,
                        "max_tokens": 2000,
                    }
                    url = f"{api.base_url or 'https://api.deepseek.com'}/v1/chat/completions"
                    async with aiohttp.ClientSession() as session:
                        async with session.post(url, headers=headers, json=data, timeout=30) as response:
                            if response.status == 200:
                                result = await response.json()
                                content = result["choices"][0]["message"]["content"]
                                api.success_calls += 1
                                return {"success": True, "result": content, "api": api.name, "model": api.model}
                            else:
                                error_text = await response.text()
                                error_msg = f"HTTP {response.status}: {error_text[:200]}"
                                # 继续重试或返回最终错误
                elif api.type == APIType.OPENAI:
                    if AsyncOpenAI is None:
                        return {"success": False, "error": "OpenAI 异步客户端不可用"}
                    client = AsyncOpenAI(api_key=api.api_key, base_url=api.base_url)
                    response = await client.chat.completions.create(
                        model=api.model or "gpt-4-turbo-preview",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.1,
                        max_tokens=2000,
                    )
                    api.success_calls += 1
                    content = getattr(response.choices[0].message, "content", None) or str(response)
                    return {"success": True, "result": content, "api": api.name, "model": api.model}
            except asyncio.TimeoutError:
                error_msg = f"超时 (尝试 {attempt + 1}/{retry_count + 1})"
            except Exception as e:
                error_msg = str(e)

            api.error_count += 1
            if attempt < retry_count:
                await asyncio.sleep(1)

        return {"success": False, "error": error_msg}

    def list_apis(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": name,
                "type": api.type.value,
                "status": api.status.value,
                "calls": api.total_calls,
                "success_rate": f"{(api.success_calls / max(api.total_calls, 1) * 100):.0f}%",
                "current": name == self.current_api,
            }
            for name, api in self.apis.items()
        ]


class APIManagerUI:
    def __init__(self, manager: APIManager):
        self.manager = manager
        self.freeflow = None

    def show_menu(self) -> None:
        while True:
            print("\n" + "=" * 50)
            print("🔧 API管理器 (Visual Studio 2022)")
            print("=" * 50)

            current = self.manager.get_current_api()
            if current:
                print(f"当前API: {current.name} ({current.type.value})")
                print(f"调用次数: {current.total_calls} 成功: {current.success_calls}")
            else:
                print("当前API: 无")

            print("\n1. 列出所有API")
            print("2. 添加新API")
            print("3. 切换API")
            print("4. 测试API")
            print("5. 删除API")
            print("6. 使用FreeFlow（免费聚合）")
            print("0. 返回主菜单")

            choice = input("\n请选择 (0-6): ").strip()

            if choice == "1":
                self.list_apis()
            elif choice == "2":
                self.add_api()
            elif choice == "3":
                self.switch_api()
            elif choice == "4":
                self.test_api()
            elif choice == "5":
                self.remove_api()
            elif choice == "6":
                self.use_freeflow()
            elif choice == "0":
                break
            else:
                print("❌ 无效选择")

    def list_apis(self) -> None:
        apis = self.manager.list_apis()
        if not apis:
            print("\n📭 还没有配置任何API")
            print("请先使用 2. 添加新API")
            return

        print("\n📋 API列表:")
        print("-" * 60)
        for api in apis:
            mark = "👉" if api["current"] else "  "
            status = "✅" if api["status"] == "active" else "❌"
            print(f"{mark} {api['name']} {status}")
            print(f"   类型: {api['type']}, 调用: {api['calls']}次")

    def add_api(self) -> None:
        print("\n➕ 添加新API")
        print("-" * 40)

        name = input("API名称 (如: github-models): ").strip()
        if not name:
            print("❌ 名称不能为空")
            return

        print("\n类型:")
        print("1. DeepSeek (兼容OpenAI格式)")
        print("2. OpenAI")
        t = input("选择 (1-2): ").strip()

        if t == "1":
            api_type = APIType.DEEPSEEK
        elif t == "2":
            api_type = APIType.OPENAI
        else:
            print("❌ 无效选择")
            return

        key = input("API密钥: ").strip()
        if not key:
            print("❌ 密钥不能为空")
            return

        base_url = input("Base URL (可选，直接回车用默认): ").strip()
        model = input("模型名称 (可选，直接回车用默认): ").strip()

        kwargs: Dict[str, Any] = {}
        if base_url:
            kwargs["base_url"] = base_url
        if model:
            kwargs["model"] = model

        if self.manager.add_api(name, api_type, key, **kwargs):
            print(f"✅ API {name} 添加成功！")
            switch = input("\n是否立即切换到新API? (y/N): ").strip().lower()
            if switch == "y":
                self.manager.switch_api(name)
        else:
            print(f"❌ 添加失败，名称 {name} 可能已存在")

    def switch_api(self) -> None:
        self.list_apis()
        if not self.manager.apis:
            return
        name = input("\n请输入要切换的API名称: ").strip()
        if self.manager.switch_api(name):
            print(f"✅ 已切换到 {name}")
        else:
            print("❌ 切换失败，请检查API名称是否正确")


    def remove_api(self) -> None:
        self.list_apis()
        if not self.manager.apis:
            return
        name = input("\n请输入要删除的API名称: ").strip()
        if name not in self.manager.apis:
            print("❌ API不存在")
            return
        confirm = input(f"确定删除 {name}? (y/N): ").strip().lower()
        if confirm == "y":
            if self.manager.remove_api(name):
                print(f"✅ 已删除 {name}")
            else:
                print("❌ 删除失败")

    def use_freeflow(self):
        """使用FreeFlow免费聚合API"""
        print("\n🔄 初始化FreeFlow...")

        # 确保加载环境变量
        import os
        from dotenv import load_dotenv
        from pathlib import Path

        env_path = Path(__file__).parent.parent / '.env'
        if env_path.exists():
            load_dotenv(env_path, override=True)

        try:
            if not self.freeflow:
                from freeflow_llm import FreeFlowClient
                self.freeflow = FreeFlowClient()

            providers = self.freeflow.list_providers()
            if providers:
                print(f"✅ FreeFlow 初始化成功")
                print(f"📋 可用提供商: {', '.join(providers)}")
            else:
                print("⚠️ 没有配置任何API密钥")
                print("请在 .env 文件中添加密钥，例如：")
                print('GROQ_API_KEY=\'["你的key1"]\'')
                return

        except Exception as e:
            print(f"❌ FreeFlow初始化失败: {e}")
            return

        # FreeFlow功能菜单
        while True:
            print("\n" + "-" * 30)
            print("🎯 FreeFlow 免费聚合API")
            print("-" * 30)
            print("1. 发送消息（自动轮询）")
            print("2. 查看提供商列表")
            print("3. 查看使用统计")
            print("0. 返回上级菜单")

            choice = input("\n请选择: ").strip()

            if choice == '1':
                msg = input("📝 输入消息: ").strip()
                if not msg:
                    continue

                print("⏳ 正在调用（自动轮询多个免费API）...")

                # 使用异步调用但避免循环冲突
                try:
                    # 获取当前事件循环
                    try:
                        loop = asyncio.get_running_loop()
                        # 已经有循环，创建任务
                        import threading
                        result = None
                        error = None

                        async def run_chat():
                            nonlocal result, error
                            try:
                                response = await asyncio.to_thread(
                                    self.freeflow.chat,
                                    messages=[{"role": "user", "content": msg}],
                                    temperature=0.7,
                                    max_tokens=500
                                )
                                result = response
                            except Exception as e:
                                error = e

                        # 创建新线程运行
                        thread = threading.Thread(target=lambda: asyncio.run(run_chat()))
                        thread.start()
                        thread.join()

                        if error:
                            raise error

                    except RuntimeError:
                        # 没有运行中的循环，用线程
                        import threading
                        result = None
                        error = None

                        def run_in_thread():
                            nonlocal result, error
                            try:
                                response = self.freeflow.chat(
                                    messages=[{"role": "user", "content": msg}],
                                    temperature=0.7,
                                    max_tokens=500
                                )
                                result = response
                            except Exception as e:
                                error = e

                        thread = threading.Thread(target=run_in_thread)
                        thread.start()
                        thread.join()

                        if error:
                            raise error

                    print(f"\n✅ 回复: {result.content}")
                    print(f"📊 提供商: {result.provider}")
                    if hasattr(result, 'model'):
                        print(f"📊 模型: {result.model}")

                except Exception as e:
                    print(f"❌ 调用失败: {e}")

            elif choice == '2':
                providers = self.freeflow.list_providers()
                print("\n📋 已配置的提供商:")
                for p in providers:
                    print(f"  • {p}")

            elif choice == '3':
                print("\n📊 使用统计:")
                for provider in self.freeflow.providers:
                    print(f"  {provider.name}:")
                    print(f"    密钥数量: {len(provider.api_keys)}")
                    print(f"    成功调用: {getattr(provider, 'success_count', 0)}")

            elif choice == '0':
                break

    def test_api(self):
        """测试API"""
        self.list_apis()
        if not self.manager.apis:
            return

        name = input("\n请输入要测试的API名称: " ).strip()

        if name not in self.manager.apis:
            print("❌ API不存在")
            return

        print(f"🔄 正在测试 {name}...")

        old_current = self.manager.current_api
        self.manager.current_api = name

        try:
            # 使用线程避免事件循环冲突
            import threading
            import concurrent.futures
            
            def sync_call():
                return asyncio.run(self.manager.call_api("你好，请简单回复'测试成功'", retry_count=0))
            
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(sync_call)
                result = future.result(timeout=30)
                
        except Exception as e:
            result = {"success": False, "error": str(e)}
        finally:
            self.manager.current_api = old_current

        if result.get('success'):
            print(f"✅ 测试成功!")
            print(f"回复: {result.get('result', '')[:100]}...")
        else:
            print(f"❌ 测试失败: {result.get('error', '未知错误')}")



class FreeFlowAdapter:
    """
    轻量、容错的 FreeFlow 适配器。
    延迟导入 freeflow_llm，并提供同步/异步友好接口。
    """

    def __init__(self, raise_on_error: bool = False, max_retries: int = 2, backoff: float = 0.5):
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except Exception:
            pass

        self.client = None
        self.available_providers: List[str] = []
        self.init_error: Optional[Exception] = None
        self.max_retries = max_retries
        self.backoff = backoff

        try:
            # 延迟导入 freeflow_llm
            global FreeFlowClient
            if FreeFlowClient is None:
                from freeflow_llm import FreeFlowClient as _FFC
                FreeFlowClient = _FFC

            # 创建客户端
            self.client = FreeFlowClient()
            try:
                self.available_providers = list(self.client.list_providers() or [])
            except Exception:
                self.available_providers = []
            print(f"✅ FreeFlow 初始化完成，可用提供商: {', '.join(self.available_providers) or '无'}")
        except Exception as e:
            self.init_error = e
            self.client = None
            self.available_providers = []
            print(f"⚠️ FreeFlow 初始化失败: {e}")
            if raise_on_error:
                raise

    def is_available(self) -> bool:
        return bool(self.client and self.available_providers)

    def list_providers(self) -> List[str]:
        if not self.client:
            return []
        try:
            return list(self.client.list_providers() or [])
        except Exception:
            return []

    def get_stats(self) -> Dict[str, Dict[str, int]]:
        if not self.client:
            return {}
        stats: Dict[str, Dict[str, int]] = {}
        for provider in getattr(self.client, "providers", []) or []:
            name = getattr(provider, "name", "unknown")
            stats[name] = {
                "keys_count": len(getattr(provider, "api_keys", []) or []),
                "success_count": getattr(provider, "success_count", 0),
            }
        return stats

    def _format_response(self, resp: Any) -> Dict[str, Any]:
        return {
            "success": True,
            "result": getattr(resp, "content", str(resp)),
            "provider": getattr(resp, "provider", "unknown"),
            "model": getattr(resp, "model", "default"),
        }

    def chat(self, prompt: str, temperature: float = 0.7, max_tokens: int = 500) -> Dict[str, Any]:
        """
        同步接口；若有正在运行的事件循环，请使用 chat_async。
        """
        if not self.client:
            return {"success": False, "error": f"FreeFlow 未初始化: {self.init_error}"}

        try:
            loop = asyncio.get_running_loop()
            # 有运行中的 loop，提示使用异步接口
            return {"success": False, "error": "当前上下文存在运行中的事件循环，请使用 chat_async() 调用"}
        except RuntimeError:
            # 无运行循环，可以安全调用异步逻辑
            try:
                return asyncio.run(self.chat_async(prompt, temperature=temperature, max_tokens=max_tokens))
            except Exception as e:
                return {"success": False, "error": f"同步调用失败: {e}"}

    async def chat_async(self, prompt: str, temperature: float = 0.7, max_tokens: int = 500) -> Dict[str, Any]:
        if not self.client:
            return {"success": False, "error": f"FreeFlow 未初始化: {self.init_error}"}

        wait = self.backoff
        last_err: Optional[Exception] = None

        for attempt in range(self.max_retries + 1):
            try:
                resp = self.client.chat(
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens,
                )

                if asyncio.iscoroutine(resp):
                    resp = await resp

                return self._format_response(resp)
            except Exception as e:
                last_err = e
                print(f"⚠️ FreeFlow 调用异常 (尝试 {attempt + 1}/{self.max_retries + 1}): {e}")
                if attempt < self.max_retries:
                    await asyncio.sleep(wait)
                    wait *= 2
                else:
                    break

        return {"success": False, "error": f"调用失败: {last_err}"}