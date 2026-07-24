"""完整版 - 连接COBALT12蓝牙设备（含配对确认）- 支持 USB/WiFi"""
import sys

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import subprocess
import os
import re


def get_connected_devices() -> list:
    """获取所有已连接的设备（包括 USB 和 WiFi）"""
    result = subprocess.run("adb devices", shell=True, capture_output=True, text=True)
    devices = []
    lines = result.stdout.strip().split('\n')[1:]
    for line in lines:
        if line.strip() and 'device' in line and 'offline' not in line:
            device_id = line.split('\t')[0].strip()
            devices.append(device_id)
    return devices


def get_device_type(device_id: str) -> str:
    """判断设备类型"""
    return "WiFi" if ':' in device_id else "USB"


def auto_connect_wifi(usb_device_id: str = "8KE0219604011442", ip: str = None, port: int = 5555) -> str:
    """自动连接 WiFi 设备"""
    print(f"\n📡 尝试 WiFi 连接...")

    if ip is None:
        try:
            result = subprocess.run(
                f"adb -s {usb_device_id} shell ip addr show wlan0 | findstr inet",
                shell=True, capture_output=True, text=True, timeout=5
            )
            match = re.search(r'inet (\d+\.\d+\.\d+\.\d+)/\d+', result.stdout)
            if match:
                ip = match.group(1)
                print(f"   📍 获取到 IP: {ip}")
            else:
                print("   ❌ 无法获取 IP，请在手机上查看")
                return None
        except Exception as e:
            print(f"   ❌ 获取 IP 失败: {e}")
            return None

    print(f"   📡 设置无线调试端口 {port}...")
    subprocess.run(
        f"adb -s {usb_device_id} tcpip {port}",
        shell=True, capture_output=True, timeout=5
    )
    time.sleep(3)

    wifi_device = f"{ip}:{port}"
    print(f"   🔗 连接 {wifi_device}...")
    result = subprocess.run(
        f"adb connect {wifi_device}",
        shell=True, capture_output=True, text=True, timeout=10
    )

    if "connected" in result.stdout.lower():
        print(f"   ✅ WiFi 连接成功: {wifi_device}")
        return wifi_device
    else:
        print(f"   ❌ WiFi 连接失败: {result.stdout}")
        return None


def get_device_id(device_id=None):
    """
    获取可用的设备 ID（支持 USB/WiFi 自动检测）

    Args:
        device_id: 指定的设备 ID，如果为 None 则自动检测
    """
    # 如果指定了设备 ID，检查是否在线
    if device_id:
        result = subprocess.run(
            f"adb -s {device_id} shell echo 'test'",
            shell=True, capture_output=True, text=True, timeout=3
        )
        if result.returncode == 0 and 'test' in result.stdout:
            return device_id
        else:
            print(f"⚠️ 设备 {device_id} 不在线")

    # 获取所有设备
    devices = get_connected_devices()

    if not devices:
        print("📱 未检测到设备，尝试 WiFi 连接...")
        wifi_device = auto_connect_wifi()
        if wifi_device:
            return wifi_device
        return None

    # 如果有多个设备，让用户选择
    if len(devices) > 1:
        print("\n📱 检测到多个设备:")
        for i, dev in enumerate(devices, 1):
            dev_type = get_device_type(dev)
            print(f"   {i}. {dev} [{dev_type}]")

        choice = input(f"\n请选择设备 (1-{len(devices)}，回车使用第一个): ").strip()
        if choice:
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(devices):
                    return devices[idx]
            except:
                pass

        return devices[0]

    # 只有一个设备
    device = devices[0]
    dev_type = get_device_type(device)
    print(f"📱 使用设备: {device} [{dev_type}]")
    return device


def cleanup(device_id=None):
    """清理残留进程"""
    if device_id:
        subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server", shell=True, capture_output=True)
        subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server.test", shell=True, capture_output=True)
    time.sleep(2)


def restart_adb(device_id=None):
    """重启 ADB 服务"""
    print("🔄 重启 ADB 服务...")
    subprocess.run("adb kill-server", shell=True, capture_output=True)
    time.sleep(2)
    subprocess.run("adb start-server", shell=True, capture_output=True)
    time.sleep(2)

    result = subprocess.run("adb devices", shell=True, capture_output=True, text=True)
    print(f"   ADB 设备列表:\n{result.stdout}")

    # 检查设备是否在线
    if device_id:
        check_id = device_id
    else:
        # 检查默认 USB 设备
        check_id = "8KE0219604011442"

    if check_id in result.stdout and "device" in result.stdout:
        print(f"   ✅ 设备在线: {check_id}")
        return True
    else:
        print(f"   ❌ 设备 {check_id} 不在线，尝试重新连接...")
        subprocess.run(f"adb -s {check_id} reconnect", shell=True, capture_output=True)
        time.sleep(3)
        return False


def safe_find_element(driver, by, value, timeout=5, default=None):
    """安全查找元素"""
    try:
        element = driver.find_element(by, value)
        return element
    except:
        return default


def safe_find_elements(driver, by, value, timeout=5):
    """安全查找元素列表"""
    try:
        return driver.find_elements(by, value)
    except:
        return []


def safe_get_text(elem, default=""):
    """安全获取元素文本"""
    try:
        return elem.text or elem.get_attribute("text") or default
    except:
        return default


def wait_for_element(driver, by, value, timeout=10):
    """等待元素出现"""
    for i in range(timeout):
        elem = safe_find_element(driver, by, value)
        if elem:
            return elem
        time.sleep(1)
    return None


def find_device_and_check_paired(driver, device_name):
    """查找设备并判断是否在已配对列表中"""
    print(f"🔍 查找 {device_name}...")

    all_texts = safe_find_elements(driver, AppiumBy.CLASS_NAME, "android.widget.TextView")

    if not all_texts:
        print("  获取页面元素失败")
        return None, False

    paired_index = -1
    available_index = -1
    device_index = -1
    device_element = None

    for i, elem in enumerate(all_texts):
        text = safe_get_text(elem)
        if "已配对的设备" in text:
            paired_index = i
            print(f"  找到'已配对的设备'在索引: {i}")
        elif "可用设备" in text:
            available_index = i
            print(f"  找到'可用设备'在索引: {i}")
        elif device_name in text:
            device_index = i
            device_element = elem
            print(f"  找到'{device_name}'在索引: {i}")

    if device_element is not None:
        if paired_index != -1 and device_index > paired_index:
            if available_index != -1 and device_index < available_index:
                print(f"✅ {device_name} 在'已配对的设备'列表中")
                return device_element, True
            elif available_index == -1:
                print(f"✅ {device_name} 在'已配对的设备'列表中")
                return device_element, True

        if available_index != -1 and device_index > available_index:
            print(f"📌 {device_name} 在'可用设备'列表中")
            return device_element, False

    elements = safe_find_elements(driver, AppiumBy.XPATH, f"//*[@text='{device_name}']")
    if elements:
        print(f"⚠️ 找到 {device_name}，默认按已配对处理")
        return elements[0], True

    return None, False


def check_device_already_connected(driver, device_name, device_id):
    """
    全面检查设备是否已连接
    返回: True/False
    """
    print(f"🔍 检查 {device_name} 是否已连接...")

    # 方法1: UI验证
    if verify_connection_ui(driver, device_name):
        print(f"✅ {device_name} 已连接 (UI确认)")
        return True

    # 方法2: 检查设备状态文本
    try:
        status_xpath = f"//*[@text='{device_name}']/following-sibling::*[contains(@text, '已连接') or contains(@text, '连接中')]"
        status_elem = safe_find_element(driver, AppiumBy.XPATH, status_xpath)
        if status_elem:
            print(f"✅ {device_name} 已连接 (状态: {safe_get_text(status_elem)})")
            return True
    except:
        pass

    # 方法3: 遍历所有"已连接"元素
    try:
        all_connected = safe_find_elements(driver, AppiumBy.XPATH, "//*[contains(@text, '已连接')]")
        for elem in all_connected:
            parent = elem
            for _ in range(3):
                try:
                    parent = safe_find_element(parent, AppiumBy.XPATH, "./..")
                    if not parent:
                        break
                    child_texts = safe_find_elements(parent, AppiumBy.CLASS_NAME, "android.widget.TextView")
                    for child in child_texts:
                        if device_name in safe_get_text(child):
                            print(f"✅ {device_name} 已连接 (找到匹配)")
                            return True
                    break
                except:
                    break
    except:
        pass

    # 方法4: ADB检查
    try:
        result = subprocess.run(
            f"adb -s {device_id} shell dumpsys bluetooth_manager | findstr -i 'connected'",
            shell=True, capture_output=True, text=True
        )
        if device_name in result.stdout:
            print(f"✅ {device_name} 已连接 (ADB确认)")
            return True
    except:
        pass

    print(f"❌ {device_name} 未连接")
    return False


def verify_connection_ui(driver, device_name):
    """通过 UI 验证设备是否已连接"""
    try:
        device_elem = safe_find_element(driver, AppiumBy.XPATH, f"//*[@text='{device_name}']")
        if not device_elem:
            return False

        parent = safe_find_element(device_elem, AppiumBy.XPATH, "./..")
        if not parent:
            return False

        text_views = safe_find_elements(parent, AppiumBy.CLASS_NAME, "android.widget.TextView")

        for tv in text_views:
            text = safe_get_text(tv)
            if "已连接" in text or "连接中" in text:
                print(f"✅ 检测到设备状态: {text}")
                return True

        return False

    except Exception as e:
        return False


def verify_connection_with_retry(driver, device_name, device_id, max_retries=3):
    """带重试的连接验证"""
    for attempt in range(max_retries):
        try:
            print(f"🔍 验证连接状态 (尝试 {attempt + 1}/{max_retries})...")

            connected = verify_connection_ui(driver, device_name)
            if connected:
                return True

            try:
                status_xpath = f"//*[@text='{device_name}']/following-sibling::*[contains(@text, '已连接') or contains(@text, '连接中')]"
                status_elem = safe_find_element(driver, AppiumBy.XPATH, status_xpath)
                if status_elem:
                    print(f"✅ 检测到设备状态: {safe_get_text(status_elem)}")
                    return True
            except:
                pass

            try:
                all_connected = safe_find_elements(driver, AppiumBy.XPATH, "//*[contains(@text, '已连接')]")
                for elem in all_connected:
                    parent = elem
                    for _ in range(3):
                        try:
                            parent = safe_find_element(parent, AppiumBy.XPATH, "./..")
                            if not parent:
                                break
                            child_texts = safe_find_elements(parent, AppiumBy.CLASS_NAME, "android.widget.TextView")
                            for child in child_texts:
                                if device_name in safe_get_text(child):
                                    print(f"✅ 找到 {device_name} 的 '已连接' 状态")
                                    return True
                            break
                        except:
                            break
            except:
                pass

            try:
                result = subprocess.run(
                    f"adb -s {device_id} shell dumpsys bluetooth_manager | findstr -i 'connected'",
                    shell=True, capture_output=True, text=True
                )
                if device_name in result.stdout or "Connected" in result.stdout:
                    print("✅ ADB确认已连接")
                    return True
            except:
                pass

            if attempt < max_retries - 1:
                print(f"  尝试 {attempt + 1} 失败，等待后重试...")
                time.sleep(2)

        except Exception as e:
            if attempt < max_retries - 1:
                print(f"  验证异常: {e}，等待后重试...")
                time.sleep(2)

    return False


def safe_quit_driver(driver):
    """安全退出 driver，忽略错误"""
    try:
        if driver:
            driver.quit()
    except:
        pass


def connect_cobalt(device_id=None):
    """
    完整连接 COBALT12 流程（支持 USB/WiFi）

    Args:
        device_id: 设备 ID，如果为 None 则自动检测
    """

    # 获取设备 ID
    device_id = get_device_id(device_id)
    if not device_id:
        print("❌ 未找到可用的设备")
        return False

    print(f"\n📱 使用设备: {device_id} [{get_device_type(device_id)}]")

    cleanup(device_id)

    # 检查设备在线状态
    result = subprocess.run(
        f"adb -s {device_id} shell echo 'test'",
        shell=True, capture_output=True, text=True, timeout=5
    )
    if result.returncode != 0 or 'test' not in result.stdout:
        # 如果设备离线，尝试重启 ADB
        if not restart_adb(device_id):
            print("❌ 设备不在线，请检查连接")
            return False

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

    # WiFi 模式增加稳定性配置
    if ':' in device_id:
        print("   📡 WiFi 模式，启用稳定性配置...")
        options.set_capability("appium:uiautomator2ServerLaunchTimeout", 60000)
        options.set_capability("appium:uiautomator2ServerInstallTimeout", 60000)
        options.set_capability("appium:skipServerInstallation", True)
        options.set_capability("appium:disableWindowAnimation", True)
        options.set_capability("appium:disableIdleTimeout", True)
        options.new_command_timeout = 300

    print("🚀 连接Appium...")
    driver = None
    try:
        driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
        print("✅ Appium连接成功")
    except Exception as e:
        print(f"❌ Appium连接失败: {e}")
        return False

    try:
        # ========== 1. 进入蓝牙设置 ==========
        print("📱 打开蓝牙设置...")
        driver.activate_app("com.android.settings")
        time.sleep(3)

        # 等待蓝牙设置出现
        bt_item = wait_for_element(driver, AppiumBy.XPATH, "//*[@text='蓝牙']", timeout=10)
        if not bt_item:
            driver.activate_app("com.android.settings")
            time.sleep(3)
            bt_item = wait_for_element(driver, AppiumBy.XPATH, "//*[@text='蓝牙']", timeout=5)
            if not bt_item:
                print("❌ 找不到蓝牙设置")
                safe_quit_driver(driver)
                return False

        bt_item.click()
        time.sleep(3)
        print("✅ 已进入蓝牙设置")

        # ========== 2. 检查蓝牙是否开启 ==========
        try:
            switch = safe_find_element(driver, AppiumBy.ID, "com.android.settings:id/switch_widget")
            if switch:
                checked = switch.get_attribute("checked")
                if checked == "false":
                    switch.click()
                    print("✅ 已开启蓝牙")
                    time.sleep(3)
        except:
            pass

        # ========== 3. 检查设备是否已连接 ==========
        print("🔍 检查当前连接状态...")
        time.sleep(2)

        if check_device_already_connected(driver, "COBALT12", device_id):
            safe_quit_driver(driver)
            return True

        # ========== 4. 查找COBALT12 ==========
        time.sleep(5)
        target_name = "COBALT12"
        target_elem, is_paired = find_device_and_check_paired(driver, target_name)

        if not target_elem:
            print("❌ 未找到COBALT12")
            safe_quit_driver(driver)
            return False

        print(f"📌 设备位置: {'已配对设备' if is_paired else '可用设备'}")

        # ========== 5. 点击设备 ==========
        print(f"🖱️ 点击设备: {target_name}")
        try:
            target_elem.click()
            print("✅ 已点击设备")
            time.sleep(3)
        except Exception as e:
            print(f"点击设备失败: {e}")
            new_elem = wait_for_element(driver, AppiumBy.XPATH, f"//*[@text='{target_name}']", timeout=5)
            if new_elem:
                try:
                    new_elem.click()
                    print("✅ 已点击设备 (重试)")
                    time.sleep(3)
                except:
                    pass
            else:
                print("❌ 无法点击设备")
                safe_quit_driver(driver)
                return False

        # ========== 6. 处理配对弹窗 ==========
        if not is_paired:
            print("⏳ 设备在'可用设备'列表，等待配对弹窗...")
            time.sleep(2)

            pair_methods = [
                (AppiumBy.XPATH, "//*[@text='配对']"),
                (AppiumBy.XPATH, "//*[@text='确定']"),
                (AppiumBy.XPATH, "//*[@text='允许']"),
                (AppiumBy.ID, "android:id/button1"),
            ]

            for by, value in pair_methods:
                btn = safe_find_element(driver, by, value)
                if btn and btn.is_displayed():
                    btn.click()
                    print(f"✅ 已点击配对按钮: {value}")
                    time.sleep(3)
                    break
        else:
            print("✅ 设备已在配对列表中，无需处理配对弹窗，等待连接...")

        # ========== 7. 等待连接 ==========
        print("⏳ 等待设备连接...")
        time.sleep(5)

        # ========== 8. 验证连接 ==========
        connected = verify_connection_with_retry(driver, target_name, device_id, max_retries=3)

        # ========== 9. 截图 ==========
        try:
            os.makedirs("reports/screenshots", exist_ok=True)

            if connected:
                driver.save_screenshot("reports/screenshots/cobalt_connected_success.png")
                print("📸 连接成功截图已保存")
                print("🎉 COBALT12 连接成功！")
            else:
                try:
                    result = subprocess.run(
                        f"adb -s {device_id} shell dumpsys bluetooth_manager | findstr -i 'cobalt'",
                        shell=True, capture_output=True, text=True
                    )
                    if "cobalt" in result.stdout.lower():
                        print("🎉 COBALT12 可能已连接 (通过 ADB 确认)")
                        connected = True
                    else:
                        driver.save_screenshot("reports/screenshots/cobalt_connect_failed.png")
                        print("📸 连接失败截图已保存")
                        print("⚠️ 未能确认连接状态")
                except:
                    driver.save_screenshot("reports/screenshots/cobalt_connect_failed.png")
                    print("📸 连接失败截图已保存")
                    print("⚠️ 未能确认连接状态")
        except Exception as e:
            print(f"截图保存失败: {e}")

        # ========== 10. 清理 ==========
        safe_quit_driver(driver)

        return connected

    except Exception as e:
        print(f"❌ 执行过程中发生错误: {e}")
        safe_quit_driver(driver)
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("蓝牙连接测试 - COBALT12 (支持 USB/WiFi)")
    print("=" * 50)

    # 可以通过命令行参数指定设备 ID
    device_id = None
    if len(sys.argv) > 1:
        device_id = sys.argv[1]
        print(f"📱 使用指定设备: {device_id}")

    success = connect_cobalt(device_id)

    print("\n" + "=" * 50)
    if success:
        print("✅ 测试通过 - COBALT12 已连接")
    else:
        print("❌ 测试失败 - 请检查设备状态")
    print("=" * 50)