import os
import winreg

KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "TelegramForwarderBot"

def setup():
    exe_path = os.path.abspath("TelegramForwarderBot.exe")
    if not os.path.exists(exe_path):
        print(f"خطأ: لم يتم العثور على ملف البرنامج في: {exe_path}")
        return False

    cmd_val = f'"{exe_path}"'
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY_PATH, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, cmd_val)
        print("==================================================")
        print("✓ تم تفعيل التشغيل التلقائي بنجاح في سجل الويندوز (Registry)!")
        print(f"المسار المسجل: {cmd_val}")
        print("سيعمل البرنامج تلقائياً في الخلفية فور تشغيل الجهاز.")
        print("==================================================")
        return True
    except Exception as e:
        print(f"حدث خطأ أثناء ضبط السجل: {e}")
        return False

if __name__ == "__main__":
    setup()
