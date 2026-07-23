@echo off
echo ============================================
echo 无线 ADB 连接设置
echo ============================================
echo.

echo 📱 设备 IP: 10.10.31.167
echo.

echo 📡 设置无线调试端口...
adb -s 8KE0219604011442 tcpip 5555
timeout /t 3

echo.
echo 🔌 请拔掉 USB 数据线，然后按任意键继续...
pause > nul

echo.
echo 🔗 连接设备...
adb connect 10.10.31.167:5555

echo.
echo 📋 设备列表:
adb devices

echo.
echo ============================================
echo ✅ 完成！
echo 现在可以拔掉 USB 线，通过 WiFi 调试了
echo ============================================
pause