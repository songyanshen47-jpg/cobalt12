# test_auto_open_settings.py
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# 1. 连接设备（不指定应用）
options = UiAutomator2Options()
options.platform_name = "Android"
options.device_name = "Android"
options.automation_name = "UiAutomator2"
# 关键：不指定 app_package 和 app_activity，保持当前桌面

print("正在连接设备...")
driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
wait = WebDriverWait(driver, 10)

# 2. 返回桌面（确保在桌面）
driver.press_keycode(3)  # 3 = HOME 键
time.sleep(1)
print("已返回桌面")

# 3. 查找并打开设置应用
print("正在查找设置应用...")

# 方法1：通过应用名称查找（推荐）
try:
    # 根据你的手机语言，使用"设置"或"Settings"
    settings_app = wait.until(
        EC.element_to_be_clickable((AppiumBy.XPATH, "//*[@text='设置' or @text='Settings']"))
    )
    settings_app.click()
    print("✅ 通过应用名称打开设置")
except:
    # 方法2：通过包名查找（备用）
    try:
        driver.activate_app("com.android.settings")
        print("✅ 通过包名打开设置")
    except:
        # 方法3：通过 ADB 命令启动
        driver.execute_script('mobile: shell', {
            'command': 'am start -a android.settings.SETTINGS'
        })
        print("✅ 通过 ADB 命令打开设置")

time.sleep(2)

# 4. 现在已经在设置页面了，继续你的测试
print("\n当前页面:", driver.current_activity)

# 查找搜索按钮
try:
    search_btn = wait.until(
        EC.element_to_be_clickable((AppiumBy.XPATH, "//*[contains(@resource-id, 'search')]"))
    )
    search_btn.click()
    print("✅ 点击搜索按钮")

    # 输入搜索内容
    search_input = wait.until(
        EC.visibility_of_element_located((AppiumBy.ID, "android:id/search_src_text"))
    )
    search_input.send_keys("WLAN")
    print("✅ 输入完成")

except Exception as e:
    print(f"操作失败: {e}")

time.sleep(2)
driver.quit()