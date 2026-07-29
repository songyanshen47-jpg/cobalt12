import pytest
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
    """监听 bt_data 目录等待连接成功信号 (需提前运行 start_monitor.py)"""
    import os
    import json
    
    print(f"\n📡 开始读取 bt_data 目录，等待连接成功信号（超时 {timeout} 秒）...")
    print("   预期数据包: 44670201FF...")
    print("   ⚠️ 提示: 请确保你已经在后台运行了 start_monitor.py！")

    start_time = time.time()
    last_detected_count = 0
    
    json_files = [
        os.path.join(os.getcwd(), "bt_data", "notify_data.json"),
        os.path.join(os.getcwd(), "bt_data", "read_data.json"),
        os.path.join(os.getcwd(), "bt_data", "write_data.json")
    ]

    try:
        while (time.time() - start_time) < timeout:
            current_detected_count = 0
            
            for json_path in json_files:
                if os.path.exists(json_path):
                    try:
                        with open(json_path, 'r', encoding='utf-8') as f:
                            data_list = json.load(f)
                            for item in data_list:
                                raw = str(item.get('raw_data', '')).upper()
                                raw_line = str(item.get('raw_line', '')).upper()
                                if is_connect_success_packet(raw) or is_connect_success_packet(raw_line):
                                    current_detected_count += 1
                    except Exception:
                        # 文件可能正在被 start_monitor 写入，忽略 JSON 解析错误，下个循环再试
                        pass
            
            # 如果抓到了新的包，打印提示
            if current_detected_count > last_detected_count:
                new_found = current_detected_count - last_detected_count
                for _ in range(new_found):
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"   ✅ [{timestamp}] 在 bt_data 中检测到连接成功信号")
                last_detected_count = current_detected_count
            
            # 只要检测到 1 个预期包，立刻断言成功
            if last_detected_count >= 1:
                print(f"\n🎉 在 bt_data 中检测到了预期的连接成功数据包，确认连接成功！")
                return True
                
            time.sleep(0.5)

        if last_detected_count > 0:
            print(f"\n⚠️ 检测到 {last_detected_count} 个数据包，但不足以确认连接成功")
        else:
            print(f"\n❌ 超时 {timeout} 秒，未在 bt_data 中检测到连接成功数据包。")
            print("   👉 请检查: 1. 设备是否真的发出了暗号 2. start_monitor.py 是否正在后台运行")

        return False

    except Exception as e:
        print(f"   ❌ 读取 bt_data 时发生致命错误: {e}")
        return False

    except KeyboardInterrupt:
        print("\n⏹️ 监听被用户中断")
        return False
    except Exception as e:
        print(f"❌ 监听异常: {e}")
        return False

class TestCobaltScan:
    def test_scan_and_connect(self, driver, scan_timeout=120, connect_timeout=30):
        """点击 Scan 按钮，等待扫描结果，自动连接"""
        device_id = driver.capabilities.get("udid")
        print(f"\n📱 使用设备: {device_id}")

        print("=" * 60)
        print("🔍 Cobalt 设备扫描与连接")
        print("=" * 60)

        try:
            # ========== 1. 启动 Cobalt 应用 ==========
            print("\n📱 启动 Cobalt 应用...")
            driver.activate_app("com.tonwel.cobalt")
            time.sleep(3)
            print("✅ 应用已启动")

            # ========== 2. 检查蓝牙 ==========
            print("\n🔍 检查蓝牙状态...")
            try:
                # 跳转到系统蓝牙设置页面
                driver.activate_app("com.android.settings")
                time.sleep(3)
                
                # 等待蓝牙设置出现
                bt_item = wait_for_element(driver, AppiumBy.XPATH, "//*[@text='蓝牙']", timeout=10)
                if not bt_item:
                    driver.activate_app("com.android.settings")
                    time.sleep(3)
                    bt_item = wait_for_element(driver, AppiumBy.XPATH, "//*[@text='蓝牙']", timeout=5)
                    
                if bt_item:
                    bt_item.click()
                    time.sleep(3)
                    
                    # 检查蓝牙是否开启
                    switch = safe_find_element(driver, AppiumBy.ID, "com.android.settings:id/switch_widget")
                    if switch:
                        checked = switch.get_attribute("checked")
                        if checked == "false":
                            print("   ⚠️ 蓝牙未开启，正在开启...")
                            switch.click()
                            time.sleep(3)
                            print("   ✅ 蓝牙已开启")
                        else:
                            print("   ✅ 蓝牙已开启")
                    else:
                        print("   ⚠️ 找不到蓝牙开关组件，跳过检查")
                else:
                    print("   ❌ 找不到蓝牙设置项，跳过检查")
                    
                # 切回被测应用
                print("   🔙 返回 Cobalt 应用...")
                driver.activate_app("com.tonwel.cobalt")
                time.sleep(3)
            except Exception as e:
                print(f"   ❌ 检查蓝牙时发生错误: {e}")
                driver.activate_app("com.tonwel.cobalt")
                time.sleep(3)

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

            assert scan_btn, "找不到 Scan 按钮"
            print(f"   ✅ 找到 Scan 按钮 ({found_desc})")

            # ========== 5. 点击 Scan ==========
            print("🖱️ 点击 Scan 按钮...")
            scan_btn.click()
            print("✅ Scan 按钮已点击，开始扫描...")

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

            assert found_element, "扫描超时：未发现可用设备 (请确保 Cobalt 设备已开启 App Control)"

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

            assert connect_success, "无法找到 COBALT 12 的 Connect 按钮"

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

            assert connected, "未检测到连接成功信号"

        except Exception as e:
            pytest.fail(f"执行失败: {e}")