#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
فایل اجرایی اصلی نرم‌افزار خودکارساز لایسنس
"""

import sys
import os
import traceback
from pathlib import Path

# اضافه کردن پوشه پروژه به path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

try:
    import tkinter as tk
    from tkinter import messagebox
except ImportError:
    print("خطا: tkinter نصب نیست. لطفاً Python با پشتیبانی GUI نصب کنید.")
    sys.exit(1)

def check_dependencies():
    """بررسی وابستگی‌های مورد نیاز"""
    required_modules = []
    
    # بررسی ماژول‌های ضروری
    try:
        import zipfile
        import json
        import tempfile
        import shutil
        import threading
    except ImportError as e:
        required_modules.append(str(e))
    
    if required_modules:
        error_msg = "ماژول‌های زیر موجود نیست:\n" + "\n".join(required_modules)
        messagebox.showerror("خطا در وابستگی‌ها", error_msg)
        return False
        
    return True

def create_required_directories():
    """ایجاد پوشه‌های مورد نیاز"""
    directories = [
        project_root / "temp",
        project_root / "output", 
        project_root / "config",
        project_root / "logs"
    ]
    
    for directory in directories:
        try:
            directory.mkdir(exist_ok=True)
        except Exception as e:
            print(f"خطا در ایجاد پوشه {directory}: {e}")

def setup_error_handling():
    """تنظیم مدیریت خطاها"""
    def handle_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
            
        error_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
        
        # ذخیره خطا در فایل لاگ
        log_file = project_root / "logs" / "error.log"
        try:
            with open(log_file, "a", encoding="utf-8") as f:
                from datetime import datetime
                f.write(f"\n{'='*50}\n")
                f.write(f"تاریخ: {datetime.now()}\n")
                f.write(f"خطا: {error_msg}\n")
        except:
            pass
            
        # نمایش خطا به کاربر
        messagebox.showerror(
            "خطای غیرمنتظره",
            f"خطایی رخ داده است:\n\n{exc_value}\n\nجزئیات کامل در فایل logs/error.log ذخیره شده است."
        )
    
    sys.excepthook = handle_exception

def main():
    """تابع اصلی"""
    print("🚀 شروع نرم‌افزار خودکارساز لایسنس تکنولومی...")
    
    # بررسی وابستگی‌ها
    if not check_dependencies():
        return
    
    # ایجاد پوشه‌های مورد نیاز
    create_required_directories()
    
    # تنظیم مدیریت خطاها
    setup_error_handling()
    
    try:
        # وارد کردن و اجرای برنامه اصلی
        from main import LicenseAutomationGUI
        
        print("✅ بارگذاری ماژول‌ها موفق")
        print("🖥️ راه‌اندازی رابط کاربری...")
        
        # ایجاد و اجرای برنامه
        app = LicenseAutomationGUI()
        
        print("🎉 نرم‌افزار آماده استفاده است!")
        app.run()
        
    except ImportError as e:
        error_msg = f"خطا در بارگذاری ماژول‌ها:\n{e}\n\nلطفاً مطمئن شوید تمام فایل‌ها در مکان درست قرار دارند."
        messagebox.showerror("خطا در بارگذاری", error_msg)
        
    except Exception as e:
        error_msg = f"خطا در اجرای برنامه:\n{e}"
        messagebox.showerror("خطا", error_msg)
        
    print("👋 خروج از برنامه")

def show_welcome_message():
    """نمایش پیام خوش‌آمدگویی"""
    welcome_text = """
🔐 نرم‌افزار خودکارساز لایسنس تکنولومی

این نرم‌افزار به شما کمک می‌کند افزونه‌ها و قالب‌های وردپرس را
به صورت خودکار به نسخه لایسنس‌دار تبدیل کنید.

ویژگی‌ها:
✅ پشتیبانی از افزونه‌ها و قالب‌ها
✅ رمزنگاری کدهای امنیتی  
✅ چک دوره‌ای لایسنس
✅ محافظت چندلایه
✅ رابط کاربری ساده

سایت: https://technolomi.com
    """
    
    root = tk.Tk()
    root.withdraw()  # مخفی کردن پنجره اصلی
    
    messagebox.showinfo("خوش آمدید! 🎉", welcome_text)
    root.destroy()

if __name__ == "__main__":
    # نمایش پیام خوش‌آمدگویی
    show_welcome_message()
    
    # اجرای برنامه اصلی
    main()