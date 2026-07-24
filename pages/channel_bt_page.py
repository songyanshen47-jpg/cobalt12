# pages/channel_bt_page.py
from appium.webdriver.common.appiumby import AppiumBy
from base.base_page import BasePage
from utils.logger import log

class ChannelBtPage(BasePage):
    """Channel 下的 BT 页面 (蓝牙通道控制)"""

    def __init__(self, driver):
        super().__init__(driver)

    # === BT 通道音量调节操作 ===
    def click_channel_volume_mute(self):
        """点击 BT 通道静音按钮"""
        log.info("点击 BT 通道静音按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_channel_mute"))

    def click_channel_volume_sub(self):
        """点击 BT 通道音量减按钮"""
        log.info("点击 BT 通道音量减按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_channel_sub"))

    def click_channel_volume_add(self):
        """点击 BT 通道音量加按钮"""
        log.info("点击 BT 通道音量加按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_channel_add"))

    def get_channel_volume_value(self):
        """读取 BT 通道音量值"""
        log.info("读取 BT 通道音量值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_channel_volume_value"))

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

    def drag_channel_volume_random(self, percentage, duration=500):
        """拖动 BT 通道音量条到指定百分比"""
        log.info(f"将 BT 通道音量条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_channel_volume", percentage, duration)

    def drag_channel_volume_to_max(self, duration=500):
        """拖动 BT 通道音量条到最大"""
        log.info("将 BT 通道音量条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_channel_volume", 100, duration)

    def drag_channel_volume_to_min(self, duration=500):
        """拖动 BT 通道音量条到最小"""
        log.info("将 BT 通道音量条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_channel_volume", 0, duration)

    # === Treble (高音) 操作 ===
    def get_treble_value(self):
        """读取 Treble (高音) 增益值"""
        log.info("读取 BT 页面 Treble 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_treble_value"))

    def drag_treble_random(self, percentage, duration=500):
        """拖动 Treble 条到指定百分比"""
        log.info(f"将 Treble 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_treble", percentage, duration)

    def drag_treble_to_max(self, duration=500):
        """拖动 Treble 条到最大"""
        log.info("将 Treble 条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_treble", 100, duration)

    def drag_treble_to_min(self, duration=500):
        """拖动 Treble 条到最小"""
        log.info("将 Treble 条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_treble", 0, duration)

    # === Bass (低音) 操作 ===
    def get_bass_value(self):
        """读取 Bass (低音) 增益值"""
        log.info("读取 BT 页面 Bass 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_bass_value"))

    def drag_bass_random(self, percentage, duration=500):
        """拖动 Bass 条到指定百分比"""
        log.info(f"将 Bass 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_bass", percentage, duration)

    def drag_bass_to_max(self, duration=500):
        """拖动 Bass 条到最大"""
        log.info("将 Bass 条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_bass", 100, duration)

    def drag_bass_to_min(self, duration=500):
        """拖动 Bass 条到最小"""
        log.info("将 Bass 条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_bass", 0, duration)
