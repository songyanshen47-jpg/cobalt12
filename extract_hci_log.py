import os
import subprocess
import zipfile
import time
import shutil

# ================= 配置区 =================
# 导出的日志保存的文件名格式
OUTPUT_LOG_NAME = f"btsnoop_log_{time.strftime('%Y%m%d_%H%M%S')}.log"
BUGREPORT_ZIP = "temp_bugreport.zip"
# ==========================================

def get_connected_device():
    """检查是否有手机连接"""
    result = subprocess.run(["adb", "devices"], capture_output=True, text=True)
    lines = result.stdout.strip().split('\n')[1:]
    for line in lines:
        if 'device' in line and 'offline' not in line:
            return line.split('\t')[0]
    return None

def extract_hci_log():
    print("==================================================")
    print("🚀 自动提取 Android HCI 蓝牙日志工具 (By Antigravity)")
    print("==================================================\n")

    device = get_connected_device()
    if not device:
        print("❌ 错误：未找到连接的 Android 设备，请检查 USB 连接并允许调试。")
        return

    print(f"📱 检测到设备: {device}")
    print("⏳ 正在向手机请求生成 Bugreport，这通常需要 1 到 3 分钟，请耐心等待...")
    
    # 执行 adb bugreport
    try:
        subprocess.run(["adb", "-s", device, "bugreport", BUGREPORT_ZIP], check=True)
        print("✅ Bugreport 导出成功！")
    except subprocess.CalledProcessError:
        print("❌ 错误：导出 Bugreport 失败，请检查 adb 权限。")
        return

    print("🔍 正在解压并搜索底层蓝牙 HCI 日志...")
    
    found_log = False
    try:
        with zipfile.ZipFile(BUGREPORT_ZIP, 'r') as zip_ref:
            # 遍历压缩包里的所有文件
            for file_info in zip_ref.infolist():
                filename = file_info.filename.lower()
                # 寻找 btsnoop 日志，不同手机后缀可能不同 (.log 或 .cfa)
                if 'btsnoop' in filename or 'hci' in filename:
                    if filename.endswith('.log') or filename.endswith('.cfa'):
                        print(f"✅ 找到蓝牙日志源文件: {file_info.filename}")
                        
                        # 提取文件
                        extracted_path = zip_ref.extract(file_info, path="temp_extract")
                        
                        # 移动并重命名到当前目录
                        shutil.move(extracted_path, OUTPUT_LOG_NAME)
                        found_log = True
                        break
                        
        if found_log:
            print(f"🎉 提取成功！日志已保存到当前目录: {OUTPUT_LOG_NAME}")
            print(f"👉 请直接将 {OUTPUT_LOG_NAME} 拖入 Wireshark 中进行分析。")
        else:
            print("⚠️ 未在 Bugreport 中找到蓝牙日志。")
            print("请确认：\n1. 开发者选项中的 '启用蓝牙 HCI 收集日志' 已打开。\n2. 打开该选项后，必须重启过手机的蓝牙。")

    except Exception as e:
        print(f"❌ 解析压缩包时出错: {e}")
    finally:
        # 清理临时文件和大压缩包
        if os.path.exists(BUGREPORT_ZIP):
            os.remove(BUGREPORT_ZIP)
        if os.path.exists("temp_extract"):
            shutil.rmtree("temp_extract", ignore_errors=True)
        print("\n🧹 临时文件已清理完毕。")

if __name__ == "__main__":
    extract_hci_log()
