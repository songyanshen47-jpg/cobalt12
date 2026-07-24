# pages/ducking_page.py
from appium.webdriver.common.appiumby import AppiumBy
from base.base_page import BasePage
from utils.logger import log

class DuckingPage(BasePage):
    """Ducking (闪避功能) 控制页面"""

    def __init__(self, driver):
        super().__init__(driver)

    # === 导航栏操作 ===
    def get_title_text(self):
        """读取顶部导航栏的标题文本 (例如: 'Ducking')"""
        log.info("读取 Ducking 页面的标题文本")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_ducking"))

    def click_back_button(self):
        """点击左上角的返回按钮"""
        log.info("点击 Ducking 页面的返回按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_nav_back"))

    # === Switch 开关 ===
    def click_switch(self):
        """点击 Ducking 总开关"""
        log.info("点击 Ducking 总开关 (Switch)")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_switch"))

    # === Source 选择 ===
    def click_source_ch1(self):
        """选择 Source: CH1"""
        log.info("选择 Ducking Source 为 CH1")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_ch1"))

    def click_source_ch2(self):
        """选择 Source: CH2"""
        log.info("选择 Ducking Source 为 CH2")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_ch2"))

    def click_source_ch1_ch2(self):
        """选择 Source: CH1+CH2"""
        log.info("选择 Ducking Source 为 CH1+CH2")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_ch1_2"))

    # === 通用滑块拖动方法 ===
    def _get_slider_and_thumb(self, slider_id):
        """通用方法：动态获取指定 ID 的进度条全长和滑块小白点"""
        # 首先确保该滑块在屏幕上可见
        self.swipe_find_element((AppiumBy.ID, slider_id))
        
        image_views = self.driver.find_elements(AppiumBy.XPATH, f"//*[@resource-id='{slider_id}']/android.widget.ImageView")
        if len(image_views) >= 3:
            # 按钮不在最左侧：[0]=全长, [1]=填充距离, [2]=按钮(thumb)
            slider = image_views[0]
            thumb = image_views[2]
        elif len(image_views) == 2:
            # 按钮在最左侧：[0]=按钮(thumb), [1]=全长
            thumb = image_views[0]
            slider = image_views[1]
        else:
            raise Exception(f"无法解析滑块组件布局: {slider_id}")
        return slider, thumb

    def _drag_slider(self, slider_id, percentage, duration=500):
        """通用拖动滑块逻辑"""
        if percentage < 0: percentage = 0
        if percentage > 100: percentage = 100
        
        slider, thumb = self._get_slider_and_thumb(slider_id)
        start_x = int(thumb.location['x'] + thumb.size['width'] / 2)
        start_y = int(thumb.location['y'] + thumb.size['height'] / 2)
        end_x = int(slider.location['x'] + slider.size['width'] * (percentage / 100.0))
        self.driver.swipe(start_x, start_y, end_x, start_y, duration)

    # === Threshold 操作 ===
    def get_threshold_value(self):
        """读取 Threshold 值文本 (例如: '-30 dB')"""
        log.info("读取 Ducking 页面 Threshold 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_ducking_threshold_value"))

    def drag_threshold_random(self, percentage, duration=500):
        """拖动 Threshold 条到指定百分比"""
        log.info(f"将 Threshold 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_threshold", percentage, duration)

    def drag_threshold_to_max(self, duration=500):
        """拖动 Threshold 条到最大"""
        log.info("将 Threshold 条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_threshold", 100, duration)

    def drag_threshold_to_min(self, duration=500):
        """拖动 Threshold 条到最小"""
        log.info("将 Threshold 条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_threshold", 0, duration)

    # === Range 操作 ===
    def get_range_value(self):
        """读取 Range 值文本 (例如: '-12 dB')"""
        log.info("读取 Ducking 页面 Range 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_ducking_range_value"))

    def drag_range_random(self, percentage, duration=500):
        """拖动 Range 条到指定百分比"""
        log.info(f"将 Range 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_range", percentage, duration)

    def drag_range_to_max(self, duration=500):
        """拖动 Range 条到最大"""
        log.info("将 Range 条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_range", 100, duration)

    def drag_range_to_min(self, duration=500):
        """拖动 Range 条到最小"""
        log.info("将 Range 条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_range", 0, duration)

    # === Release 操作 ===
    def get_release_value(self):
        """读取 Release 值文本 (例如: '200 ms')"""
        log.info("读取 Ducking 页面 Release 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_ducking_release_value"))

    def drag_release_random(self, percentage, duration=500):
        """拖动 Release 条到指定百分比"""
        log.info(f"将 Release 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_release", percentage, duration)

    def drag_release_to_max(self, duration=500):
        """拖动 Release 条到最大"""
        log.info("将 Release 条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_release", 100, duration)

    def drag_release_to_min(self, duration=500):
        """拖动 Release 条到最小"""
        log.info("将 Release 条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_release", 0, duration)
