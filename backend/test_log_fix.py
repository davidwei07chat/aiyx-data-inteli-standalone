"""测试日志系统修复"""
from pathlib import Path
import sys

def test_log_system():
    """测试日志系统是否正常工作"""
    print("=" * 50)
    print("测试运行日志系统")
    print("=" * 50)

    # 1. 测试日志文件创建
    sys.path.insert(0, str(Path("backend").absolute()))
    from ayx_growth_intel.runtime_logging import configure_runtime_logging

    logger = configure_runtime_logging()
    logger.info("测试信息日志")
    logger.warning("测试警告日志")
    logger.error("测试错误日志")

    # 2. 检查日志文件
    logs_dir = Path("backend/logs")
    log_files = list(logs_dir.glob("*aiyx intel runtime log.log"))

    print(f"\n[OK] 找到 {len(log_files)} 个日志文件:")
    for log_file in log_files[-3:]:
        size_kb = log_file.stat().st_size / 1024
        print(f"  - {log_file.name} ({size_kb:.2f} KB)")

    # 3. 检查最新日志内容
    if log_files:
        latest_log = max(log_files, key=lambda f: f.stat().st_mtime)
        content = latest_log.read_text(encoding="utf-8")
        lines = [line for line in content.strip().split('\n') if line]
        print(f"\n[OK] 最新日志文件: {latest_log.name}")
        print(f"[OK] 日志行数: {len(lines)}")
        print(f"\n最后5行内容:")
        for line in lines[-5:]:
            print(f"  {line}")

    # 4. 检查runtime_current.log链接文件
    current_link = logs_dir / "runtime_current.log"
    if current_link.exists():
        actual_path = current_link.read_text(encoding="utf-8").strip()
        print(f"\n[OK] 当前日志链接指向: {actual_path}")

    print("\n" + "=" * 50)
    print("测试完成！")
    print("=" * 50)

    return True

if __name__ == "__main__":
    try:
        test_log_system()
    except Exception as e:
        print(f"\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
