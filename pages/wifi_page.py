# pages/wifi_page.py
"""WLAN页面对象"""

from base.base_page import BasePage
from appium.webdriver.common.appiumby import AppiumBy
from utils.logger import log


class WifiPage(BasePage):
    """WLAN设置页面"""

    # 元素定位器
    WIFI_SWITCH = (AppiumBy.ID, "com.android.settings:id/switch_widget")
    WIFI_TITLE = (AppiumBy.XPATH, "//android.widget.TextView[@text='WLAN']")
    AVAILABLE_NETWORKS = (AppiumBy.ID, "com.android.settings:id/available_networks")

    def get_wifi_title(self):
        """获取WLAN页面标题"""
        return self.get_text(self.WIFI_TITLE)

    def toggle_wifi(self):
        """切换WLAN开关"""
        log.info("切换WLAN开关")
        self.click(self.WIFI_SWITCH)
        return self

    def is_wifi_page_displayed(self):
        """判断是否在WLAN页面"""
        return self.is_element_present(self.WIFI_TITLE)