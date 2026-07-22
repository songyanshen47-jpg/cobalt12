# pages/settings_page.py
"""设置页面对象"""

from base.base_page import BasePage
from appium.webdriver.common.appiumby import AppiumBy
from utils.logger import log


class SettingsPage(BasePage):
    """设置页面"""

    # 元素定位器
    SEARCH_BUTTON = (AppiumBy.ID, "com.android.settings:id/search_action_bar")
    SEARCH_INPUT = (AppiumBy.ID, "android:id/search_src_text")
    WIFI_OPTION = (AppiumBy.XPATH, "//android.widget.TextView[@text='WLAN']")
    BLUETOOTH_OPTION = (AppiumBy.XPATH, "//android.widget.TextView[@text='蓝牙']")
    DISPLAY_OPTION = (AppiumBy.XPATH, "//android.widget.TextView[@text='显示']")

    def click_search(self):
        """点击搜索按钮"""
        log.info("点击搜索按钮")
        self.click(self.SEARCH_BUTTON)
        return self

    def search(self, keyword):
        """搜索关键词"""
        log.info(f"搜索关键词: {keyword}")
        self.input_text(self.SEARCH_INPUT, keyword)
        return self

    def click_wifi(self):
        """点击WLAN选项"""
        log.info("点击WLAN选项")
        self.click(self.WIFI_OPTION)
        from pages.wifi_page import WifiPage
        return WifiPage(self.driver)

    def click_bluetooth(self):
        """点击蓝牙选项"""
        log.info("点击蓝牙选项")
        self.click(self.BLUETOOTH_OPTION)
        return self

    def click_display(self):
        """点击显示选项"""
        log.info("点击显示选项")
        self.click(self.DISPLAY_OPTION)
        return self

    def is_search_exists(self):
        """判断搜索按钮是否存在"""
        return self.is_element_present(self.SEARCH_BUTTON)