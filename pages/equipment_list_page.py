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
        """获取当前指定设备名称的卡片 XPath (兼容单机 layout_paired_device 和 TWS layout_paired_tws_device)"""
        return (f'//android.widget.RelativeLayout[contains(@resource-id, "layout_paired")]'
                f'[.//android.widget.TextView[@resource-id="com.tonwel.cobalt:id/tv_paired_device_name" and @text="{self.device_name}"]]')

    def _get_button_locator(self, resource_id):
        """获取特定设备卡片内部按钮的定位器"""
        # 在指定设备的卡片内部，继续查找对应的 resource-id 元素
        xpath = f'{self._get_card_xpath()}//*[@resource-id="{resource_id}"]'
        return (AppiumBy.XPATH, xpath)

    def _get_element_with_index(self, resource_id, index=0):
        """获取卡片内部对应 resource-id 的第 N 个元素"""
        locator = self._get_button_locator(resource_id)
        elements = self.driver.find_elements(*locator)
        if len(elements) > index:
            return elements[index]
        raise Exception(f"无法在设备卡片中找到第 {index} 个元素: {resource_id}")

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

    def click_mute(self, is_secondary=False):
        """
        点击静音图标
        """
        resource_id = "com.tonwel.cobalt:id/btn_mute_second" if is_secondary else "com.tonwel.cobalt:id/btn_mute"
        log.info(f"点击 {self.device_name} 的静音图标 ({resource_id})")
        return self._get_element_with_index(resource_id, 0).click()

    def click_volume_sub(self, is_secondary=False):
        """
        点击音量降低按钮
        """
        resource_id = "com.tonwel.cobalt:id/btn_sub_second" if is_secondary else "com.tonwel.cobalt:id/btn_sub"
        log.info(f"点击 {self.device_name} 的音量降低按钮 ({resource_id})")
        return self._get_element_with_index(resource_id, 0).click()

    def click_volume_add(self, is_secondary=False):
        """
        点击音量增加按钮
        """
        resource_id = "com.tonwel.cobalt:id/btn_add_second" if is_secondary else "com.tonwel.cobalt:id/btn_add"
        log.info(f"点击 {self.device_name} 的音量增加按钮 ({resource_id})")
        return self._get_element_with_index(resource_id, 0).click()

    def click_edit(self):
        """点击 Edit 按钮"""
        log.info(f"点击 {self.device_name} 的 Edit 按钮 (btn_edit)")
        locator = self._get_button_locator("com.tonwel.cobalt:id/btn_edit")
        return self.click(locator)

    def click_disconnect(self):
        """点击 Disconnect 按钮"""
        log.info(f"点击 {self.device_name} 的 Disconnect 按钮 (btn_disconnect)")
        locator = self._get_button_locator("com.tonwel.cobalt:id/btn_disconnect")
        return self.click(locator)

    def get_volume_value(self, is_secondary=False):
        """
        获取当前显示的音量值文本 (如 '-58dB')
        """
        resource_id = "com.tonwel.cobalt:id/tv_paired_device_volume_value_second" if is_secondary else "com.tonwel.cobalt:id/tv_paired_device_volume_value"
        log.info(f"读取 {self.device_name} 的音量值文本 ({resource_id})")
        element = self._get_element_with_index(resource_id, 0)
        return element.text

    def _get_slider_and_thumb(self, is_secondary=False):
        """获取音量进度条全长和滑块小白点"""
        slider_container_id = "com.tonwel.cobalt:id/slider_volume_second" if is_secondary else "com.tonwel.cobalt:id/slider_volume"
        # 首先确保该滑块在屏幕上可见
        self.swipe_find_element((AppiumBy.ID, slider_container_id))
        
        slider_xpath = self._get_button_locator(slider_container_id)[1]
        image_views = self.driver.find_elements(AppiumBy.XPATH, f"{slider_xpath}/android.widget.ImageView")
        if len(image_views) >= 3:
            # 按钮不在最左侧：[0]=全长, [1]=填充距离, [2]=按钮(thumb)
            slider = image_views[0]
            thumb = image_views[2]
        elif len(image_views) == 2:
            # 按钮在最左侧：[0]=按钮(thumb), [1]=全长
            thumb = image_views[0]
            slider = image_views[1]
        else:
            raise Exception(f"无法解析滑块组件布局: {slider_container_id}")
        return slider, thumb

    def drag_volume_to_max(self, duration=500, is_secondary=False):
        """将音量条滑块拖动到最大位置 (最右侧)"""
        log.info(f"将 {self.device_name} 的音量条拖动到最大位置 (secondary={is_secondary})")
        slider, thumb = self._get_slider_and_thumb(is_secondary)
        
        start_x = int(thumb.location['x'] + thumb.size['width'] / 2)
        start_y = int(thumb.location['y'] + thumb.size['height'] / 2)
        
        end_x = int(slider.location['x'] + slider.size['width'])
        end_y = start_y
        
        self.driver.swipe(start_x, start_y, end_x, end_y, duration)

    def drag_volume_to_min(self, duration=500, is_secondary=False):
        """将音量条滑块拖动到最小位置 (最左侧)"""
        log.info(f"将 {self.device_name} 的音量条拖动到最小位置 (secondary={is_secondary})")
        slider, thumb = self._get_slider_and_thumb(is_secondary)
        
        start_x = int(thumb.location['x'] + thumb.size['width'] / 2)
        start_y = int(thumb.location['y'] + thumb.size['height'] / 2)
        
        end_x = int(slider.location['x'])
        end_y = start_y
        
        self.driver.swipe(start_x, start_y, end_x, end_y, duration)

    def drag_volume_random(self, percentage, duration=500, is_secondary=False):
        """
        将音量条滑块拖动到指定的物理位置比例
        :param percentage: 0-100 的数值，代表拖动到整个音量条的百分之几的位置
        """
        if percentage < 0: percentage = 0
        if percentage > 100: percentage = 100
        
        log.info(f"将 {self.device_name} 的音量条拖动到 {percentage}% 的物理位置 (secondary={is_secondary})")
        slider, thumb = self._get_slider_and_thumb(is_secondary)
        
        start_x = int(thumb.location['x'] + thumb.size['width'] / 2)
        start_y = int(thumb.location['y'] + thumb.size['height'] / 2)
        
        end_x = int(slider.location['x'] + slider.size['width'] * (percentage / 100.0))
        end_y = start_y
        
        self.driver.swipe(start_x, start_y, end_x, end_y, duration)
