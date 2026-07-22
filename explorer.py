# explorer.py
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

print("正在连接手机并启动'设置'...")
driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
time.sleep(3)  # 等待页面完全加载

print("\n当前页面所有可点击的元素（前20个）：")
print("-" * 60)

# 查找页面上所有可点击的元素
clickable_elements = driver.find_elements(AppiumBy.XPATH, "//*[@clickable='true']")

if not clickable_elements:
    print("页面暂无可点击元素？尝试查找所有元素...")
    # 如果没有可点击元素，就找所有元素
    clickable_elements = driver.find_elements(AppiumBy.XPATH, "//*")

print(f"共找到 {len(clickable_elements)} 个元素，显示前20个：\n")

for i, elem in enumerate(clickable_elements[:20]):
    try:
        # 提取元素的几个关键属性
        elem_id = elem.get_attribute("resource-id")
        elem_text = elem.text
        elem_desc = elem.get_attribute("content-desc")
        elem_class = elem.tag_name

        # 只显示有用的信息
        info = elem_text or elem_desc or elem_id or elem_class
        print(f"{i + 1}. {info[:80]}")  # 只显示前80个字符
        # 如果想看更详细的信息，可以取消下面一行的注释
        # print(f"   ID: {elem_id}, Text: {elem_text}, Desc: {elem_desc}, Class: {elem_class}")
    except:
        pass

# 特别查找可能存在的搜索框
print("\n" + "=" * 60)
print("正在查找可能包含'搜索'或'search'的元素...")
search_elements = driver.find_elements(AppiumBy.XPATH,
                                       "//*[contains(translate(@text, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'search') or contains(translate(@content-desc, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'search') or contains(translate(@resource-id, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'search')]")

if search_elements:
    print(f"找到 {len(search_elements)} 个疑似搜索按钮，尝试点击第一个...")
    for elem in search_elements:
        try:
            print(f"尝试点击: {elem.text or elem.get_attribute('content-desc')}")
            elem.click()
            print("✅ 点击成功！")
            break
        except:
            print("点击失败，继续尝试下一个...")
else:
    print("未找到任何与'搜索'相关的元素。")

driver.quit()
print("\n探查完成。")