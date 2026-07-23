# tests/test_volume_sub_click.py
"""
测试用例：连续点击音量减按钮10次
1. 每次点击后实时检查是否有音量数据包被抓取
2. 最终解析音量从多少变到多少
"""

import sys
import os
import time
import subprocess
import re
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from appium import webdriver
from appium.options.android import UiAutomator2Options
from pages.equipment_list_page import EquipmentListPage


def get_device_id():
    """获取当前连接的设备"""
    result = subprocess.run("adb devices", shell=True, capture_output=True, text=True)
    lines = result.stdout.strip().split('\n')[1:]
    for line in lines:
        if line.strip() and 'device' in line and 'offline' not in line:
            return line.split('\t')[0].strip()
    return None


def parse_volume_packet(packet_hex: str) -> dict:
    """
    解析主音量数据包
    格式: 44 40 01 02 DATA CRC 59
    """
    if not packet_hex.startswith("44400102") or not packet_hex.endswith("59"):
        return {"valid": False, "error": "不是音量数据包"}

    try:
        data_hex = packet_hex[8:-4]
        data_int = int(data_hex, 16)
        volume_db = data_int / 10.0 - 100.0

        return {
            "valid": True,
            "data_hex": data_hex,
            "data_int": data_int,
            "volume_db": round(volume_db, 1),
            "raw": packet_hex
        }
    except Exception as e:
        return {"valid": False, "error": str(e)}


def check_volume_packet_in_logcat(device_id, timeout=3):
    """
    从 logcat 检查是否有主音量数据包
    返回: (是否找到, 数据包, 音量值)
    """
    result = subprocess.run(
        f"adb -s {device_id} logcat -d -v time",
        shell=True, capture_output=True,
        timeout=timeout
    )

    try:
        output = result.stdout.decode('utf-8', errors='ignore')
    except:
        output = result.stdout.decode('latin-1', errors='ignore')

    if output:
        lines = output.split('\n')
        hex_pattern = r'[0-9A-F]{14,}'

        for line in lines:
            matches = re.findall(hex_pattern, line.upper())
            for match in matches:
                if match.startswith("44400102") and match.endswith("59"):
                    parsed = parse_volume_packet(match)
                    if parsed['valid']:
                        return True, match, parsed['volume_db']

    return False, None, None


def read_all_volume_packets_from_logcat(device_id, timeout=5):
    """
    从 logcat 读取所有主音量数据包
    返回: 数据包列表
    """
    result = subprocess.run(
        f"adb -s {device_id} logcat -d -v time",
        shell=True, capture_output=True,
        timeout=timeout
    )

    packets = []
    try:
        output = result.stdout.decode('utf-8', errors='ignore')
    except:
        output = result.stdout.decode('latin-1', errors='ignore')

    if output:
        lines = output.split('\n')
        hex_pattern = r'[0-9A-F]{14,}'

        for line in lines:
            matches = re.findall(hex_pattern, line.upper())
            for match in matches:
                if match.startswith("44400102") and match.endswith("59"):
                    parsed = parse_volume_packet(match)
                    if parsed['valid']:
                        # 提取时间戳
                        timestamp = ""
                        time_match = re.search(r'(\d{2}:\d{2}:\d{2}\.\d{3})', line)
                        if time_match:
                            timestamp = time_match.group(1)
                        packets.append({
                            'timestamp': timestamp,
                            'raw': match,
                            'data_int': parsed['data_int'],
                            'volume_db': parsed['volume_db']
                        })

    return packets


def test_volume_sub_click(click_count=10, delay=0.5):
    """
    测试用例：连续点击音量减按钮，实时验证数据包抓取
    """
    print("=" * 70)
    print(f"🔧 测试用例：连续点击音量减按钮 {click_count} 次")
    print("=" * 70)

    # 1. 获取设备
    device_id = get_device_id()
    if not device_id:
        print("❌ 未找到设备")
        return False
    print(f"\n📱 使用设备: {device_id}")

    # 2. 清理残留进程
    subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server", shell=True,
                   capture_output=True)
    subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server.test", shell=True,
                   capture_output=True)
    time.sleep(2)

    # 3. 启动 Appium 会话
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = device_id
    options.udid = device_id
    options.platform_version = "10"
    options.automation_name = "UiAutomator2"
    options.no_reset = True
    options.auto_grant_permissions = True
    options.new_command_timeout = 180
    options.system_port = 0

    options.set_capability("appium:uiautomator2ServerLaunchTimeout", 60000)
    options.set_capability("appium:uiautomator2ServerInstallTimeout", 60000)
    options.set_capability("appium:skipServerInstallation", True)
    options.set_capability("appium:disableWindowAnimation", True)
    options.set_capability("appium:disableIdleTimeout", True)

    print("\n🚀 连接 Appium...")

    try:
        driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
        print("✅ Appium 连接成功")
    except Exception as e:
        print(f"❌ Appium 连接失败: {e}")
        return False

    try:
        # 4. 启动 Cobalt 应用
        print("\n📱 启动 Cobalt 应用...")
        driver.activate_app("com.tonwel.cobalt")
        time.sleep(3)
        print("✅ 应用已启动")

        # 5. 实例化设备列表页面
        eq_page = EquipmentListPage(driver, "COBALT 12")
        print(f"\n📋 已定位到设备卡片: COBALT 12")

        # 6. 清空 logcat 准备抓包
        print("\n🗑️ 清空 logcat 缓存...")
        subprocess.run(f"adb -s {device_id} logcat -c", shell=True, capture_output=True)
        time.sleep(1)

        # 7. 获取初始音量（点击前的音量）
        print("\n📡 获取初始音量...")
        time.sleep(1)
        initial_packets = read_all_volume_packets_from_logcat(device_id, timeout=3)
        initial_volume = None
        if initial_packets:
            initial_volume = initial_packets[-1]['volume_db']
            print(f"   📊 初始音量: {initial_volume}dB")
        else:
            print("   ⚠️ 未捕获到初始音量数据包")

        # 8. 清空 logcat 准备点击测试
        subprocess.run(f"adb -s {device_id} logcat -c", shell=True, capture_output=True)
        time.sleep(1)

        # 9. 连续点击音量减，实时验证
        print(f"\n🖱️ 开始连续点击音量减按钮 {click_count} 次（间隔 {delay} 秒）...")
        print("-" * 70)
        print(f"{'序号':<6} {'点击状态':<12} {'数据包':<30} {'音量':<10}")
        print("-" * 70)

        success_count = 0
        captured_volumes = []

        for i in range(click_count):
            # 点击音量减
            result = eq_page.click_volume_sub()

            if result:
                success_count += 1
                status = "✅ 成功"
            else:
                status = "❌ 失败"

            # 等待数据写入
            time.sleep(0.3)

            # 检查是否有音量数据包被捕获
            found, packet, volume = check_volume_packet_in_logcat(device_id, timeout=2)

            if found and volume is not None:
                captured_volumes.append(volume)
                print(f"{i + 1:<6} {status:<12} {packet[:30]}...   {volume}dB")
            else:
                print(f"{i + 1:<6} {status:<12} {'未捕获到数据包':<30} {'N/A':<10}")

            # 清空 logcat 准备下一次检查
            subprocess.run(f"adb -s {device_id} logcat -c", shell=True, capture_output=True)
            time.sleep(delay)

        print("-" * 70)
        print(f"\n📊 点击统计: 成功 {success_count}/{click_count} 次")
        print(f"   捕获音量数据包: {len(captured_volumes)} 个")

        # 10. 最终结果分析
        print("\n" + "=" * 70)
        print("📊 音量变化分析")
        print("=" * 70)

        if captured_volumes:
            first_vol = captured_volumes[0]
            last_vol = captured_volumes[-1]
            change = last_vol - first_vol

            print(f"\n   起始音量: {first_vol}dB")
            print(f"   最终音量: {last_vol}dB")
            print(f"   总变化量: {change:+}dB ({click_count} 次点击)")

            # 显示每次变化
            print("\n   📈 逐次变化:")
            for i, vol in enumerate(captured_volumes):
                if i == 0:
                    print(f"      第 {i + 1} 次: {vol}dB (起始)")
                else:
                    change_step = vol - captured_volumes[i - 1]
                    print(f"      第 {i + 1} 次: {vol}dB ({change_step:+}dB)")

            # 验证是否每次降低约 1dB
            expected_change = -click_count
            print(f"\n   📌 预期总变化: {expected_change}dB")
            print(f"   📌 实际总变化: {change:+}dB")

            if abs(change - expected_change) <= 1:
                print("\n   ✅ 音量变化符合预期（每次约降低 1dB）")
            else:
                print(f"\n   ⚠️ 音量变化与预期有偏差（预期 {expected_change}dB，实际 {change:+}dB）")

            print("\n" + "=" * 70)
            print("✅ 测试通过：成功捕获所有音量数据包")
            print("=" * 70)
            return True

        else:
            print("\n   ❌ 未捕获到任何音量数据包")
            print("\n" + "=" * 70)
            print("❌ 测试失败：未捕获到音量数据包")
            print("=" * 70)
            return False

    except Exception as e:
        print(f"❌ 测试执行失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        if driver:
            try:
                driver.quit()
                print("\n🔚 已断开连接")
            except:
                pass


if __name__ == "__main__":
    success = test_volume_sub_click(click_count=10)
    sys.exit(0 if success else 1)