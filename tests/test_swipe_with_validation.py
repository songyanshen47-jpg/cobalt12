# test_swipe_with_validation.py
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

options = UiAutomator2Options()
options.platform_name = "Android"
options.device_name = "Android"
options.automation_name = "UiAutomator2"

driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
wait = WebDriverWait(driver, 10)

# 返回主页
driver.press_keycode(3)
time.sleep(1)

# 获取滑动前的屏幕信息
print("滑动前的页面特征:")
# 可以记录某个特定元素是否存在
before_elements = driver.find_elements(AppiumBy.XPATH, "//*[@clickable='true']")
print(f"  可点击元素数量: {len(before_elements)}")
driver.save_screenshot("before_swipe.png")

# 执行滑动
def swipe_left(driver, duration=300):
    size = driver.get_window_size()
    end_x = size['width'] * 0.2
    start_x = size['width'] * 0.8
    y = size['height'] * 0.5
    driver.swipe(start_x, y, end_x, y, duration)

print("\n执行第1次向右滑动...")
swipe_left(driver)
time.sleep(1)

print("执行第2次向右滑动...")
swipe_left(driver)
time.sleep(1)

# 获取滑动后的屏幕信息
print("\n滑动后的页面特征:")
after_elements = driver.find_elements(AppiumBy.XPATH, "//*[@clickable='true']")
print(f"  可点击元素数量: {len(after_elements)}")
driver.save_screenshot("after_swipe.png")

# 验证是否成功进入目标页面
# 根据你的应用，检查特定的元素
try:
    # 示例：检查是否存在某个只有目标页面才有的元素
    target_element = driver.find_element(AppiumBy.XPATH, "//*[@text='你的目标文字']")
    print("✅ 成功进入目标导航页面")
except:
    print("⚠️ 未检测到目标页面特征元素")

# 可以再滑动回去（向左滑动）
print("\n执行向左滑动返回...")
start_x = driver.get_window_size()['width'] * 0.8
end_x = driver.get_window_size()['width'] * 0.2
y = driver.get_window_size()['height'] * 0.5
driver.swipe(start_x, y, end_x, y, 300)
time.sleep(1)

driver.quit()