# main.py
import asyncio
import os
import sys
from dotenv import load_dotenv

# 确保项目根目录在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.agent import PersonalAIAgent
from utils.logger import Logger
from utils.config import Config

load_dotenv()

class PersonalAI:
    """
    主程序 - 整合所有模块
    """
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.config = Config()
        self.logger = Logger("Main")
        
        # 创建必要目录
        self._create_directories()
        
        self.logger.info("🚀 正在初始化自进化AI系统...")
        self.agent = PersonalAIAgent(user_id)
        self.logger.info(f"✅ 初始化完成！用户: {user_id}")
    
    def _create_directories(self):
        """创建必要的目录"""
        dirs = [
            f"./data/{self.user_id}",
            f"./data/{self.user_id}/memory",
            "./data/software_kb",
            "./logs",
            "./temp",
            "./temp/screenshots",
            "./knowledge/icons",
            "./knowledge/software"
        ]
        
        for d in dirs:
            os.makedirs(d, exist_ok=True)
        
        self.logger.info(f"📁 目录创建完成")
    
    def _print_welcome(self):
        """打印欢迎信息"""
        print("\n" + "="*70)
        print("🤖 自进化PersonalAI - 越用越懂你的AI助手")
        print("="*70)
        print("\n📚 核心能力:")
        print("  • 🧠 记忆系统   - 记住您的操作习惯")
        print("  • 📖 学习引擎   - 从经验中不断进化")
        print("  • 🖱️ 电脑控制   - 可以操作您的电脑")
        print("  • 👁️ 视觉识别   - 看懂屏幕上的内容")
        print("  • 📊 知识库     - 存储软件使用知识")
        print("  • 🔄 迁移学习   - 举一反三的能力")
        print("\n💡 使用提示:")
        print("  • 输入 '帮助' 查看所有命令")
        print("  • 输入 '开始学习' 让我观察您的操作")
        print("  • 输入 '/app help' 使用应用底层控制（插件+说明书，比截图识别快得多）")
        print("  • 输入 '/api menu' 配置AI服务")
        print("="*70)
    
    async def run(self):
        """运行主循环"""
        self._print_welcome()
        
        while True:
            try:
                cmd = input("\n💬 请输入指令: ").strip()
                
                if not cmd:
                    continue
                
                if cmd.lower() == 'exit':
                    self.logger.info("👋 再见！")
                    break
                
                # 执行指令
                result = await self.agent.execute(cmd)
                
                # 显示结果
                if isinstance(result, dict):
                    if result.get('success'):
                        if 'result' in result:
                            if isinstance(result['result'], dict):
                                # 格式化显示复杂结果
                                for key, value in result['result'].items():
                                    print(f"  {key}: {value}")
                            else:
                                print(f"\n✅ {result['result']}")
                    else:
                        print(f"\n❌ {result.get('error', '未知错误')}")
                else:
                    print(f"\n{result}")
                    
            except KeyboardInterrupt:
                self.logger.info("\n👋 再见！")
                break
            except Exception as e:
                self.logger.error(f"❌ 错误: {e}")
                import traceback
                traceback.print_exc()

def main():
    # 图形界面：python main.py --gui
    if any(arg in ("--gui", "-g") for arg in sys.argv[1:]):
        from gui.app import launch
        launch()
        return

    print("="*70)
    print("🧠 自进化PersonalAI - 安装程序")
    print("="*70)
    
    # 获取用户ID
    user_id = input("\n请输入用户ID (默认: default): ").strip() or "default"
    
    # 创建实例并运行
    ai = PersonalAI(user_id)
    
    try:
        asyncio.run(ai.run())
    except KeyboardInterrupt:
        print("\n👋 程序已退出")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()