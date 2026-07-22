# analyze_page.py
"""分析当前页面，找出可用的元素"""
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
import time

options = UiAutomator2Options()
options.platform_name = "Android"
options.device_name = "Android"
options.automation_name = "UiAutomator2"
options.app_package = "com.android.settings"
options.app_activity = ".Settings"

driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
time.sleep(3)

print("=" * 60)
print("当前页面元素分析")
print("=" * 60)

# 方法1：查找所有可点击元素
print("\n🔍 查找所有可点击的元素...")
clickable_elements = driver.find_elements(AppiumBy.XPATH, "//*[@clickable='true']")
print(f"找到 {len(clickable_elements)} 个可点击元素:")
for i, elem in enumerate(clickable_elements[:10]):  # 只显示前10个
    try:
        text = elem.text or "无文本"
        resource_id = elem.get_attribute("resource-id") or "无ID"
        content_desc = elem.get_attribute("content-desc") or "无描述"
        print(f"  {i+1}. 文本:'{text}', ID:{resource_desc}，描述:'{content_desc}'")
    except:
        pass

# 方法2：查找所有输入框
print("\n✏️ 查找所有输入框...")
inputs = driver.find_elements(AppiumBy.XPATH, "//android.widget.EditText")
print(f"找到 {len(inputs)} 个输入框")

# 方法3：保存完整页面信息
print("\n💾 保存详细页面信息...")
with open("page_detail.xml", "w", encoding="utf-8") as f:
    f.write(driver.page_source)
print("已保存到 page_detail.xml")

# 方法4：截图
driver.save_screenshot("current_screen.png")
print("已截图保存到 current_screen.png")

driver.quit()
print("\n✅ 分析完成，请查看生成的文件")