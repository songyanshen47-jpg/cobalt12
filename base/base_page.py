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

    def _raw_find_element(self, locator, timeout=20, raise_error=True):
        """底层原生查找单个元素（不包含滑动）"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            log.info(f"成功找到元素: {locator}")
            return element
        except Exception as e:
            if raise_error:
                log.error(f"底层查找元素失败: {locator}, 错误: {e}")
                raise
            return None

    def find_element(self, locator, timeout=20, max_swipes=1, raise_error=True):
        """智能查找单个元素：如果一开始没找到，会自动上下滑动去寻找"""
        # 1. 先进行一次短时间的尝试(3秒)
        try:
            element = WebDriverWait(self.driver, 3).until(
                EC.presence_of_element_located(locator)
            )
            if element.is_displayed():
                log.info(f"成功找到元素: {locator}")
                
                # 安全检查：如果元素在屏幕边缘（被遮挡或者只露出一半），把它滑到中间
                try:
                    size = self.driver.get_window_size()
                    y = element.location.get('y', 0)
                    screen_h = size.get('height', 2400)
                    if y > screen_h * 0.85:
                        log.info(f"元素在屏幕底部边缘(y={y})，稍微向上滑动(页面往下滚)...")
                        self.swipe_up(duration=500)
                        time.sleep(1)
                        # 重新获取元素，防止 stale
                        element = WebDriverWait(self.driver, 3).until(EC.presence_of_element_located(locator))
                except Exception as e:
                    log.warning(f"边缘滑动调整失败，忽略: {e}")
                    
                return element
        except:
            pass

        # 2. 如果没找到，尝试向上滑动寻找
        log.info(f"元素 {locator} 不可见，向上滑动屏幕查找...")
        for _ in range(max_swipes):
            self.swipe_up()
            time.sleep(1)
            try:
                element = WebDriverWait(self.driver, 2).until(
                    EC.presence_of_element_located(locator)
                )
                if element.is_displayed():
                    log.info(f"滑动 {_+1} 次后成功找到元素: {locator}")
                    # 同理，找到后微调一下保证完整可见
                    try:
                        size = self.driver.get_window_size()
                        if element.location.get('y', 0) > size.get('height', 2400) * 0.85:
                            self.swipe_up(duration=500)
                            time.sleep(1)
                            element = WebDriverWait(self.driver, 2).until(EC.presence_of_element_located(locator))
                    except:
                        pass
                    return element
            except:
                pass

        # 3. 仍未找到，尝试向下反向滑动
        log.info(f"仍未找到 {locator}，尝试反向向下滑动屏幕...")
        for _ in range(max_swipes):
            self.swipe_down()
            time.sleep(1)
            try:
                element = WebDriverWait(self.driver, 2).until(
                    EC.presence_of_element_located(locator)
                )
                if element.is_displayed():
                    log.info(f"反向滑动 {_+1} 次后成功找到元素: {locator}")
                    try:
                        size = self.driver.get_window_size()
                        # 顶部通常是固定的 header，不需要向下滑动，因为滑动可能已经到顶了
                        pass
                    except:
                        pass
                    return element
            except:
                pass

        log.info(f"滑动搜索结束，进行最后一次尝试查找: {locator}")
        # 4. 最后做一次最终断言查找
        try:
            element = WebDriverWait(self.driver, 3).until(
                EC.presence_of_element_located(locator)
            )
            return element
        except Exception as e:
            log.error(f"底层查找元素失败: {locator}, 错误: {e}")
            if raise_error:
                raise
            return None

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

    def swipe_find_element(self, locator, max_swipes=1, timeout=3, raise_error=True):
        """向下兼容旧的 swipe_find_element，直接调用智能 find_element"""
        return self.find_element(locator, timeout=timeout, max_swipes=max_swipes, raise_error=raise_error)

    def click(self, locator, timeout=20):
        """点击元素 (自带滑动寻找)"""
        try:
            # 1. 先用智能查找（带滑动）把元素弄到屏幕上
            element = self.find_element(locator, timeout=timeout)
            
            # 2. 确保它处于可点击状态
            element = WebDriverWait(self.driver, 5).until(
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
        start_y = size['height'] * 0.45
        end_y = size['height'] * 0.85
        self.driver.swipe(start_x, start_y, end_x, end_y, duration)
        log.info("执行向下滑动操作")

    def swipe_up(self, duration=500):
        """向上滑动"""
        size = self.driver.get_window_size()
        start_x = size['width'] * 0.5
        end_x = size['width'] * 0.5
        start_y = size['height'] * 0.85
        end_y = size['height'] * 0.45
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