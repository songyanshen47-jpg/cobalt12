# pages/tws_page.py
from appium.webdriver.common.appiumby import AppiumBy
from base.base_page import BasePage
from utils.logger import log

class TWSPage(BasePage):
    """TWS (True Wireless Stereo) 页面"""

    def __init__(self, driver):
        super().__init__(driver)

    def click_navbar_tws(self):
        """点击底部导航栏进入 TWS 页面"""
        log.info("点击底部导航栏进入 TWS 页面")
        # 通过点击导航栏上的文本或图标进入
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/tv_navbar_tws"))

    def click_link_button(self):
        """点击 TWS Link / Unlink 按钮"""
        log.info("点击 TWS Link / Unlink 按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_tws_link"))
        
    def get_link_button_text(self):
        """获取 TWS Link 按钮的文本 (例如 'Link' 或 'Unlink')"""
        log.info("获取 TWS Link 按钮的文本")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_tws_link"))

    # ==========================================
    # === TWS 组网成功后的专属控件 (Linked State) ===
    # ==========================================

    def click_mode_stereo(self):
        """点击 Mode: Stereo (立体声模式)"""
        log.info("点击 TWS Mode: Stereo")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_tws_mode_stereo"))

    def click_mode_mono(self):
        """点击 Mode: Mono (单声道模式)"""
        log.info("点击 TWS Mode: Mono")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_tws_mode_mono"))

    def click_primary_track_l(self):
        """点击 Primary Track: L (左声道为主)"""
        log.info("点击 TWS Primary Track: L")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_tws_primary_l"))

    def click_primary_track_r(self):
        """点击 Primary Track: R (右声道为主)"""
        log.info("点击 TWS Primary Track: R")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_tws_primary_r"))
