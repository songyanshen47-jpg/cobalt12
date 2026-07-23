# -*- coding: utf-8 -*-
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import time
import subprocess
import os
import re
import sys
from datetime import datetime


def get_connected_devices() -> list:
    """获取所有已连接的设备"""
    result = subprocess.run("adb devices", shell=True, capture_output=True, text=True)
    devices = []
    lines = result.stdout.strip().split('\n')[1:]
    for line in lines:
        if line.strip() and 'device' in line and 'offline' not in line:
            device_id = line.split('\t')[0].strip()
            devices.append(device_id)
    return devices


def safe_find_element(driver, by, value, timeout=5, default=None):
    """安全查找元素"""
    try:
        return driver.find_element(by, value)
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
                print("   ❌ 无法获取 IP")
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
    """获取可用的设备 ID"""
    if device_id:
        result = subprocess.run(
            f"adb -s {device_id} shell echo 'test'",
            shell=True, capture_output=True, text=True, timeout=3
        )
        if result.returncode == 0 and 'test' in result.stdout:
            return device_id

    devices = get_connected_devices()
    if devices:
        print(f"📱 使用设备: {devices[0]}")
        return devices[0]

    print("📱 未检测到设备，尝试 WiFi 连接...")
    wifi_device = auto_connect_wifi()
    if wifi_device:
        return wifi_device

    return None


def cleanup(device_id=None):
    """清理残留进程"""
    if device_id:
        subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server", shell=True,
                       capture_output=True)
        subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server.test", shell=True,
                       capture_output=True)
    time.sleep(2)


def restart_uiautomator(device_id):
    """重启 UiAutomator2 服务"""
    print("   🔄 重启 UiAutomator2...")
    subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server", shell=True, capture_output=True)
    subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server.test", shell=True, capture_output=True)
    time.sleep(3)

    subprocess.run(f"adb -s {device_id} shell am start -n com.tonwel.cobalt/.MainActivity", shell=True, capture_output=True)
    time.sleep(2)
    print("   ✅ UiAutomator2 已重启")


def find_element_with_timeout(driver, by, value, timeout=5):
    """带超时的元素查找，不会卡死"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            element = driver.find_element(by, value)
            if element:
                return element
        except:
            pass

        try:
            driver.current_activity
        except:
            return None

        time.sleep(0.3)
    return None


def find_elements_with_timeout(driver, by, value, timeout=5):
    """带超时的元素列表查找"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            elements = driver.find_elements(by, value)
            if elements:
                return elements
        except:
            pass

        try:
            driver.current_activity
        except:
            return []

        time.sleep(0.3)
    return []


def wait_for_element_safe(driver, by, value, timeout=10, device_id=None):
    """安全等待元素出现，不会卡死"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            element = find_element_with_timeout(driver, by, value, timeout=2)
            if element:
                return element
        except:
            pass

        try:
            driver.current_activity
        except Exception as e:
            print(f"   ⚠️ UiAutomator2 可能已崩溃，正在重启...")
            if device_id:
                restart_uiautomator(device_id)
            time.sleep(2)
            continue

        time.sleep(0.5)

    return None


def wait_for_any_element_safe(driver, locators, timeout=120, device_id=None):
    """安全等待多个定位器中的任意一个出现"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        for desc, by, value in locators:
            try:
                element = find_element_with_timeout(driver, by, value, timeout=1)
                if element:
                    return element, desc
            except:
                pass

        try:
            driver.current_activity
        except Exception as e:
            print(f"   ⚠️ UiAutomator2 可能已崩溃，正在重启...")
            if device_id:
                restart_uiautomator(device_id)
            time.sleep(2)
            continue

        time.sleep(0.5)
    return None, None


def verify_cobalt_title(driver, timeout=5):
    """
    验证当前页面标题是否为 "Cobalt"
    返回: True/False
    """
    print("\n🔍 验证页面标题...")
    try:
        title_elem = driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/tv_nav_title")
        if title_elem:
            title_text = title_elem.text or ""
            print(f"   📌 标题文本: '{title_text}'")
            if "Cobalt" in title_text:
                print("   ✅ 标题验证通过 (Cobalt)")
                return True
            else:
                print(f"   ⚠️ 标题不是 Cobalt: '{title_text}'")
                return False
    except Exception as e:
        print(f"   ❌ 获取标题失败: {e}")
        return False


def check_and_output_app_info(driver):
    """
    点击顶部栏左侧按钮，检查并输出 App Version 和 Change Language 信息
    返回: True/False
    """
    print("\n" + "=" * 60)
    print("📱 检查 App 信息")
    print("=" * 60)

    try:
        # 步骤1: 查找并点击顶部栏左侧按钮
        print("\n🔍 查找顶部栏左侧按钮...")
        left_btn = driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_nav_left")
        if not left_btn:
            print("❌ 找不到左侧按钮")
            return False

        print("🖱️ 点击左侧按钮...")
        left_btn.click()
        time.sleep(2)
        print("✅ 已点击左侧按钮")

        # 步骤2: 查找 App Version 信息
        print("\n🔍 查找 App Version 信息...")
        version_elem = driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/tv_version_msg")
        if version_elem:
            version_text = version_elem.text or ""
            print(f"   📌 App Version: {version_text}")
        else:
            print("   ⚠️ 未找到版本信息")

        # 步骤3: 查找 Change Language 信息
        print("\n🔍 查找 Change Language 信息...")
        lang_elem = driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/tv_change_language")
        if lang_elem:
            lang_text = lang_elem.text or ""
            print(f"   📌 Change Language: {lang_text}")
        else:
            print("   ⚠️ 未找到语言信息")

        # 步骤4: 查找当前语言
        lang_value_elem = driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/tv_language")
        if lang_value_elem:
            lang_value = lang_value_elem.text or ""
            print(f"   📌 Current Language: {lang_value}")

        # 步骤5: 再次点击左侧按钮关闭弹窗
        print("\n🖱️ 再次点击左侧按钮关闭弹窗...")
        left_btn = driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_nav_left")
        left_btn.click()
        time.sleep(2)
        print("✅ 弹窗已关闭")

        print("\n" + "=" * 60)
        print("✅ App 信息检查完成")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"❌ 检查 App 信息失败: {e}")
        return False


def find_device_card_and_connect(driver, device_name="COBALT 12", timeout=30, device_id=None):
    """
    查找设备卡片，然后点击该卡片内的 Connect 按钮
    """
    print(f"\n🔍 查找设备卡片: {device_name}...")

    start_time = time.time()

    while time.time() - start_time < timeout:
        try:
            # 查找所有设备卡片
            cards = driver.find_elements(AppiumBy.ID, "com.tonwel.cobalt:id/layout_available_device")

            if not cards:
                cards = driver.find_elements(AppiumBy.XPATH,
                    "//android.widget.RelativeLayout[@resource-id='com.tonwel.cobalt:id/layout_available_device']")

            if not cards:
                print(f"   ⏳ 未找到设备卡片，等待中...")
                time.sleep(1)
                continue

            print(f"   📋 找到 {len(cards)} 个设备卡片")

            # 遍历卡片查找目标设备
            for i, card in enumerate(cards):
                try:
                    text_elements = card.find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")
                    card_texts = []
                    for te in text_elements:
                        try:
                            text = te.text or ""
                            if text:
                                card_texts.append(text)
                        except:
                            pass

                    if device_name in ' '.join(card_texts):
                        print(f"   ✅ 找到设备卡片 [{i+1}]: {card_texts}")

                        # 在卡片内查找 Connect 按钮
                        connect_btn = card.find_elements(
                            AppiumBy.ID,
                            "com.tonwel.cobalt:id/tv_available_device_connect"
                        )

                        if not connect_btn:
                            connect_btn = card.find_elements(
                                AppiumBy.XPATH,
                                ".//*[@text='Connect']"
                            )

                        if connect_btn:
                            print(f"   ✅ 找到 Connect 按钮，准备点击...")
                            connect_btn[0].click()
                            print("   ✅ Connect 按钮已点击")
                            return True
                        else:
                            print(f"   ⚠️ 卡片内未找到 Connect 按钮")
                            try:
                                card.click()
                                print("   ⚠️ 尝试点击卡片本身")
                                return True
                            except:
                                pass

                except Exception as e:
                    print(f"   ⚠️ 处理卡片时出错: {e}")
                    continue

            print(f"   ⏳ 未找到包含 '{device_name}' 的卡片，等待中...")
            time.sleep(1)

        except Exception as e:
            print(f"   ⚠️ 查找卡片时出错: {e}")
            time.sleep(1)
            continue

    print(f"❌ 超时 {timeout} 秒，未找到设备卡片或 Connect 按钮")
    return False


def is_connect_success_packet(data: str) -> bool:
    """判断是否为连接成功的数据包"""
    data = data.upper().replace(' ', '')
    success_patterns = [r'44670201FF']
    for pattern in success_patterns:
        if pattern in data:
            return True
    return False


def monitor_logcat_for_connection(device_id: str, timeout: int = 30) -> bool:
    """监听 logcat 等待连接成功信号"""
    print(f"\n📡 开始监听蓝牙数据，等待连接成功信号（超时 {timeout} 秒）...")
    print("   预期数据包: 44670201FF...")

    subprocess.run(f"adb -s {device_id} logcat -c", shell=True, capture_output=True)

    start_time = time.time()
    detected_packets = []

    try:
        while (time.time() - start_time) < timeout:
            result = subprocess.run(
                f"adb -s {device_id} logcat -d -v time",
                shell=True, capture_output=True,
                timeout=5
            )

            try:
                output = result.stdout.decode('utf-8', errors='ignore')
            except:
                try:
                    output = result.stdout.decode('gbk', errors='ignore')
                except:
                    output = result.stdout.decode('latin-1', errors='ignore')

            if output:
                lines = output.split('\n')
                hex_pattern = r'[0-9A-F]{14,}'

                for line in lines:
                    matches = re.findall(hex_pattern, line.upper())
                    for match in matches:
                        if is_connect_success_packet(match):
                            timestamp = datetime.now().strftime("%H:%M:%S")
                            print(f"   ✅ [{timestamp}] 检测到连接成功信号: {match[:30]}...")
                            detected_packets.append(match)

                            if len(detected_packets) >= 2:
                                print(f"\n🎉 检测到 {len(detected_packets)} 个连接成功数据包，确认连接成功！")
                                return True

            subprocess.run(f"adb -s {device_id} logcat -c", shell=True, capture_output=True)
            time.sleep(0.5)

        if detected_packets:
            print(f"\n⚠️ 检测到 {len(detected_packets)} 个数据包，但不足以确认连接成功")
        else:
            print(f"\n❌ 超时 {timeout} 秒，未检测到连接成功数据包")

        return False

    except KeyboardInterrupt:
        print("\n⏹️ 监听被用户中断")
        return False
    except Exception as e:
        print(f"❌ 监听异常: {e}")
        return False


def click_scan_and_connect(device_id=None, scan_timeout=120, connect_timeout=30):
    """点击 Scan 按钮，等待扫描结果，自动连接"""

    device_id = get_device_id(device_id)
    if not device_id:
        print("❌ 未找到可用的设备")
        return False

    print(f"\n📱 使用设备: {device_id}")

    cleanup(device_id)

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

    print("=" * 60)
    print("🔍 Cobalt 设备扫描与连接")
    print("=" * 60)

    print("\n🚀 连接 Appium...")
    driver = None
    try:
        driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
        print("✅ Appium 连接成功")
    except Exception as e:
        print(f"❌ Appium 连接失败: {e}")
        return False

    try:
        # ========== 1. 启动 Cobalt 应用 ==========
        print("\n📱 启动 Cobalt 应用...")
        driver.activate_app("com.tonwel.cobalt")
        time.sleep(3)
        print("✅ 应用已启动")

        # ========== 2. 检查蓝牙 ==========
        print("\n🔍 检查蓝牙状态...")
        try:
            result = subprocess.run(
                f"adb -s {device_id} shell settings get global bluetooth_on",
                shell=True, capture_output=True, text=True
            )
            if result.stdout.strip() != "1":
                print("   ⚠️ 蓝牙未开启，正在开启...")
                subprocess.run(
                    f"adb -s {device_id} shell settings put global bluetooth_on 1",
                    shell=True, capture_output=True
                )
                time.sleep(3)
                print("   ✅ 蓝牙已开启")
            else:
                print("   ✅ 蓝牙已开启")
        except:
            pass

        # ========== 3. 等待页面加载 ==========
        print("\n⏳ 等待页面加载...")
        time.sleep(2)

        # ========== 4. 查找 Scan 按钮 ==========
        print("\n🔍 查找 Scan 按钮...")

        scan_locators = [
            ("Scan按钮框", AppiumBy.ID, "com.tonwel.cobalt:id/btn_scan"),
            ("Scan文本", AppiumBy.ID, "com.tonwel.cobalt:id/tv_scan"),
            ("Scan文本(XPath)", AppiumBy.XPATH, "//*[@text='Scan']"),
        ]

        scan_btn, found_desc = wait_for_any_element_safe(driver, scan_locators, timeout=30, device_id=device_id)

        if scan_btn:
            print(f"   ✅ 找到 Scan 按钮 ({found_desc})")
        else:
            print("❌ 找不到 Scan 按钮")
            return False

        # ========== 5. 点击 Scan ==========
        print("🖱️ 点击 Scan 按钮...")
        try:
            scan_btn.click()
            print("✅ Scan 按钮已点击，开始扫描...")
        except Exception as e:
            print(f"❌ 点击 Scan 按钮失败: {e}")
            return False

        # ========== 6. 等待扫描结果 ==========
        print(f"\n⏳ 等待扫描结果（最长 {scan_timeout} 秒）...")
        print("   (提示: 请确保 Cobalt 设备已开启 App Control)")

        wait_locators = [
            ("设备列表", AppiumBy.ID, "com.tonwel.cobalt:id/ListView_available_devices"),
            ("可用设备标题", AppiumBy.ID, "com.tonwel.cobalt:id/tv_available_device"),
            ("设备名称", AppiumBy.ID, "com.tonwel.cobalt:id/tv_device_name"),
            ("COBALT 设备", AppiumBy.XPATH, "//*[@text='COBALT 12']"),
            ("设备卡片", AppiumBy.ID, "com.tonwel.cobalt:id/layout_available_device"),
        ]

        found_element, found_desc = wait_for_any_element_safe(driver, wait_locators, timeout=scan_timeout,
                                                              device_id=device_id)

        if not found_element:
            print("\n" + "=" * 60)
            print("⚠️ 扫描超时：未发现可用设备")
            print("=" * 60)
            print("\n💡 请确保 Cobalt 设备已开启 App Control")
            return False

        print(f"\n✅ 扫描成功！找到元素: {found_desc}")

        # ========== 7. 【扫描完成后】验证页面标题 ==========
        print("\n" + "=" * 60)
        print("📱 验证扫描结果页面")
        print("=" * 60)

        # 等待页面稳定
        time.sleep(1)

        # 验证标题
        title_found = False
        try:
            title_elem = driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/tv_nav_title")
            if title_elem:
                title_text = title_elem.text or ""
                print(f"   📌 标题文本: '{title_text}'")
                if "Cobalt" in title_text:
                    print("   ✅ 标题验证通过 (Cobalt)")
                    title_found = True
                else:
                    print(f"   ⚠️ 标题不是 Cobalt: '{title_text}'")
        except Exception as e:
            print(f"   ⚠️ 获取标题失败: {e}")

        # ========== 8. 检查 App 信息 (点击左侧按钮) ==========
        print("\n" + "=" * 60)
        print("📱 检查 App 信息")
        print("=" * 60)

        app_info_success = check_and_output_app_info(driver)
        if not app_info_success:
            print("⚠️ App 信息检查失败，但继续执行连接...")

        # 等待页面回到扫描结果页
        time.sleep(2)

        # ========== 9. 查找设备卡片并点击 Connect ==========
        print("\n" + "=" * 60)
        print("🔗 开始连接设备...")
        print("=" * 60)

        connect_success = find_device_card_and_connect(
            driver,
            device_name="COBALT 12",
            timeout=30,
            device_id=device_id
        )

        if not connect_success:
            print("❌ 无法找到 COBALT 12 的 Connect 按钮")
            return False

        # ========== 10. 验证连接 ==========
        time.sleep(2)
        connected = monitor_logcat_for_connection(device_id, timeout=connect_timeout)

        # ========== 11. 结果 ==========
        if connected:
            print("\n" + "=" * 60)
            print("🎉 连接成功！Cobalt 设备已连接")
            print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("⚠️ 已点击 Connect，但未检测到连接成功信号")
            print("=" * 60)

        try:
            os.makedirs("reports/screenshots", exist_ok=True)
            driver.save_screenshot("reports/screenshots/connect_result.png")
            print("📸 截图已保存")
        except:
            pass

        return connected

    except KeyboardInterrupt:
        print("\n⏹️ 操作被用户中断")
        return False
    except Exception as e:
        print(f"❌ 执行失败: {e}")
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
    print("=" * 60)
    print("🔍 Cobalt 设备自动扫描与连接")
    print("=" * 60)
    print("\n💡 按 Ctrl+C 可随时停止程序")

    device = get_device_id()
    if device:
        print(f"\n📱 使用设备: {device}")
    else:
        print("\n❌ 未找到设备")
        exit(1)

    print("\n" + "-" * 60)

    success = click_scan_and_connect(
        device_id=device,
        scan_timeout=120,
        connect_timeout=30
    )

    print("\n" + "=" * 60)
    if success:
        print("✅ 测试通过 - 设备已连接")
    else:
        print("❌ 测试失败 - 请检查设备状态")
    print("=" * 60)