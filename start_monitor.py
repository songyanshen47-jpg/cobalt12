# start_monitor.py
"""蓝牙读写数据监听系统 - 启动脚本 (支持 WiFi)"""

from bt_monitor.bt_data_monitor import BTDataMonitor, get_connected_devices, auto_connect_wifi
import sys


def main():
    print("=" * 60)
    print("🔵 蓝牙读写数据监听系统 (支持 WiFi)")
    print("=" * 60)

    # 检查已连接的设备
    devices = get_connected_devices()

    if devices:
        print(f"\n📱 检测到 {len(devices)} 个设备:")
        for i, dev in enumerate(devices, 1):
            conn_type = "WiFi" if ':' in dev else "USB"
            print(f"   {i}. {dev} [{conn_type}]")

    # 选择设备
    device_id = None

    if len(devices) == 1:
        device_id = devices[0]
        print(f"\n✅ 自动使用设备: {device_id}")
    elif len(devices) > 1:
        choice = input(f"\n请选择设备编号 (1-{len(devices)}): ").strip()
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(devices):
                device_id = devices[idx]
        except:
            pass

        if not device_id:
            device_id = devices[0]
            print(f"使用默认设备: {device_id}")

    # 如果没有设备，尝试 WiFi 连接
    if not device_id:
        print("\n❌ 未检测到设备")
        wifi_choice = input("\n是否尝试 WiFi 连接？(y/n): ").strip().lower()

        if wifi_choice == 'y':
            usb_device = input("请输入 USB 设备 ID (默认: 8KE0219604011442): ").strip()
            if not usb_device:
                usb_device = "8KE0219604011442"

            ip = input("请输入 WiFi IP (留空自动获取): ").strip()
            device_id = auto_connect_wifi(usb_device, ip if ip else None)

            if not device_id:
                print("❌ WiFi 连接失败")
                sys.exit(1)
        else:
            print("❌ 未检测到设备")
            sys.exit(1)

    # 创建监听器
    monitor = BTDataMonitor(device_id)

    if not monitor.check_device():
        print("\n❌ 设备未连接，请:")
        print("  1. 插上USB线")
        print("  2. 或使用 WiFi 连接: adb connect 192.168.x.x:5555")
        print("  3. 确认 USB 调试已开启")
        sys.exit(1)

    print("\n📱 请在手机上打开 COBALT App 并连接设备")
    print("  准备开始监听...")

    input("\n按 Enter 开始监听 (Ctrl+C 停止)...")

    # 开始监听（持续监听直到Ctrl+C）
    monitor.start(duration=0)


if __name__ == "__main__":
    main()