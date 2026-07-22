# test_open_diva_evo.py
import time
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.actions import interaction
from selenium.webdriver.common.actions.pointer_input import PointerInput

# 连接设备
options = UiAutomator2Options()
options.platform_name = "Android"
options.device_name = "Android"
options.automation_name = "UiAutomator2"

driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
wait = WebDriverWait(driver, 10)

# 1. 返回桌面主页
def back_home():
    driver.back()
driver.press_keycode(3)  # HOME键
print("✅ 已返回桌面")
time.sleep(2)
# 4. 执行两次向左滑动
print("\n开始返回主页2次...")
for i in range(1, 3):
    print(f"\n第 {i} 次向左滑动:")
    back_home()

# 2. 获取屏幕尺寸
size = driver.get_window_size()
width = size["width"]
height = size["height"]
print(f"屏幕尺寸: {width} x {height}")


# 3. 定义向左滑动函数（查看右侧内容）
def swipe_left(duration=300):
    """向左滑动 - 从右向左"""
    start_x = width * 0.8  # 从屏幕右侧80%处开始
    end_x = width * 0.2  # 滑动到左侧20%处
    y = height * 0.5  # 屏幕中间高度
    driver.swipe(start_x, y, end_x, y, duration)
    print(f"  向左滑动完成 (从 {start_x:.0f} 到 {end_x:.0f})")


# 4. 执行两次向左滑动
print("\n开始向左滑动2次...")
for i in range(1, 3):
    print(f"\n第 {i} 次向左滑动:")
    swipe_left()
    time.sleep(0.8)  # 等待动画完成

print("\n✅ 已完成两次向左滑动")
time.sleep(1)

# 5. 截图查看当前页面
driver.save_screenshot("after_swipe.png")
print("📸 已截图保存: after_swipe.png")

# 6. 查找并点击 DIVA EVO 应用
print("\n正在查找 COBALT PLUS 应用...")

# 方法1：通过文本精确查找（推荐）
try:
    diva_app = wait.until(
        EC.element_to_be_clickable((AppiumBy.XPATH, "//*[@text='Cobalt']"))
    )
    diva_app.click()
    print("✅ 成功点击 Cobalt (通过文本)")
except Exception as e:
    print(f"方法1失败: {e}")

    # 方法2：通过包含文本查找
    try:
        diva_app = driver.find_element(
            AppiumBy.XPATH, "//*[contains(@text, 'Cobalt')]"
        )
        diva_app.click()
        print("✅ 成功点击 Cobalt (通过部分文本)")
    except:

        # 方法3：显示所有可点击应用，手动查找
        print("\n未找到 Cobalt，显示当前页面所有应用:")
        apps = driver.find_elements(
            AppiumBy.XPATH,
            "//*[@clickable='true' and (contains(@class, 'Widget') or contains(@class, 'Layout') or contains(@class, 'View'))]",
        )

        found = False
        for i, app in enumerate(apps):
            try:
                app_name = app.text or app.get_attribute("content-desc")
                if app_name:
                    print(f"  {i + 1}. {app_name}")
                    if "Cobalt" in app_name or "COBALT" in app_name:
                        print(f"     👆 找到目标！")
                        app.click()
                        found = True
                        print("✅ 已点击目标应用")
                        break
            except:
                pass

        if not found:
            print("❌ 未找到 Cobalt 应用")
            print("💡 请检查:")
            print("   1. 截图 after_swipe.png 确认是否在正确页面")
            print("   2. Cobalt 应用是否已安装")

# 7. 等待应用打开并点击 Scan 按钮
print("\n应用启动中，等待加载...")
try:
    # 考虑到应用启动需要时间，这里使用 wait (显式等待) 比单纯用 time.sleep 更稳健
    diva_scan = wait.until(
        EC.element_to_be_clickable((AppiumBy.XPATH, "//*[@text='Demo']"))
    )
    diva_scan.click()
    print("✅ 成功点击 Demo 按钮")
except Exception as e:
    print(f"❌ 点击 Demo 按钮失败: {e}")
try:
        Cobalt_demo = wait.until(EC.element_to_be_clickable((AppiumBy.XPATH, "//*[@text='Yes']")))
        Cobalt_demo.click()
        print("✅ 成功确认 Demo 按钮")
except Exception as e:
        print(f"❌ 确认 Demo 按钮失败: {e}")
try:
            Cobalt_connect = wait.until(EC.element_to_be_clickable((AppiumBy.XPATH, "//*[@text='Connect']")))
            Cobalt_connect.click()
            print("✅ 成功点击 connect 按钮")
except Exception as e:
            print(f"❌ 点击 connect 按钮失败: {e}")
try:
                Cobalt_edit = wait.until(EC.element_to_be_clickable((AppiumBy.XPATH, "//*[@text='Edit']")))
                Cobalt_edit.click()
                print("✅ 成功点击 Edit 按钮")
except Exception as e:
                print(f"❌ 点击 Edit 按钮失败: {e}")

try:
    # 方案 A：如果通过 Appium Inspector 查到它有 resource-id
    # Cobalt_mute = wait.until(EC.element_to_be_clickable((AppiumBy.ID, "com.app:id/mute_icon_id")))

    # 方案 B：利用相对位置。找到文本为 Volume 的控件，然后找它同级后面的第一个可点击的图片组件(ImageView)
    Cobalt_mute = wait.until(EC.element_to_be_clickable((
        AppiumBy.XPATH, "//*[@text='Volume']/following-sibling::android.widget.ImageView[@clickable='true']"
    )))

    Cobalt_mute.click()
    print("✅ 成功点击静音按钮")  # 修正了日志提示
except Exception as e:
    print(f"❌ 点击静音按钮失败: {e}")
# //*[@text='Volume']/.. 表示 Volume 的父节点
try:
    # 尝试模糊匹配带有 slider 关键词的任何节点
    slider = wait.until(EC.presence_of_element_located((
        AppiumBy.XPATH, "//*[contains(@resource-id, 'slider') or contains(@content-desc, 'slider')]"
    )))
    print("✅ 成功通过属性包含 'slider' 抓取到控件")

    rect = slider.rect
    driver.swipe(rect['x'], rect['y'] + int(rect['height'] / 2), rect['x'] + rect['width'],
                 rect['y'] + int(rect['height'] / 2), 1000)
except:
    print("❌ 属性中未包含 slider 关键字，请使用方案 A 的坐标法")
try:
    Cobalt_channel = wait.until(EC.element_to_be_clickable((AppiumBy.XPATH, "//*[@text='Channel']")))
    Cobalt_channel.click()
    print("已点击channel")
except Exception as e:
    print("测试失败")
print("\n正在定位中音(Mid)滑块并准备拖动...")
try:
    # 1. 动态定位小白点。根据你的布局树：它位于 mid 容器层级下的 ImageView
    # 这里使用 XPath 定位 mid 这一行专属的小白点
    mid_thumb = wait.until(EC.presence_of_element_located((
        AppiumBy.XPATH, "//*[@resource-id='com.tonwel.Cobalt:id/layout_channel_mid']//android.widget.ImageView"
    )))
    print("✅ 成功锁定 Mid 滑块元素")

    # 2. 实时抓取该小白点在屏幕上的位置与大小（破除位置不固定的问题）
    rect = mid_thumb.rect
    loc_x = rect['x']
    loc_y = rect['y']
    width = rect['width']
    height = rect['height']

    # 计算出此时此刻滑块的绝对中心点坐标 (起点)
    start_x = int(loc_x + (width / 2))
    start_y = int(loc_y + (height / 2))
    print(f"  -> 检测到滑块当前中心坐标: ({start_x}, {start_y})")

    # 3. 设置你想要拖动到的目标终点
    # 假设你想把音量往右拉：终点 X 设为当前位置向右增加 150 像素（注意不要超出屏幕宽度）
    # 如果你想拉到固定屏幕位置，也可以直接写死具体数值，例如 target_x = 750
    target_x = start_x + 150
    target_y = start_y  # 保持水平移动，Y 轴不变
    print(f"  -> 目标释放坐标: ({target_x}, {target_y})")

    # 4. 使用 W3C Actions 链执行：按下 -> 稳住0.5秒防脱手 -> 拖动 -> 释放
    actions = ActionChains(driver)

    # 将输入源切换为触摸屏手势(Touch)
    touch_input = PointerInput(interaction.POINTER_TOUCH, "touch")
    actions.w3c_actions.devices = [touch_input]

    # 构建手势链
    actions.w3c_actions.pointer_action.move_to_location(start_x, start_y)  # 移动到滑块中心
    actions.w3c_actions.pointer_action.pointer_down()  # 按下
    actions.w3c_actions.pointer_action.pause(0.5)  # ★关键：原地稳住0.5秒激活拖拽
    actions.w3c_actions.pointer_action.move_to_location(target_x, target_y)  # 匀速拖动到目标点
    actions.w3c_actions.pointer_action.pointer_up()  # 抬起手指

    # 触发执行
    actions.perform()
    print("✅ 滑块拖动操作完成")
    time.sleep(1)  # 等待App数据刷新

except Exception as e:
    print(f"❌ 滑块拖动失败，原因: {e}")
# 5. 截图查看当前页面
driver.save_screenshot("input.png")
print("📸 已截图保存: input.png")
# 8. 验证是否成功打开
current_package = driver.current_package
print(f"当前应用包名: {current_package}")
# 终止当前 App 的运行
driver.terminate_app('com.tonwel.Cobalt')
driver.quit()
print("\n✅ 测试完成")
# precise_open_diva.py
# from appium import webdriver
# from appium.options.android import UiAutomator2Options
# from appium.webdriver.common.appiumby import AppiumBy
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# import time
#
#
# class HomePageTest:
#     def __init__(self):
#         options = UiAutomator2Options()
#         options.platform_name = "Android"
#         options.device_name = "Android"
#         options.automation_name = "UiAutomator2"
#         self.driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
#         self.wait = WebDriverWait(self.driver, 10)
#
#     def go_home(self):
#         """返回主页"""
#         self.driver.press_keycode(3)
#         print("✅ 已返回主页")
#         time.sleep(1)
#
#     def get_screen_size(self):
#         """获取屏幕尺寸"""
#         size = self.driver.get_window_size()
#         print(f"屏幕尺寸: {size['width']} x {size['height']}")
#         return size
#
#     def swipe_left(self, times=1):
#         """向左滑动指定次数"""
#         size = self.get_screen_size()
#         width = size['width']
#         height = size['height']
#
#         for i in range(times):
#             start_x = width * 0.8
#             end_x = width * 0.2
#             y = height * 0.5
#             self.driver.swipe(start_x, y, end_x, y, 300)
#             print(f"  第 {i + 1} 次向左滑动")
#             time.sleep(0.5)
#         print(f"✅ 已完成 {times} 次向左滑动")
#
#     def list_all_apps(self):
#         """列出当前屏幕所有应用"""
#         print("\n当前屏幕应用列表:")
#         # 查找所有可点击的视图
#         elements = self.driver.find_elements(AppiumBy.XPATH,
#                                              "//*[@clickable='true' and (string-length(@text) > 0 or string-length(@content-desc) > 0)]")
#
#         apps = []
#         for elem in elements:
#             try:
#                 name = elem.text or elem.get_attribute("content-desc")
#                 if name and name.strip():
#                     apps.append((name, elem))
#                     print(f"  - {name}")
#             except:
#                 pass
#         return apps
#
#     def click_app_by_name(self, app_name):
#         """通过应用名称点击"""
#         print(f"\n查找应用: {app_name}")
#
#         # 多种定位方式
#         locators = [
#             (AppiumBy.XPATH, f"//*[@text='{app_name}']"),
#             (AppiumBy.XPATH, f"//*[contains(@text, '{app_name}')]"),
#             (AppiumBy.XPATH, f"//*[@content-desc='{app_name}']"),
#             (AppiumBy.ACCESSIBILITY_ID, app_name),
#         ]
#
#         for by, value in locators:
#             try:
#                 element = self.wait.until(
#                     EC.element_to_be_clickable((by, value))
#                 )
#                 element.click()
#                 print(f"✅ 成功点击 {app_name}")
#                 return True
#             except:
#                 continue
#
#         print(f"❌ 未找到 {app_name}")
#         return False
#
#     def run_test(self):
#         """执行完整测试流程"""
#         try:
#             # 1. 返回主页
#             self.go_home()
#
#             # 2. 向左滑动2次
#             self.swipe_left(times=2)
#
#             # 3. 截图保存
#             self.driver.save_screenshot("diva_evo_screen.png")
#             print("📸 已截图: diva_evo_screen.png")
#
#             # 4. 列出所有应用（调试用）
#             self.list_all_apps()
#
#             # 5. 点击 DIVA EVO
#             success = self.click_app_by_name("DIVA EVO")
#
#             if success:
#                 # 等待应用打开
#                 time.sleep(3)
#                 print(f"\n当前打开的应用: {self.driver.current_package}")
#                 print("✅ DIVA EVO 已启动")
#             else:
#                 print("\n💡 提示:")
#                 print("   1. 请检查 diva_evo_screen.png 截图")
#                 print("   2. 确认 DIVA EVO 是否在当前屏幕")
#                 print("   3. 可能需要先安装该应用")
#
#         except Exception as e:
#             print(f"❌ 测试失败: {e}")
#         finally:
#             self.driver.quit()
#             print("\n测试结束")
#
#
# if __name__ == "__main__":
#     test = HomePageTest()
#     test.run_test()