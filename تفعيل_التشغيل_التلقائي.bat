@echo off
chcp 65001 >nul
echo جاري تفعيل التشغيل التلقائي للبوت عند بدء تشغيل الجهاز...

reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "TelegramForwarderBot" /t REG_SZ /d "\"%~dp0TelegramForwarderBot.exe\"" /f

if %ERRORLEVEL% EQU 0 (
    echo ========================================================
    echo  [✓] تم تفعيل التشغيل التلقائي بنجاح!
    echo  سيعمل البرنامج في الخلفية تلقائياً عند فتح الجهاز.
    echo ========================================================
) else (
    echo [!] حدث خطأ أثناء إضافة المفتاح إلى السجل.
)
pause
