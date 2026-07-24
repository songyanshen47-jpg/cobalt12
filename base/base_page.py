# base/base_page.py
"""页面对象基类，封装常用操作"""

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from appium.webdriver.common.appiumby import AppiumBy
from utils.logger import log
import time


class BasePage:
    """所有页面类的基类"""

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 20)  # 显式等待20秒

    def find_element(self, locator, timeout=20):
        """查找单个元素"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            log.info(f"成功找到元素: {locator}")
            return element
        except Exception as e:
            log.error(f"查找元素失败: {locator}, 错误: {e}")
            raise

    def find_elements(self, locator, timeout=20):
        """查找多个元素"""
        try:
            elements = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_all_elements_located(locator)
            )
            log.info(f"成功找到 {len(elements)} 个元素: {locator}")
            return elements
        except Exception as e:
            log.error(f"查找元素失败: {locator}, 错误: {e}")
            return []

    def swipe_find_element(self, locator, max_swipes=3, timeout=3):
        """通过上下滑动屏幕来寻找被隐藏的元素"""
        # 先尝试寻找
        for _ in range(max_swipes):
            try:
                element = WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located(locator)
                )
                if element.is_displayed():
                    log.info(f"滑动查找成功: {locator}")
                    return element
            except:
                pass
            log.info(f"元素 {locator} 不可见，向上滑动屏幕查找...")
            self.swipe_up()
            time.sleep(1)
            
        # 如果往下没找到，可能在上面，反向滑一次
        log.info(f"未找到 {locator}，尝试反向向下滑动屏幕...")
        for _ in range(2):
            self.swipe_down()
            time.sleep(1)
            try:
                element = WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located(locator)
                )
                if element.is_displayed():
                    log.info(f"滑动查找成功: {locator}")
                    return element
            except:
                pass
                
        # 如果还是不行，抛出常规查找异常
        return self.find_element(locator, timeout=5)

    def click(self, locator, timeout=20):
        """点击元素"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable(locator)
            )
            element.click()
            log.info(f"点击元素成功: {locator}")
            return True
        except Exception as e:
            log.error(f"点击元素失败: {locator}, 错误: {e}")
            raise

    def input_text(self, locator, text, timeout=20):
        """输入文字"""
        try:
            element = self.find_element(locator, timeout)
            element.clear()
            element.send_keys(text)
            log.info(f"输入文字成功: {text}")
            return True
        except Exception as e:
            log.error(f"输入文字失败: {text}, 错误: {e}")
            raise

    def get_text(self, locator, timeout=20):
        """获取元素文本"""
        try:
            element = self.find_element(locator, timeout)
            text = element.text
            log.info(f"获取文本成功: {text}")
            return text
        except Exception as e:
            log.error(f"获取文本失败: {locator}, 错误: {e}")
            return ""

    def is_element_present(self, locator, timeout=5):
        """判断元素是否存在"""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            log.info(f"元素存在: {locator}")
            return True
        except:
            log.info(f"元素不存在: {locator}")
            return False

    def is_element_visible(self, locator, timeout=5):
        """判断元素是否可见"""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            log.info(f"元素可见: {locator}")
            return True
        except:
            log.info(f"元素不可见: {locator}")
            return False

    def scroll_to_element(self, text):
        """滚动到包含指定文本的元素"""
        try:
            locator = (AppiumBy.ANDROID_UIAUTOMATOR,
                       f'new UiScrollable(new UiSelector().scrollable(true))'
                       f'.scrollIntoView(new UiSelector().text("{text}"))')
            element = self.find_element(locator)
            log.info(f"滚动到元素: {text}")
            return element
        except Exception as e:
            log.error(f"滚动失败: {e}")
            return None

    def swipe_left(self, duration=500):
        """左滑"""
        size = self.driver.get_window_size()
        start_x = size['width'] * 0.8
        end_x = size['width'] * 0.2
        y = size['height'] * 0.5
        self.driver.swipe(start_x, y, end_x, y, duration)
        log.info("执行左滑操作")

    def swipe_right(self, duration=500):
        """右滑"""
        size = self.driver.get_window_size()
        start_x = size['width'] * 0.2
        end_x = size['width'] * 0.8
        y = size['height'] * 0.5
        self.driver.swipe(start_x, y, end_x, y, duration)
        log.info("执行右滑操作")

    def go_back(self):
        """返回"""
        self.driver.back()
        log.info("执行返回操作")
        time.sleep(1)
    def swipe_down(self, duration=500):
        """向下滑动"""
        size = self.driver.get_window_size()
        start_x = size['width'] * 0.5
        end_x = size['width'] * 0.5
        start_y = size['height'] * 0.2
        end_y = size['height'] * 0.8
        self.driver.swipe(start_x, start_y, end_x, end_y, duration)
        log.info("执行向下滑动操作")

    def swipe_up(self, duration=500):
        """向上滑动"""
        size = self.driver.get_window_size()
        start_x = size['width'] * 0.5
        end_x = size['width'] * 0.5
        start_y = size['height'] * 0.8
        end_y = size['height'] * 0.2
        self.driver.swipe(start_x, start_y, end_x, end_y, duration)
        log.info("执行向上滑动操作")

    def take_screenshot(self, name):
        """截图"""
        import os
        from datetime import datetime

        screenshot_dir = "reports/screenshots"
        if not os.path.exists(screenshot_dir):
            os.makedirs(screenshot_dir)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{screenshot_dir}/{name}_{timestamp}.png"
        self.driver.save_screenshot(filename)
        log.info(f"截图保存: {filename}")
        return filename