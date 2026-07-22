# test_swipe_navigation.py
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# 连接设备
options = UiAutomator2Options()
options.platform_name = "Android"
options.device_name = "Android"
options.automation_name = "UiAutomator2"

driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
wait = WebDriverWait(driver, 10)

# 返回主页
driver.press_keycode(3)  # HOME键
print("✅ 已返回主页")
time.sleep(1)

# 获取屏幕尺寸（用于计算滑动坐标）
size = driver.get_window_size()
width = size['width']
height = size['height']

print(f"屏幕尺寸: {width} x {height}")

def swipe_right_to_left(duration=300):
    """从左向右滑动"""
    end_x = width * 0.2   # 从左边缘 20% 处开始
    start_x = width * 0.8     # 到右边缘 80% 处结束
    y = height * 0.5        # 屏幕中间高度
    driver.swipe(start_x, y, end_x, y, duration)
    print(f"  已向右滑动 (从 {start_x:.0f} 到 {end_x:.0f})")

# 执行两次向右滑动
print("\n开始执行滑动导航测试...")
for i in range(1, 3):
    print(f"\n第 {i} 次向右滑动:")
    swipe_right_to_left()
    time.sleep(1)  # 等待动画完成

print("\n✅ 已完成两次向右滑动")

# 验证滑动后的结果（根据你的实际需求修改）
print(f"\n当前页面信息:")
print(f"  当前包名: {driver.current_package}")
print(f"  当前Activity: {driver.current_activity}")

# 可选：截图保存当前页面
driver.save_screenshot(f"after_swipe_{i}.png")
print("📸 已保存截图")

driver.quit()