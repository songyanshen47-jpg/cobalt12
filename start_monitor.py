# start_monitor.py
"""蓝牙读写数据监听系统 - 启动脚本"""

from bt_monitor.bt_data_monitor import BTDataMonitor


def main():
    print("=" * 60)
    print("🔵 蓝牙读写数据监听系统")
    print("=" * 60)

    # 创建监听器实例
    monitor = BTDataMonitor()

    # 检查设备
    if not monitor.check_device():
        print("\n❌ 设备未连接，请:")
        print("  1. 插上USB线")
        print("  2. 确认手机已解锁")
        print("  3. 确认USB调试已开启")
        return

    print("\n📱 请在手机上打开COBALT App并连接设备")
    print("  准备开始监听...")

    input("按 Enter 开始监听 (Ctrl+C 停止)...")

    # 开始监听（持续监听直到Ctrl+C）
    monitor.start(duration=0)


if __name__ == "__main__":
    main()