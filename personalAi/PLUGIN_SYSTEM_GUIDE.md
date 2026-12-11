# PersonalAI 插件系统使用指南

## 🎯 插件系统概述

插件系统是一个强大的扩展机制，让AI能够自动识别和学习软件，而无需一个个手动适配。

## 🔌 插件架构

### 1. 插件基类 (plugin_base.py)
定义了所有插件必须实现的接口：
- `name`: 插件名称
- `aliases`: 软件别名列表
- `supported_extensions`: 支持的文件扩展名
- `can_handle()`: 判断是否能处理该指令
- `execute()`: 执行指令
- `get_help()`: 获取帮助信息

### 2. 插件管理器 (plugin_manager.py)
- 自动发现和加载插件
- 管理插件生命周期
- 为指令找到合适的插件
- 提供统一的插件接口

### 3. 内置插件

#### AutoLearnPlugin (自动学习插件)
- 自动识别和学习新软件
- 分析软件特征和操作
- 生成软件知识库
- 支持多种软件类型

**使用方法：**
```
学习 [软件名]
认识 [软件名]
识别 [软件名]
```

**示例：**
```
学习 抖音
认识 VSCode
识别 微信
```

#### GenericSoftwarePlugin (通用软件插件)
- 自动发现已安装的软件
- 支持打开、关闭、最小化、最大化操作
- 无需手动配置，即插即用

**使用方法：**
```
打开 [软件名]
关闭 [软件名]
最小化 [软件名]
最大化 [软件名]
```

**示例：**
```
打开 抖音
关闭 Chrome
最小化 VSCode
```

## 🚀 如何创建新插件

### 步骤1: 继承插件基类

```python
from plugin_base import SoftwarePlugin

class MySoftwarePlugin(SoftwarePlugin):
    @property
    def name(self) -> str:
        return "MySoftware"
    
    @property
    def aliases(self) -> List[str]:
        return ["我的软件", "MyApp"]
    
    @property
    def supported_extensions(self) -> List[str]:
        return [".exe", ".lnk"]
    
    def can_handle(self, instruction: str) -> bool:
        # 判断是否能处理该指令
        return "我的软件" in instruction
    
    async def execute(self, instruction: str, context: Dict[str, Any]) -> Dict[str, Any]:
        # 执行指令
        return {"success": True, "result": "执行成功"}
    
    def get_help(self) -> str:
        # 返回帮助信息
        return "我的软件插件帮助信息"
```

### 步骤2: 保存插件文件

将插件文件保存为 `plugins/my_software_plugin.py`

### 步骤3: 自动加载

插件管理器会自动发现并加载新插件

## 📊 插件系统优势

### 1. 自动发现
- 无需手动配置
- 自动扫描已安装软件
- 动态加载插件

### 2. 智能识别
- 基于软件类型自动分类
- 分析软件特征
- 生成操作建议

### 3. 可扩展性
- 插件化架构
- 易于添加新功能
- 支持自定义插件

### 4. 学习能力
- 自动学习新软件
- 记录操作模式
- 持续优化

## 🔧 配置选项

### 插件目录
默认插件目录：`plugins/`

### 数据目录
学习数据目录：`plugins/data/`

### 配置文件
```python
# 在 agent.py 中配置
self.plugin_manager = PluginManager(plugin_dir="custom_plugins/")
```

## 📝 使用示例

### 示例1: 学习新软件
```python
# 用户输入
"学习 抖音"

# 系统自动执行
1. 查找抖音软件路径
2. 分析软件特征
3. 生成软件知识
4. 保存学习结果
```

### 示例2: 使用通用软件插件
```python
# 用户输入
"打开 抖音"

# 系统自动执行
1. 识别软件名称
2. 查找软件路径
3. 启动软件
4. 返回执行结果
```

### 示例3: 创建自定义插件
```python
# 创建 VSCode 插件
class VSCodePlugin(SoftwarePlugin):
    @property
    def name(self) -> str:
        return "VSCode"
    
    @property
    def aliases(self) -> List[str]:
        return ["vscode", "code", "编辑器"]
    
    async def execute(self, instruction: str, context: Dict[str, Any]) -> Dict[str, Any]:
        # 实现 VSCode 特定功能
        pass
```

## 🎓 最佳实践

1. **插件命名**: 使用描述性的名称，如 `vscode_plugin.py`
2. **别名设置**: 提供多个别名，提高识别率
3. **错误处理**: 完善的异常处理和错误提示
4. **帮助文档**: 提供详细的帮助信息
5. **性能优化**: 避免阻塞操作，使用异步方法

## 🔍 故障排除

### 问题1: 插件未加载
- 检查插件文件是否在正确的目录
- 确认插件类继承自 `SoftwarePlugin`
- 查看错误日志

### 问题2: 指令无法识别
- 检查 `can_handle()` 方法的实现
- 确认软件名称在别名列表中
- 测试不同的指令格式

### 问题3: 执行失败
- 检查软件路径是否正确
- 确认软件已正确安装
- 查看详细的错误信息

## 🚀 未来扩展

1. **插件市场**: 支持第三方插件分发
2. **插件更新**: 自动更新插件版本
3. **插件评分**: 用户评分和推荐
4. **插件模板**: 提供插件开发模板
5. **可视化编辑**: 图形化插件编辑器

## 📞 技术支持

如有问题或建议，请查看：
- 插件开发文档
- API参考手册
- 社区论坛

---

**注意**: 插件系统正在持续改进中，欢迎贡献代码和建议！