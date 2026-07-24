import pytest
import time
from appium.webdriver.common.appiumby import AppiumBy

@pytest.fixture(scope="module", autouse=True)
def setup_module(driver):
    """确保在测试 Scene 页面之前，先点击底部导航栏进入 Scene"""
    try:
        driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_scene").click()
    except Exception:
        pass
    time.sleep(1)

class TestScenePage:
    
    def test_add_custom_scene(self, scene_page):
        """测试添加自定义场景"""
        initial_scenes = scene_page.get_all_scene_names()
        
        # 1. 点击添加按钮
        scene_page.click_add_scene_button()
        time.sleep(1)
        
        # 2. 验证弹窗标题
        title = scene_page.get_add_popup_title()
        assert "Save Scene" in title, f"添加场景弹窗标题不匹配: {title}"
        
        # 3. 输入新名称并确认
        new_scene_name = "AutoTest"
        scene_page.input_scene_name(new_scene_name)
        scene_page.click_add_popup_ok()
        time.sleep(1)
        
        # 4. 验证新场景出现在列表中
        current_scenes = scene_page.get_all_scene_names()
        assert new_scene_name in current_scenes, f"添加的场景 {new_scene_name} 未出现在列表中"
        
    def test_switch_scene(self, scene_page):
        """测试切换(激活)场景"""
        scene_name = "AutoTest"
        # 确保场景存在
        if scene_name not in scene_page.get_all_scene_names():
            pytest.skip(f"场景 {scene_name} 不存在，跳过切换测试")
            
        # 纯 UI 点击操作，(底层可能发送批量的数据或无数据视应用逻辑而定)
        scene_page.click_scene(scene_name)
        time.sleep(1)
        scene_page.click_delete_popup_cancel()
        time.sleep(1)
        # 测试点击未抛出异常即视为交互成功
        
    def test_delete_scene_cancel(self, scene_page):
        """测试删除场景 - 点击取消"""
        scene_name = "AutoTest"
        if scene_name not in scene_page.get_all_scene_names():
            pytest.skip(f"场景 {scene_name} 不存在")
            
        scene_page.click_delete_scene(scene_name)
        time.sleep(1)
        
        scene_page.click_delete_popup_cancel()
        time.sleep(1)
        
        # 验证场景依然存在
        current_scenes = scene_page.get_all_scene_names()
        assert scene_name in current_scenes, f"点击取消删除后，场景 {scene_name} 不应被删除"

    def test_delete_scene_confirm(self, scene_page):
        """测试删除场景 - 点击确认"""
        scene_name = "AutoTest"
        if scene_name not in scene_page.get_all_scene_names():
            pytest.skip(f"场景 {scene_name} 不存在")
            
        scene_page.click_delete_scene(scene_name)
        time.sleep(1)
        
        # 验证弹窗警告信息
        msg = scene_page.get_delete_popup_msg()
        assert scene_name in msg, f"删除警告信息中未包含场景名称: {msg}"
        
        scene_page.click_delete_popup_ok()
        time.sleep(1)
        
        # 验证场景已被移除
        current_scenes = scene_page.get_all_scene_names()
        assert scene_name not in current_scenes, f"点击确认删除后，场景 {scene_name} 仍然存在"
