# 测试 Edge 浏览器启动
from control.software_launcher import SoftwareLauncher

print("=== 测试 Edge 浏览器启动 ===")

# 初始化启动器
launcher = SoftwareLauncher()

# 查找 Edge 浏览器
print("1. 查找 Edge 浏览器:")
edge_path = launcher.find_software('edge')
print(f"Edge 路径: {edge_path}")

# 启动 Edge 浏览器
print("\n2. 启动 Edge 浏览器:")
success = launcher.launch('edge')
print(f"启动结果: {success}")

print("\n=== 测试完成 ===")