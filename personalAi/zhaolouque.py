# collect_project.py
import os
import sys

def collect_files():
    """收集所有项目文件"""
    
    # 要检查的文件列表
    files_to_check = [
        # 核心模块
        "core/agent.py",
        "core/api_manager.py", 
        "core/memory.py",
        "core/learning.py",
        
        # 控制模块
        "control/mouse_keyboard.py",
        "control/software_launcher.py", 
        "control/window_manager.py",
        
        # 视觉模块
        "vision/screen_parser.py",
        "vision/element_recognizer.py",
        "vision/ocr_engine.py",
        
        # 知识库
        "knowledge/software_kb.py",
        
        # 学习模块
        "learning/tutorial_learner.py",
        "learning/transfer_learner.py",
        
        # 执行模块
        "execution/adaptive_executor.py",
        
        # 观察模块
        "observation/recorder.py",
        
        # 工具模块
        "utils/screenshot.py",
        "utils/logger.py",
        "utils/config.py",
        
        # 根目录
        "main.py",
        "run.py",
        "requirements.txt",
        ".env",
        "config.yaml"
    ]
    
    print("="*80)
    print("📋 PersonalAI 项目文件清单")
    print("="*80)
    
    missing_files = []
    existing_files = []
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            existing_files.append((file_path, size))
            print(f"✅ {file_path} ({size} 字节)")
        else:
            missing_files.append(file_path)
            print(f"❌ {file_path} (缺失)")
    
    print("\n" + "="*80)
    print(f"📊 统计: 存在 {len(existing_files)} 个文件，缺失 {len(missing_files)} 个文件")
    
    if missing_files:
        print("\n❌ 缺失的文件:")
        for f in missing_files:
            print(f"  - {f}")
    
    print("\n" + "="*80)
    print("📝 如需发送所有文件内容，请运行:")
    print("python collect_project.py --export")
    print("="*80)
    
    return existing_files, missing_files

def export_files():
    """导出所有文件内容"""
    output_file = "project_export.txt"
    
    with open(output_file, 'w', encoding='utf-8') as out:
        out.write("="*80 + "\n")
        out.write("PersonalAI 项目完整导出\n")
        out.write(f"导出时间: {datetime.now()}\n")
        out.write("="*80 + "\n\n")
        
        files_to_export = [
            "requirements.txt",
            ".env",
            "config.yaml",
            "main.py",
            "run.py",
            "core/agent.py",
            "core/api_manager.py",
            "core/memory.py",
            "core/learning.py",
            "control/mouse_keyboard.py",
            "control/software_launcher.py",
            "control/window_manager.py",
            "vision/screen_parser.py",
            "vision/element_recognizer.py",
            "vision/ocr_engine.py",
            "knowledge/software_kb.py",
            "learning/tutorial_learner.py",
            "learning/transfer_learner.py",
            "execution/adaptive_executor.py",
            "observation/recorder.py",
            "utils/screenshot.py",
            "utils/logger.py",
            "utils/config.py",
        ]
        
        for file_path in files_to_export:
            if os.path.exists(file_path):
                out.write(f"\n{'='*60}\n")
                out.write(f"文件: {file_path}\n")
                out.write(f"{'='*60}\n\n")
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    out.write(content)
                    out.write("\n\n")
            else:
                out.write(f"\n⚠️ 文件缺失: {file_path}\n")
        
        out.write("\n" + "="*80 + "\n")
        out.write("导出完成\n")
        out.write("="*80 + "\n")
    
    print(f"✅ 已导出到: {output_file}")
    print(f"文件大小: {os.path.getsize(output_file)} 字节")
    print("\n请把这个文件的内容发给我！")

if __name__ == "__main__":
    from datetime import datetime
    
    if len(sys.argv) > 1 and sys.argv[1] == "--export":
        export_files()
    else:
        existing, missing = collect_files()

