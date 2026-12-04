@echo off
chcp 65001 >nul
echo جاري إلغاء التشغيل التلقائي...

reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "TelegramForwarderBot" /f

if %ERRORLEVEL% EQU 0 (
    echo ========================================================
    echo  [✓] تم إلغاء التشغيل التلقائي بنجاح.
    echo  لن يعمل البوت تلقائياً عند فتح الجهاز بعد الآن.
    echo ========================================================
) else (
    echo [!] لم يتم العثور على البرنامج في قائمة التشغيل التلقائي.
)
pause
