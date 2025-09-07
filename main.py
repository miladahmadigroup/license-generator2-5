#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نرم‌افزار خودکارساز لایسنس وردپرس
رابط کاربری گرافیکی اصلی
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import json
from pathlib import Path
import threading
import time
import locale

# تنظیم encoding برای ویندوز
if sys.platform == "win32":
    try:
        locale.setlocale(locale.LC_ALL, 'C.UTF-8')
    except:
        try:
            locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
        except:
            pass

# اضافه کردن پوشه پروژه به path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from processors.plugin_processor import PluginProcessor
    from processors.theme_processor import ThemeProcessor
    from utils.config_manager import ConfigManager
except ImportError as e:
    print(f"خطا در import کردن ماژول‌ها: {e}")
    print("لطفاً مطمئن شوید که تمام فایل‌ها در مکان صحیح قرار دارند.")
    sys.exit(1)


class LicenseAutomationGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.config = ConfigManager()
        self.log_entries = []
        self.setup_window()
        self.create_widgets()
        self.load_settings()
        
    def setup_window(self):
        """تنظیمات پنجره اصلی"""
        self.root.title("🔐 نرم‌افزار خودکارساز لایسنس تکنولومی")
        self.root.geometry("900x750")
        self.root.resizable(True, True)
        
        # فونت‌ها
        self.default_font = ("Tahoma", 9)
        self.title_font = ("Tahoma", 12, "bold")
        self.log_font = ("Courier New", 9)
        
    def create_widgets(self):
        """ایجاد عناصر گرافیکی"""
        # فریم اصلی
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # عنوان
        title_label = ttk.Label(
            main_frame, 
            text="🚀 خودکارساز لایسنس وردپرس", 
            font=self.title_font
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # تنظیم grid weights
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(6, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        
        # بخش‌های مختلف
        self.create_file_selection(main_frame, row=1)
        self.create_product_settings(main_frame, row=2)
        self.create_license_settings(main_frame, row=3)
        self.create_security_settings(main_frame, row=4)
        self.create_buttons(main_frame, row=5)
        self.create_progress_section(main_frame, row=6)
        
    def create_file_selection(self, parent, row):
        """بخش انتخاب فایل"""
        file_frame = ttk.LabelFrame(parent, text="📁 انتخاب فایل افزونه/قالب", padding="10")
        file_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="فایل ZIP:", font=self.default_font).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        self.file_path_var = tk.StringVar()
        self.file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, font=self.default_font)
        self.file_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        self.browse_btn = ttk.Button(file_frame, text="انتخاب فایل", command=self.browse_file)
        self.browse_btn.grid(row=0, column=2)
        
        ttk.Label(file_frame, text="نوع:", font=self.default_font).grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        
        self.file_type_var = tk.StringVar(value="تشخیص خودکار")
        self.file_type_label = ttk.Label(file_frame, textvariable=self.file_type_var, font=self.default_font, foreground="blue")
        self.file_type_label.grid(row=1, column=1, sticky=tk.W, pady=(10, 0))
        
    def create_product_settings(self, parent, row):
        """بخش تنظیمات محصول"""
        product_frame = ttk.LabelFrame(parent, text="🛍️ تنظیمات محصول", padding="10")
        product_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        product_frame.grid_columnconfigure(1, weight=1)
        
        # نام محصول
        ttk.Label(product_frame, text="نام محصول:", font=self.default_font).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.product_name_var = tk.StringVar()
        ttk.Entry(product_frame, textvariable=self.product_name_var, font=self.default_font).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # شناسه محصول
        ttk.Label(product_frame, text="شناسه (Slug):", font=self.default_font).grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.product_slug_var = tk.StringVar()
        ttk.Entry(product_frame, textvariable=self.product_slug_var, font=self.default_font).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 10), pady=(10, 0))
        
        # سرور لایسنس
        ttk.Label(product_frame, text="سرور لایسنس:", font=self.default_font).grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.license_server_var = tk.StringVar(value="https://technolomi.com")
        ttk.Entry(product_frame, textvariable=self.license_server_var, font=self.default_font).grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(0, 10), pady=(10, 0))
        
        # کلید API
        ttk.Label(product_frame, text="کلید API:", font=self.default_font).grid(row=3, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.api_key_var = tk.StringVar()
        api_entry = ttk.Entry(product_frame, textvariable=self.api_key_var, font=self.default_font, show="*")
        api_entry.grid(row=3, column=1, sticky=(tk.W, tk.E), padx=(0, 10), pady=(10, 0))
        
    def create_license_settings(self, parent, row):
        """بخش تنظیمات لایسنس"""
        license_frame = ttk.LabelFrame(parent, text="⚙️ تنظیمات لایسنس", padding="10")
        license_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # بررسی دوره‌ای
        self.periodic_check_var = tk.BooleanVar(value=True)
        check_cb = ttk.Checkbutton(license_frame, text="بررسی دوره‌ای لایسنس", variable=self.periodic_check_var, 
                                  command=self.toggle_periodic_settings)
        check_cb.grid(row=0, column=0, sticky=tk.W, columnspan=2)
        
        # بازه زمانی
        self.interval_frame = ttk.Frame(license_frame)
        self.interval_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        ttk.Label(self.interval_frame, text="بازه زمانی:", font=self.default_font).grid(row=0, column=0, sticky=tk.W)
        self.interval_var = tk.StringVar(value="12")
        interval_spin = ttk.Spinbox(self.interval_frame, from_=1, to=168, textvariable=self.interval_var, width=10)
        interval_spin.grid(row=0, column=1, padx=(10, 5))
        ttk.Label(self.interval_frame, text="ساعت", font=self.default_font).grid(row=0, column=2)
        
        # رفتار در قطع اتصال
        ttk.Label(license_frame, text="در صورت قطع اتصال:", font=self.default_font).grid(row=2, column=0, sticky=tk.W, pady=(15, 5))
        
        self.connection_fail_var = tk.StringVar(value="continue")
        ttk.Radiobutton(license_frame, text="ادامه عملکرد (توصیه می‌شود)", 
                       variable=self.connection_fail_var, value="continue").grid(row=3, column=0, sticky=tk.W, padx=(20, 0))
        ttk.Radiobutton(license_frame, text="توقف عملکرد", 
                       variable=self.connection_fail_var, value="stop").grid(row=4, column=0, sticky=tk.W, padx=(20, 0))
        
    def create_security_settings(self, parent, row):
        """بخش تنظیمات امنیتی"""
        security_frame = ttk.LabelFrame(parent, text="🔒 تنظیمات امنیتی", padding="10")
        security_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # رمزنگاری کد
        self.obfuscate_var = tk.BooleanVar(value=False)  # غیرفعال به‌صورت پیش‌فرض
        obfuscate_cb = ttk.Checkbutton(security_frame, text="رمزنگاری کدهای لایسنس (توصیه نمی‌شود)", 
                       variable=self.obfuscate_var)
        obfuscate_cb.grid(row=0, column=0, sticky=tk.W)
        
        # توضیح رمزنگاری
        obfuscate_note = ttk.Label(security_frame, text="نکته: رمزنگاری ممکن است باعث خطای syntax شود", 
                                  font=("Tahoma", 8), foreground="red")
        obfuscate_note.grid(row=1, column=0, sticky=tk.W, padx=(20, 0))
        
        # چندین نقطه بررسی
        self.multiple_checks_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(security_frame, text="چندین نقطه بررسی در کد", 
                       variable=self.multiple_checks_var).grid(row=2, column=0, sticky=tk.W, pady=(10, 0))
        
        # اتصال به دامنه
        self.domain_binding_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(security_frame, text="محدود کردن به دامنه خاص", 
                       variable=self.domain_binding_var).grid(row=3, column=0, sticky=tk.W)
        
    def create_buttons(self, parent, row):
        """بخش دکمه‌ها"""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=row, column=0, columnspan=2, pady=(20, 10))
        
        # دکمه پردازش
        self.process_btn = ttk.Button(button_frame, text="🚀 شروع پردازش", command=self.start_processing)
        self.process_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # دکمه ذخیره تنظیمات
        self.save_settings_btn = ttk.Button(button_frame, text="💾 ذخیره تنظیمات", command=self.save_settings)
        self.save_settings_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # دکمه کپی لاگ
        self.copy_log_btn = ttk.Button(button_frame, text="📋 کپی لاگ", command=self.copy_log)
        self.copy_log_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # دکمه پاک کردن لاگ
        self.clear_log_btn = ttk.Button(button_frame, text="🗑️ پاک کردن لاگ", command=self.clear_log)
        self.clear_log_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # دکمه راهنما
        self.help_btn = ttk.Button(button_frame, text="❓ راهنما", command=self.show_help)
        self.help_btn.pack(side=tk.LEFT)
        
    def create_progress_section(self, parent, row):
        """بخش نمایش پیشرفت"""
        progress_frame = ttk.LabelFrame(parent, text="📊 وضعیت پردازش", padding="10")
        progress_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        progress_frame.grid_columnconfigure(0, weight=1)
        progress_frame.grid_rowconfigure(1, weight=1)
        
        # نوار پیشرفت
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # متن پیشرفت
        self.progress_text = scrolledtext.ScrolledText(
            progress_frame, 
            height=8, 
            font=self.log_font,
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.progress_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # تنظیم رنگ‌های مختلف برای انواع لاگ
        self.progress_text.tag_configure("success", foreground="green")
        self.progress_text.tag_configure("error", foreground="red")
        self.progress_text.tag_configure("warning", foreground="orange")
        self.progress_text.tag_configure("info", foreground="blue")
        
    def toggle_periodic_settings(self):
        """فعال/غیرفعال کردن تنظیمات دوره‌ای"""
        state = tk.NORMAL if self.periodic_check_var.get() else tk.DISABLED
        for widget in self.interval_frame.winfo_children():
            if isinstance(widget, (ttk.Spinbox, ttk.Entry)):
                widget.configure(state=state)
                
    def browse_file(self):
        """انتخاب فایل"""
        filename = filedialog.askopenfilename(
            title="انتخاب فایل افزونه یا قالب",
            filetypes=[("فایل‌های ZIP", "*.zip"), ("همه فایل‌ها", "*.*")]
        )
        
        if filename:
            self.file_path_var.set(filename)
            self.detect_file_type(filename)
            self.auto_fill_product_info(filename)
            
    def detect_file_type(self, filepath):
        """تشخیص نوع فایل"""
        try:
            import zipfile
            with zipfile.ZipFile(filepath, 'r') as zip_file:
                files = zip_file.namelist()
                
                # بررسی وجود فایل‌های مشخصه
                if any('style.css' in f for f in files) and any('index.php' in f for f in files):
                    if any('functions.php' in f for f in files):
                        self.file_type_var.set("🎨 قالب وردپرس")
                        return "theme"
                elif any(f.endswith('.php') for f in files):
                    # بررسی header افزونه
                    for file in files:
                        if file.endswith('.php'):
                            try:
                                content = zip_file.read(file).decode('utf-8', errors='ignore')
                                if 'Plugin Name:' in content:
                                    self.file_type_var.set("🔌 افزونه وردپرس")
                                    return "plugin"
                            except:
                                continue
                                
            self.file_type_var.set("❓ نامشخص")
            return "unknown"
            
        except Exception as e:
            self.file_type_var.set("❌ خطا در تشخیص")
            self.log_progress(f"خطا در تشخیص نوع فایل: {str(e)}", "error")
            return "error"
            
    def auto_fill_product_info(self, filepath):
        """تکمیل خودکار اطلاعات محصول"""
        filename = Path(filepath).stem
        
        # پاک کردن کاراکترهای غیرمجاز و تولید slug
        slug = filename.lower().replace(' ', '-').replace('_', '-')
        slug = ''.join(c for c in slug if c.isalnum() or c == '-')
        
        if not self.product_name_var.get():
            self.product_name_var.set(filename)
            
        if not self.product_slug_var.get():
            self.product_slug_var.set(slug)
            
    def start_processing(self):
        """شروع پردازش در thread جداگانه"""
        if not self.validate_inputs():
            return
            
        # غیرفعال کردن دکمه
        self.process_btn.configure(state=tk.DISABLED, text="در حال پردازش...")
        
        # پاک کردن لاگ قبلی
        self.clear_log()
        
        # شروع thread
        self.processing_thread = threading.Thread(target=self.process_file)
        self.processing_thread.daemon = True
        self.processing_thread.start()
        
    def validate_inputs(self):
        """اعتبارسنجی ورودی‌ها"""
        if not self.file_path_var.get():
            messagebox.showerror("خطا", "لطفاً فایل را انتخاب کنید")
            return False
            
        if not os.path.exists(self.file_path_var.get()):
            messagebox.showerror("خطا", "فایل انتخاب شده وجود ندارد")
            return False
            
        if not self.product_name_var.get().strip():
            messagebox.showerror("خطا", "لطفاً نام محصول را وارد کنید")
            return False
            
        if not self.product_slug_var.get().strip():
            messagebox.showerror("خطا", "لطفاً شناسه محصول را وارد کنید")
            return False
            
        if not self.api_key_var.get().strip():
            messagebox.showerror("خطا", "لطفاً کلید API را وارد کنید")
            return False
            
        return True
        
    def process_file(self):
        """پردازش اصلی فایل"""
        try:
            self.log_progress("🚀 شروع پردازش...", "info")
            
            # تنظیمات
            settings = {
                'product_name': self.product_name_var.get(),
                'product_slug': self.product_slug_var.get(),
                'license_server': self.license_server_var.get(),
                'api_key': self.api_key_var.get(),
                'periodic_check': self.periodic_check_var.get(),
                'check_interval': int(self.interval_var.get()),
                'connection_fail_action': self.connection_fail_var.get(),
                'obfuscate_code': self.obfuscate_var.get(),
                'multiple_checks': self.multiple_checks_var.get(),
                'domain_binding': self.domain_binding_var.get(),
                'timeout': 30
            }
            
            # هشدار در صورت فعال بودن رمزنگاری
            if settings['obfuscate_code']:
                self.log_progress("⚠️ رمزنگاری فعال است - در صورت بروز خطا غیرفعال کنید", "warning")
            else:
                self.log_progress("ℹ️ رمزنگاری غیرفعال است (برای جلوگیری از خطای syntax)", "info")
            
            # تشخیص نوع فایل
            file_type = self.detect_file_type(self.file_path_var.get())
            
            if file_type == "plugin":
                processor = PluginProcessor(settings, self.log_progress, self.update_progress)
            elif file_type == "theme":
                processor = ThemeProcessor(settings, self.log_progress, self.update_progress)
            else:
                raise Exception("نوع فایل قابل پردازش نیست")
                
            # پردازش
            output_path = processor.process(self.file_path_var.get())
            
            self.log_progress("✅ پردازش با موفقیت تکمیل شد!", "success")
            self.log_progress(f"📁 فایل خروجی: {output_path}", "success")
            
            if not settings['obfuscate_code']:
                self.log_progress("💡 نکته: رمزنگاری غیرفعال بود", "info")
            
            # نمایش پیام موفقیت
            message = f"پردازش با موفقیت تکمیل شد!\n\nفایل خروجی:\n{output_path}"
            if not settings['obfuscate_code']:
                message += "\n\nنکته: رمزنگاری غیرفعال بود تا از خطای syntax جلوگیری شود."
                
            self.root.after(0, lambda: messagebox.showinfo("موفقیت", message))
            
        except Exception as e:
            error_msg = f"❌ خطا: {str(e)}"
            self.log_progress(error_msg, "error")
            
            # اگر خطا مربوط به syntax است، پیشنهاد غیرفعال کردن رمزنگاری
            if "syntax" in str(e).lower() or "parse" in str(e).lower():
                error_msg += "\n\n💡 پیشنهاد: رمزنگاری را غیرفعال کنید"
                
            self.root.after(0, lambda: messagebox.showerror("خطا", error_msg))
            
        finally:
            # فعال کردن دکمه
            self.root.after(0, lambda: self.process_btn.configure(
                state=tk.NORMAL, text="🚀 شروع پردازش"
            ))
            
    def log_progress(self, message, log_type="info"):
        """ثبت پیشرفت با پشتیبانی از انواع مختلف لاگ"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        
        # اضافه کردن به لیست لاگ‌ها
        self.log_entries.append(log_message)
        
        def update_ui():
            self.progress_text.configure(state=tk.NORMAL)
            
            # اضافه کردن متن با رنگ مناسب
            self.progress_text.insert(tk.END, log_message + "\n", log_type)
            
            # scroll به انتها
            self.progress_text.see(tk.END)
            self.progress_text.configure(state=tk.DISABLED)
            
        self.root.after(0, update_ui)
        
    def update_progress(self, percentage):
        """به‌روزرسانی نوار پیشرفت"""
        self.root.after(0, lambda: self.progress_var.set(percentage))
        
    def copy_log(self):
        """کپی کردن لاگ‌ها به clipboard"""
        if not self.log_entries:
            messagebox.showinfo("اطلاع", "هیچ لاگی برای کپی وجود ندارد")
            return
            
        log_text = "\n".join(self.log_entries)
        
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(log_text)
            messagebox.showinfo("موفقیت", "لاگ‌ها با موفقیت کپی شدند")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در کپی کردن: {str(e)}")
            
    def clear_log(self):
        """پاک کردن لاگ‌ها"""
        self.log_entries.clear()
        
        def update_ui():
            self.progress_text.configure(state=tk.NORMAL)
            self.progress_text.delete(1.0, tk.END)
            self.progress_text.configure(state=tk.DISABLED)
            
        self.root.after(0, update_ui)
        
    def save_settings(self):
        """ذخیره تنظیمات"""
        settings = {
            'license_server': self.license_server_var.get(),
            'api_key': self.api_key_var.get(),
            'periodic_check': self.periodic_check_var.get(),
            'check_interval': self.interval_var.get(),
            'connection_fail_action': self.connection_fail_var.get(),
            'obfuscate_code': self.obfuscate_var.get(),
            'multiple_checks': self.multiple_checks_var.get(),
            'domain_binding': self.domain_binding_var.get()
        }
        
        try:
            self.config.save_settings(settings)
            messagebox.showinfo("موفقیت", "تنظیمات ذخیره شد")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ذخیره تنظیمات: {str(e)}")
            
    def load_settings(self):
        """بارگذاری تنظیمات"""
        try:
            settings = self.config.load_settings()
            
            self.license_server_var.set(settings.get('license_server', 'https://technolomi.com'))
            self.api_key_var.set(settings.get('api_key', ''))
            self.periodic_check_var.set(settings.get('periodic_check', True))
            self.interval_var.set(settings.get('check_interval', '12'))
            self.connection_fail_var.set(settings.get('connection_fail_action', 'continue'))
            self.obfuscate_var.set(settings.get('obfuscate_code', False))  # پیش‌فرض غیرفعال
            self.multiple_checks_var.set(settings.get('multiple_checks', True))
            self.domain_binding_var.set(settings.get('domain_binding', True))
            
        except:
            pass  # استفاده از مقادیر پیش‌فرض
            
    def show_help(self):
        """نمایش راهنما"""
        help_text = """
🔐 راهنمای نرم‌افزار خودکارساز لایسنس

📋 مراحل کار:
1. فایل ZIP افزونه یا قالب را انتخاب کنید
2. اطلاعات محصول را تکمیل کنید  
3. تنظیمات لایسنس را مطابق نیاز تغییر دهید
4. روی "شروع پردازش" کلیک کنید

⚙️ تنظیمات مهم:
• بررسی دوره‌ای: برای چک کردن لایسنس در بازه‌های زمانی
• رفتار قطع اتصال: چه کاری انجام دهد اگر سرور در دسترس نباشد
• رمزنگاری: ممکن است باعث خطای syntax شود (توصیه نمی‌شود)

🔒 امنیت:
این نرم‌افزار کدهای لایسنس را در چندین نقطه از افزونه قرار می‌دهد
تا امکان دور زدن آن وجود نداشته باشد.

⚠️ نکات مهم:
• رمزنگاری کدها ممکن است باعث خطای syntax شود
• در صورت بروز خطا، رمزنگاری را غیرفعال کنید
• همیشه قبل از استفاده، افزونه تولید شده را تست کنید

📞 پشتیبانی: technolomi.com
        """
        
        help_window = tk.Toplevel(self.root)
        help_window.title("راهنما")
        help_window.geometry("600x500")
        help_window.resizable(True, True)
        
        text_widget = scrolledtext.ScrolledText(
            help_window, 
            wrap=tk.WORD, 
            font=self.default_font, 
            padx=10, 
            pady=10
        )
        text_widget.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        text_widget.insert(tk.END, help_text)
        text_widget.configure(state=tk.DISABLED)
        
        # دکمه بستن
        close_btn = ttk.Button(help_window, text="بستن", command=help_window.destroy)
        close_btn.pack(pady=5)
        
    def run(self):
        """اجرای برنامه"""
        try:
            # مدیریت بستن پنجره
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            
            # شروع حلقه اصلی
            self.root.mainloop()
            
        except Exception as e:
            self.log_progress(f"❌ خطا در راه‌اندازی برنامه: {str(e)}", "error")
            messagebox.showerror("خطا", f"خطا در راه‌اندازی برنامه:\n{str(e)}")
            
    def on_closing(self):
        """مدیریت بستن برنامه"""
        if hasattr(self, 'processing_thread') and self.processing_thread.is_alive():
            result = messagebox.askyesno(
                "تأیید خروج", 
                "پردازش در حال انجام است. آیا مطمئن هستید که می‌خواهید خروج کنید؟"
            )
            if not result:
                return
                
        # ذخیره تنظیمات قبل از خروج
        try:
            settings = {
                'license_server': self.license_server_var.get(),
                'api_key': self.api_key_var.get(),
                'periodic_check': self.periodic_check_var.get(),
                'check_interval': self.interval_var.get(),
                'connection_fail_action': self.connection_fail_var.get(),
                'obfuscate_code': self.obfuscate_var.get(),
                'multiple_checks': self.multiple_checks_var.get(),
                'domain_binding': self.domain_binding_var.get()
            }
            self.config.save_settings(settings)
        except:
            pass
            
        self.root.destroy()


def main():
    """تابع اصلی برنامه"""
    try:
        # بررسی نسخه Python
        if sys.version_info < (3, 7):
            print("خطا: این برنامه نیاز به Python 3.7 یا بالاتر دارد")
            sys.exit(1)
            
        # بررسی وجود tkinter
        try:
            import tkinter
        except ImportError:
            print("خطا: tkinter نصب نیست. لطفاً Python با پشتیبانی GUI نصب کنید")
            sys.exit(1)
            
        # ایجاد و اجرای برنامه
        app = LicenseAutomationGUI()
        app.run()
        
    except KeyboardInterrupt:
        print("\nبرنامه توسط کاربر متوقف شد")
        sys.exit(0)
        
    except Exception as e:
        print(f"خطا در اجرای برنامه: {e}")
        import traceback
        traceback.print_exc()
        
        # تلاش برای نمایش خطا به کاربر
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "خطای اجرا",
                f"خطا در اجرای برنامه:\n\n{str(e)}\n\nلطفاً console را بررسی کنید"
            )
            root.destroy()
        except:
            pass
        
        sys.exit(1)


if __name__ == "__main__":
    main()