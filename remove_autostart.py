import winreg

KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "TelegramForwarderBot"

def remove():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY_PATH, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, APP_NAME)
        print("==================================================")
        print("✓ تم إلغاء التشغيل التلقائي بنجاح من سجل الويندوز.")
        print("==================================================")
        return True
    except FileNotFoundError:
        print("البرنامج غير مسجل بالفعل في قائمة التشغيل التلقائي.")
        return True
    except Exception as e:
        print(f"حدث خطأ أثناء إزالة القيمة: {e}")
        return False

if __name__ == "__main__":
    remove()
