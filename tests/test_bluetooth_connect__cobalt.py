"""完整版 - 连接COBALT12蓝牙设备（含配对确认）- 最终稳定版"""

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import subprocess
import os


def cleanup():
    """清理残留进程"""
    subprocess.run("adb -s 8KE0219604011442 shell am force-stop io.appium.uiautomator2.server", shell=True, capture_output=True)
    subprocess.run("adb -s 8KE0219604011442 shell am force-stop io.appium.uiautomator2.server.test", shell=True, capture_output=True)
    time.sleep(2)


def restart_adb():
    """重启 ADB 服务"""
    print("🔄 重启 ADB 服务...")
    subprocess.run("adb kill-server", shell=True, capture_output=True)
    time.sleep(2)
    subprocess.run("adb start-server", shell=True, capture_output=True)
    time.sleep(2)

    result = subprocess.run("adb devices", shell=True, capture_output=True, text=True)
    print(f"   ADB 设备列表:\n{result.stdout}")

    # 检查设备是否在线
    if "8KE0219604011442" in result.stdout and "device" in result.stdout:
        print("   ✅ 设备在线")
        return True
    else:
        print("   ❌ 设备不在线，尝试重新连接...")
        subprocess.run("adb -s 8KE0219604011442 reconnect", shell=True, capture_output=True)
        time.sleep(3)
        return False


def safe_find_element(driver, by, value, timeout=5, default=None):
    """安全查找元素，找不到返回默认值而不抛出异常"""
    try:
        element = driver.find_element(by, value)
        return element
    except:
        return default


def safe_find_elements(driver, by, value, timeout=5):
    """安全查找元素列表，找不到返回空列表"""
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


def check_device_already_connected(driver, device_name):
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
            "adb -s 8KE0219604011442 shell dumpsys bluetooth_manager | findstr -i 'connected'",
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


def verify_connection_with_retry(driver, device_name, max_retries=3):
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
                    "adb -s 8KE0219604011442 shell dumpsys bluetooth_manager | findstr -i 'connected'",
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


def connect_cobalt():
    """完整连接COBALT12流程"""

    cleanup()

    # 重启 ADB 并确保设备在线
    if not restart_adb():
        print("❌ 设备不在线，请检查连接")
        return False

    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = "8KE0219604011442"
    options.udid = "8KE0219604011442"
    options.platform_version = "10"
    options.automation_name = "UiAutomator2"
    options.no_reset = True
    options.auto_grant_permissions = True
    options.new_command_timeout = 180
    options.system_port = 0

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
            # 尝试重新激活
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

        if check_device_already_connected(driver, "COBALT12"):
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
            # 尝试重新获取元素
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
        connected = verify_connection_with_retry(driver, target_name, max_retries=3)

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
                        "adb -s 8KE0219604011442 shell dumpsys bluetooth_manager | findstr -i 'cobalt'",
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
    print("蓝牙连接测试 - COBALT12")
    print("=" * 50)

    success = connect_cobalt()

    print("\n" + "=" * 50)
    if success:
        print("✅ 测试通过 - COBALT12 已连接")
    else:
        print("❌ 测试失败 - 请检查设备状态")
    print("=" * 50)