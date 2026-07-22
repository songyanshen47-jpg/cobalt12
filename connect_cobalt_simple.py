"""完整版 - 连接COBALT12蓝牙设备（含配对确认）"""

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import subprocess


def cleanup():
    """清理残留进程"""
    subprocess.run("adb -s 8KE0219604011442 shell am force-stop io.appium.uiautomator2.server", shell=True, capture_output=True)
    subprocess.run("adb -s 8KE0219604011442 shell am force-stop io.appium.uiautomator2.server.test", shell=True, capture_output=True)
    time.sleep(2)


def connect_cobalt():
    """完整连接COBALT12流程"""

    cleanup()

    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = "8KE0219604011442"
    options.udid = "8KE0219604011442"
    options.platform_version = "10"
    options.automation_name = "UiAutomator2"
    options.no_reset = True
    options.auto_grant_permissions = True
    options.new_command_timeout = 180
    options.system_port = 8201

    print("🚀 连接Appium...")
    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    wait = WebDriverWait(driver, 15)
    print("✅ Appium连接成功")

    # ========== 1. 进入蓝牙设置 ==========
    driver.activate_app("com.android.settings")
    time.sleep(2)

    bt_item = driver.find_element(AppiumBy.XPATH, "//*[@text='蓝牙']")
    bt_item.click()
    time.sleep(2)
    print("✅ 已进入蓝牙设置")

    # ========== 2. 检查蓝牙是否开启 ==========
    try:
        switch = driver.find_element(AppiumBy.ID, "com.android.settings:id/switch_widget")
        if switch.get_attribute("checked") == "false":
            switch.click()
            print("✅ 已开启蓝牙")
            time.sleep(2)
    except:
        pass

    # ========== 3. 检查设备是否已连接 ==========
    print("🔍 检查当前连接状态...")

    # 查找是否已显示"已连接"
    connected_elements = driver.find_elements(AppiumBy.XPATH, "//*[contains(@text, '已连接')]")
    for elem in connected_elements:
        try:
            # 查找同级或父级的设备名
            parent = elem.find_element(AppiumBy.XPATH, "./..")
            texts = parent.find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")
            for t in texts:
                if "COBALT" in t.text:
                    print(f"✅ COBALT12 已连接！")
                    driver.quit()
                    return True
        except:
            pass

    # ========== 4. 查找COBALT12 ==========
    print("🔍 查找COBALT12...")
    target_found = False

    for scroll_attempt in range(6):
        # 获取所有可见文本
        elements = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")

        for elem in elements:
            text = elem.text or ""
            if "COBALT" in text:
                print(f"🎯 找到: {text}")
                elem.click()
                target_found = True
                time.sleep(2)
                break

        if target_found:
            break

        # 向上滑动继续查找
        print(f"  滑动第 {scroll_attempt + 1} 次...")
        size = driver.get_window_size()
        driver.swipe(size['width']//2, int(size['height']*0.8),
                     size['width']//2, int(size['height']*0.2), 300)
        time.sleep(1)

    if not target_found:
        print("❌ 未找到COBALT12")
        driver.quit()
        return False

    # ========== 5. 处理配对弹窗 ==========
    print("⏳ 等待配对弹窗...")
    time.sleep(10)

    # 检查是否出现配对弹窗
    pair_handled = False
    pair_methods = [
        (AppiumBy.XPATH, "//*[@text='配对']"),
        (AppiumBy.XPATH, "//*[@text='确定']"),
        (AppiumBy.XPATH, "//*[@text='允许']"),
        (AppiumBy.XPATH, "//android.widget.Button[@text='配对']"),
        (AppiumBy.ID, "android:id/button1"),
    ]

    for by, value in pair_methods:
        try:
            btn = driver.find_element(by, value)
            if btn.is_displayed():
                btn.click()
                print(f"✅ 已点击配对按钮: {value}")
                pair_handled = True
                time.sleep(3)
                break
        except:
            continue

    if not pair_handled:
        print("⚠️ 未检测到配对弹窗，可能已配对或无需配对")

    # ========== 6. 验证连接状态 ==========
    print("🔍 验证连接状态...")
    time.sleep(3)

    # 方法1：检查UI上的"已连接"状态
    connected = False
    elements = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")
    for elem in elements:
        text = elem.text or ""
        if "COBALT" in text:
            # 检查附近的"已连接"文本
            try:
                parent = elem.find_element(AppiumBy.XPATH, "./..")
                status_elems = parent.find_elements(AppiumBy.XPATH,
                    ".//*[contains(@text, '已连接')]")
                if status_elems:
                    connected = True
                    print(f"✅ COBALT12 已连接 (UI确认)")
                    break
            except:
                pass

    # 方法2：检查是否出现"已连接"文本
    if not connected:
        connected_elems = driver.find_elements(AppiumBy.XPATH, "//*[contains(@text, '已连接')]")
        if connected_elems:
            connected = True
            print("✅ 检测到'已连接'状态")

    # 方法3：通过ADB检查
    if not connected:
        try:
            result = subprocess.run(
                "adb -s 8KE0219604011442 shell dumpsys bluetooth_manager | findstr Connected",
                shell=True, capture_output=True, text=True
            )
            if "COBALT" in result.stdout or "Connected" in result.stdout:
                connected = True
                print("✅ ADB确认已连接")
        except:
            pass

    # ========== 7. 截图记录 ==========
    if connected:
        driver.save_screenshot("reports/screenshots/cobalt_connected_success.png")
        print("📸 连接成功截图已保存")
        print("🎉 COBALT12 连接成功！")
    else:
        driver.save_screenshot("reports/screenshots/cobalt_connect_failed.png")
        print("📸 连接失败截图已保存")
        print("⚠️ 未能确认连接状态")

    time.sleep(2)
    driver.quit()
    return connected


def check_connection_status():
    """独立检查连接状态"""
    print("\n📋 检查连接状态...")
    try:
        result = subprocess.run(
            "adb -s 8KE0219604011442 shell dumpsys bluetooth_manager | findstr -i 'cobalt\\|connected'",
            shell=True, capture_output=True, text=True
        )
        if result.stdout:
            print(f"   {result.stdout.strip()}")
        else:
            print("   无连接信息")
    except:
        pass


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