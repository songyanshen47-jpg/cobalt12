# test_list_and_open_apps.py
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

options = UiAutomator2Options()
options.platform_name = "Android"
options.device_name = "Android"
options.automation_name = "UiAutomator2"

driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
wait = WebDriverWait(driver, 10)

# 返回桌面
driver.press_keycode(3)
print("已返回桌面")

# 获取桌面上所有可点击的应用图标
print("正在扫描桌面应用...")
apps = driver.find_elements(AppiumBy.XPATH,
    "//*[@clickable='true' and (contains(@class, 'Widget') or contains(@class, 'Layout'))]")

print(f"找到 {len(apps)} 个可打开的应用：")
for i, app in enumerate(apps[:15]):  # 显示前15个
    try:
        app_name = app.get_attribute("content-desc") or app.text or "未知"
        print(f"  {i+1}. {app_name}")
    except:
        pass

# 查找并打开设置
print("\n正在查找并打开设置...")
try:
    settings = driver.find_element(AppiumBy.XPATH, "//*[@text='设置' or @text='Settings']")
    settings.click()
    print("✅ 已打开设置")
except:
    print("未找到设置应用，尝试通过包名打开...")
    driver.activate_app("com.android.settings")

driver.quit()