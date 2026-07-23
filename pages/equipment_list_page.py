# pages/equipment_list_page.py
from appium.webdriver.common.appiumby import AppiumBy
from base.base_page import BasePage
from utils.logger import log

class EquipmentListPage(BasePage):
    """设备列表页面 - 包含对特定设备卡片的操作"""

    def __init__(self, driver, device_name="COBALT 12"):
        """
        初始化设备列表页面
        :param driver: Appium WebDriver
        :param device_name: 默认操作的设备名称，默认为 "COBALT 12"
        """
        super().__init__(driver)
        self.device_name = device_name

    def _get_card_xpath(self):
        """获取当前指定设备名称的卡片 XPath"""
        # 先找到包含特定 tv_paired_device_name 的 layout_paired_device 卡片
        return (f'//android.widget.RelativeLayout[@resource-id="com.tonwel.cobalt:id/layout_paired_device"]'
                f'[.//android.widget.TextView[@resource-id="com.tonwel.cobalt:id/tv_paired_device_name" and @text="{self.device_name}"]]')

    def _get_button_locator(self, resource_id):
        """获取特定设备卡片内部按钮的定位器"""
        # 在指定设备的卡片内部，继续查找对应的 resource-id 元素
        xpath = f'{self._get_card_xpath()}//*[@resource-id="{resource_id}"]'
        return (AppiumBy.XPATH, xpath)

    def set_device(self, device_name):
        """切换当前操作的设备"""
        self.device_name = device_name
        log.info(f"切换当前操作设备为: {self.device_name}")

    def click_location(self):
        """
        点击定位图标
        对应包数据下发: 44670101FFBA59
        """
        log.info(f"点击 {self.device_name} 的定位图标 (btn_location)")
        locator = self._get_button_locator("com.tonwel.cobalt:id/btn_location")
        return self.click(locator)

    def click_mute(self):
        """
        点击静音图标
        对应有静音包数据下发
        """
        log.info(f"点击 {self.device_name} 的静音图标 (btn_mute)")
        locator = self._get_button_locator("com.tonwel.cobalt:id/btn_mute")
        return self.click(locator)

    def click_volume_sub(self):
        """
        点击音量降低按钮
        对应有音量降低包数据下发
        """
        log.info(f"点击 {self.device_name} 的音量降低按钮 (btn_sub)")
        locator = self._get_button_locator("com.tonwel.cobalt:id/btn_sub")
        return self.click(locator)

    def click_volume_add(self):
        """
        点击音量增加按钮
        对应有音量增加包数据下发
        """
        log.info(f"点击 {self.device_name} 的音量增加按钮 (btn_add)")
        locator = self._get_button_locator("com.tonwel.cobalt:id/btn_add")
        return self.click(locator)
