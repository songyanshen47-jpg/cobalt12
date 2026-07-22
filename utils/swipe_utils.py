# swipe_utils.py - 滑动工具类
class SwipeHelper:
    """滑动操作辅助类"""

    def __init__(self, driver):
        self.driver = driver
        self.update_screen_size()

    def update_screen_size(self):
        """更新屏幕尺寸"""
        size = self.driver.get_window_size()
        self.width = size['width']
        self.height = size['height']

    def swipe_left(self, duration=300):
        """向左滑动（查看右边内容）"""
        start_x = self.width * 0.8
        end_x = self.width * 0.2
        y = self.height * 0.5
        self.driver.swipe(start_x, y, end_x, y, duration)
        print(f"  向左滑动")

    def swipe_right(self, duration=300):
        """向右滑动（查看左边内容）"""
        start_x = self.width * 0.2
        end_x = self.width * 0.8
        y = self.height * 0.5
        self.driver.swipe(start_x, y, end_x, y, duration)
        print(f"  向右滑动")

    def swipe_up(self, duration=300):
        """向上滑动"""
        x = self.width * 0.5
        start_y = self.height * 0.8
        end_y = self.height * 0.2
        self.driver.swipe(x, start_y, x, end_y, duration)
        print(f"  向上滑动")

    def swipe_down(self, duration=300):
        """向下滑动"""
        x = self.width * 0.5
        start_y = self.height * 0.2
        end_y = self.height * 0.8
        self.driver.swipe(x, start_y, x, end_y, duration)
        print(f"  向下滑动")

    def swipe_multiple(self, direction, times, interval=0.5):
        """多次滑动"""
        swipe_func = {
            'left': self.swipe_left,
            'right': self.swipe_right,
            'up': self.swipe_up,
            'down': self.swipe_down
        }.get(direction)

        if swipe_func:
            for i in range(times):
                print(f"  第 {i + 1}/{times} 次", end=" ")
                swipe_func()
                time.sleep(interval)
        else:
            print(f"不支持的滑动方向: {direction}")


# 使用示例
from appium import webdriver
from appium.options.android import UiAutomator2Options
import time

options = UiAutomator2Options()
options.platform_name = "Android"
options.device_name = "Android"
options.automation_name = "UiAutomator2"

driver = webdriver.Remote("http://127.0.0.1:4723", options=options)

# 返回主页
driver.press_keycode(3)
time.sleep(1)

# 创建滑动辅助对象
swipe = SwipeHelper(driver)

# 向右滑动两次
print("\n执行向右滑动两次:")
swipe.swipe_multiple('right', 2, interval=1)

# 查看滑动后效果
time.sleep(2)
driver.save_screenshot("final_screen.png")

driver.quit()