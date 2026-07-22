from appium import webdriver
from appium.options.android import UiAutomator2Options
from selenium.common import WebDriverException
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.common.actions import interaction
#
# # 1. 定义手机和 Appium 服务器的配置 (Capabilities)
# options = UiAutomator2Options()
# options.platform_name = "Android"
# options.automation_name = "UiAutomator2"
# options.device_name = "Your_Device_Name"  # 你的设备名称，可以用 adb devices 查看
# # options.no_reset = True                # 根据需要决定是否保持登录状态
#
# # 2. 初始化 driver (连接 Appium Server)
# # 请确保你的 Appium Server 已经启动，且端口一致（默认是 4723）
# driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
#
# try:
#     # 1. 触发系统底部的方形按钮 (Recent Apps)
#     driver.press_keycode(187)
#
#     # 稍微等待 1 秒，等后台任务界面动画渲染完毕
#     import time
#
#     time.sleep(1)
#
#     # 2. 获取屏幕尺寸并计算滑动比例
#     size = driver.get_window_size()
#     width = size['width']
#     height = size['height']
#
#     start_x = int(width / 2)
#     start_y = int(height * 0.7)  # 屏幕中下方
#     end_x = int(width / 2)
#     end_y = int(height * 0.2)  # 屏幕上方
#
#     # 3. 使用极其稳定的 driver.swipe 方法代替复杂的 ActionBuilder
#     # 参数含义: 起始X, 起始Y, 结束X, 结束Y, 滑动耗时(毫秒)
#     driver.swipe(start_x, start_y, end_x, end_y, 500)
#
#     print("清除后台成功！")
#
# except Exception as e:
#     print(f"运行出错: {e}")
#
# finally:
#     # 4. 测试完毕，释放资源
#     driver.quit()
import time
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# 1. 定义手机和 Appium 服务器的配置 (Capabilities)
options = UiAutomator2Options()
options.platform_name = "Android"
options.automation_name = "UiAutomator2"
options.device_name = "Your_Device_Name"  # 你的设备名称，可以用 adb devices 查看
# options.no_reset = True                # 根据需要决定是否保持登录状态

# 2. 初始化 driver (连接 Appium Server)
# 请确保你的 Appium Server 已经启动，且端口一致（默认是 4723）
driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
import time
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


try:
    # 1. 呼出最近任务栏
    print("正在呼出最近任务界面...")
    driver.press_keycode(187)
    time.sleep(1.2)

    # 2. 定位你刚刚抓取到的华为垃圾桶 ID
    huawei_id = "com.huawei.android.launcher:id/clear_all_recents_image_button"
    clear_button = WebDriverWait(driver, 3).until(
        EC.element_to_be_clickable((AppiumBy.ID, huawei_id))
    )

    # 3. 点击清理
    print("点击一键清理...")
    clear_button.click()

except Exception as e:
    # 核心：捕获因为 UiAutomator2 崩溃断开导致的报错
    error_msg = str(e).lower()
    if "socket hang up" in error_msg or "crashed" in error_msg or "not running" in error_msg:
        print("【成功】后台已一键清空！（手机驱动服务按预期被系统同步中止）")
    else:
        print(f"未能清理成功，常规报错: {e}")

finally:
    # 4. 安全退出当前会话
    try:
        driver.quit()
    except Exception:
        pass

    # 5. 关键：如果是连续测试，务必强行等待 3-5 秒，让华为系统在后台自动把 Appium 服务重新拉活
    print("等待手机系统自动拉活 Appium 驱动服务...")
    time.sleep(4)
    print("流程结束，可以跑下一个测试用例了。")