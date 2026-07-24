import subprocess
import time
import re


def run_cmd(cmd):
    """执行终端命令并返回输出结果"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip(), result.stderr.strip()


def get_phone_ip():
    """尝试自动获取手机连接的局域网 IP 地址"""
    # 尝试方法 1: ip route
    stdout, _ = run_cmd("adb shell ip route")
    match = re.search(r'src (\d+\.\d+\.\d+\.\d+)', stdout)
    if match:
        return match.group(1)

    # 尝试方法 2: ifconfig wlan0 (针对部分老款或不同厂商定制的安卓系统)
    stdout, _ = run_cmd("adb shell ifconfig wlan0")
    # ifconfig 的输出格式可能包含 inet addr:192.168.X.X 或者 inet 192.168.X.X
    match = re.search(r'inet (?:addr:)?(\d+\.\d+\.\d+\.\d+)', stdout)
    if match:
        return match.group(1)

    return None


def main():
    print("=" * 40)
    print("      ADB 无线 (Wi-Fi) 自动连接工具")
    print("=" * 40)
    print("【前置条件】: 首次运行此脚本时，请务必保持手机通过 USB 线连接在电脑上！")
    print("【网络要求】: 手机和电脑必须连接在同一个 Wi-Fi 路由器下。\n")

    # ===== 新增：重启 ADB 服务 =====
    print("正在重启 ADB 服务...")
    run_cmd("adb kill-server")
    time.sleep(1)  # 等待服务完全停止
    run_cmd("adb start-server")
    time.sleep(2)  # 等待服务启动完成
    print("✅ ADB 服务已重启\n")
    # ================================

    # 1. 检查是否有设备连接
    out, _ = run_cmd("adb devices")
    lines = out.split("\n")

    # 检查除去第一行 ("List of devices attached") 之外，是否还有真实设备
    has_device = False
    for line in lines[1:]:
        if "device" in line and "offline" not in line:
            has_device = True
            break

    if not has_device:
        print("❌ 未检测到连接的设备！请先插上 USB 线，并确认手机上弹出的“允许 USB 调试”已点击允许。")
        return

    # 2. 获取手机 IP
    print("正在自动读取手机的局域网 IP 地址...")
    ip = get_phone_ip()
    if not ip:
        print("⚠️ 无法自动读取到手机的 IP 地址。")
        ip = input("请手动在手机的 [设置 -> WLAN -> 网络详情] 中查看 IP 地址并输入 (例如 192.168.0.105): ").strip()
    else:
        print(f"✅ 成功获取手机局域网 IP: {ip}")

    # 3. 开启 tcpip 模式
    print("\n正在将手机的 ADB 端口切换至无线模式 (端口 5555)...")
    run_cmd("adb tcpip 5555")
    print("等待 ADB 服务重启...")
    time.sleep(3)  # 等待服务重启

    # 4. 进行 Wi-Fi 连接
    print(f"\n正在尝试通过 Wi-Fi 建立连接: adb connect {ip}:5555 ...")
    out, err = run_cmd(f"adb connect {ip}:5555")

    print("\n=== 连接反馈 ===")
    if out:
        print(out)
    if err:
        print(err)

    if "connected to" in out.lower() or "already connected" in out.lower():
        print("\n🎉 连接成功！")
        print("👉 现在你可以拔掉 USB 数据线了！")
        print("👉 接下来你运行的任何 Appium 自动化测试代码、ADB 抓包命令，都会通过 Wi-Fi 隔空传输，不再受到数据线的束缚！")

        # 显示当前连接的设备
        print("\n当前连接的设备：")
        devices_out, _ = run_cmd("adb devices")
        print(devices_out)
    else:
        print("\n❌ 连接失败，请排查以下问题:")
        print("1. 检查电脑的 Wi-Fi 和手机的 Wi-Fi 是否真的是同一个路由器发出的 (不能是一个连数据，一个连 Wi-Fi)。")
        print("2. 尝试拔掉 USB 线重新插上，或者在手机开发者选项里撤销 USB 授权后重试。")
        print("3. 确认手机的 IP 地址是否正确。")
        print("4. 检查防火墙是否阻止了 ADB 连接。")


if __name__ == "__main__":
    main()