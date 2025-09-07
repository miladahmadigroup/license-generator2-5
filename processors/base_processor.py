def safe_write_file(self, file_path, content, encoding='utf-8'):
        """نوشتن امن فایل با مدیریت encoding و بررسی syntax"""
        try:
            # بررسی وجود دایرکتوری والدین
            directory = os.path.dirname(file_path)
            if not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
                self.log(f"📁 ایجاد دایرکتوری: {directory}")
            
            # بررسی مجوز نوشتن در دایرکتوری
            if not os.access(directory, os.W_OK):
                self.log(f"❌ عدم دسترسی نوشتن در {directory}")
                try:
                    os.chmod(directory, 0o755)
                    self.log(f"🔧 تغییر مجوز دایرکتوری: {directory}")
                except Exception as e:
                    self.log(f"❌ خطا در تغییر مجوز: {e}")
                    return False
            
            # بررسی syntax قبل از نوشتن (فقط برای فایل‌های PHP)
            if file_path.endswith('.php'):
                is_valid, error_msg = self.validate_php_syntax(content)
                if not is_valid:
                    self.log(f"❌ خطای syntax در {os.path.basename(file_path)}: {error_msg}", "error")
                    
                    # اگر خطا مربوط به رمزنگاری است، محتوا را پاک کن
                    if "رمزنگاری" in error_msg or "base64" in error_msg.lower():
                        self.log(f"🔧 تلاش برای پاک کردن رمزنگاری از {os.path.basename(file_path)}", "warning")
                        content = self.clean_obfuscated_content(content)
                        
                        # بررسی مجدد
                        is_valid, error_msg = self.validate_php_syntax(content)
                        if not is_valid:
                            self.log(f"❌ خطای syntax همچنان وجود دارد: {error_msg}", "error")
                            return False
                        else:
                            self.log(f"✅ syntax بعد از پاک کردن رمزنگاری معتبر شد", "success")
            
            # اگر فایل وجود دارد، پشتیبان‌گیری کن
            if os.path.exists(file_path):
                backup_path = self.create_safe_backup(file_path)
                if backup_path:
                    self.log(f"💾 پشتیبان‌گیری: {os.path.basename(backup_path)}")
            
            # تلاش برای نوشتن با encoding های مختلف
            encodings_to_try = [encoding, 'utf-8', 'utf-8-sig', 'latin-1']
            
            for enc in encodings_to_try:
                try:
                    with open(file_path, 'w', encoding=enc, errors='replace') as f:
                        f.write(content)
                    
                    # اگر موفقیت‌آمیز بود، بررسی محتوا
                    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
                        self.log(f"✅ فایل {os.path.basename(file_path)} با موفقیت ایجاد شد (encoding: {enc})")
                        return True
                        
                except UnicodeEncodeError:
                    continue
                except PermissionError as e:
                    self.log(f"❌ خطای مجوز در نوشتن {file_path}: {e}")
                    return False
                except Exception as e:
                    self.log(f"❌ خطا در نوشتن#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
کلاس پایه برای پردازشگرها
"""

from abc import ABC, abstractmethod
import os
import hashlib
import base64
import re
import shutil
import tempfile


class BaseProcessor(ABC):
    def __init__(self, settings, log_callback, progress_callback):
        self.settings = settings
        self.log = log_callback
        self.update_progress = progress_callback
        
    @abstractmethod
    def process(self, input_file):
        """متد اصلی پردازش که باید در کلاس‌های فرزند پیاده‌سازی شود"""
        pass
        
    def generate_unique_id(self, base_string=""):
        """تولید شناسه منحصر به فرد"""
        data = f"{base_string}_{self.settings['product_slug']}_{self.settings['api_key'][:10]}"
        return hashlib.md5(data.encode('utf-8')).hexdigest()[:12]
        
    def encode_string(self, text):
        """رمزنگاری ساده رشته"""
        try:
            return base64.b64encode(text.encode('utf-8')).decode('ascii')
        except Exception as e:
            self.log(f"⚠️ خطا در رمزنگاری رشته: {e}")
            return text
        
    def decode_string(self, encoded_text):
        """رمزگشایی رشته"""
        try:
            return base64.b64decode(encoded_text.encode('ascii')).decode('utf-8')
        except:
            return encoded_text
            
    def sanitize_filename(self, filename):
        """پاک کردن نام فایل از کاراکترهای غیرمجاز"""
        import re
        # حذف کاراکترهای غیرمجاز
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        # جایگزینی فاصله با dash
        filename = re.sub(r'\s+', '-', filename)
        # حذف dash های متوالی
        filename = re.sub(r'-+', '-', filename)
        # حذف dash از ابتدا و انتها
        filename = filename.strip('-')
        return filename
        
    def validate_php_syntax(self, php_code):
        """بررسی صحت نحوی کد PHP - بهبود یافته"""
        try:
            # بررسی تگ‌های PHP
            if php_code.count('<?php') == 0:
                return False, "تگ شروع PHP یافت نشد"
            
            # بررسی براکت‌ها
            open_braces = php_code.count('{')
            close_braces = php_code.count('}')
            
            if open_braces != close_braces:
                return False, f"تعداد براکت‌های باز ({open_braces}) و بسته ({close_braces}) برابر نیست"
            
            # بررسی پرانتزها
            open_parens = php_code.count('(')
            close_parens = php_code.count(')')
            
            if open_parens != close_parens:
                return False, f"تعداد پرانتزهای باز ({open_parens}) و بسته ({close_parens}) برابر نیست"
            
            # بررسی کوتیشن‌های تک (در حالت ساده)
            single_quotes_count = 0
            in_double_quote = False
            escaped = False
            
            for i, char in enumerate(php_code):
                if escaped:
                    escaped = False
                    continue
                    
                if char == '\\':
                    escaped = True
                    continue
                    
                if char == '"' and not escaped:
                    in_double_quote = not in_double_quote
                elif char == "'" and not in_double_quote and not escaped:
                    single_quotes_count += 1
            
            if single_quotes_count % 2 != 0:
                return False, "کوتیشن‌های تک بسته نشده‌اند"
            
            # بررسی رشته‌های مشکوک (رمزنگاری شده)
            suspicious_patterns = [
                r'eJw[A-Za-z0-9+/]+=*',  # base64 شروع با eJw
                r'[\'"][A-Za-z0-9+/]{50,}=*[\'"]',  # رشته‌های base64 طولانی در کوتیشن
                r'function\s+[A-Za-z0-9_]{30,}',  # نام‌های تابع خیلی طولانی
                r'class\s+[A-Za-z0-9_]{30,}',  # نام‌های کلاس خیلی طولانی
                r'variable\s+[A-Za-z0-9_]{30,}',  # نام‌های متغیر خیلی طولانی
            ]
            
            for pattern in suspicious_patterns:
                matches = re.findall(pattern, php_code)
                if matches:
                    self.log(f"⚠️ کد احتمالاً دارای رمزنگاری نامناسب: {pattern}", "warning")
                    return False, "کد احتمالاً دارای رمزنگاری نامناسب است"
            
            # بررسی کلاس‌ها
            if 'class ' in php_code:
                class_pattern = r'class\s+(\w+).*?\{'
                matches = re.findall(class_pattern, php_code, re.IGNORECASE | re.DOTALL)
                if matches:
                    for class_name in matches:
                        # بررسی که نام کلاس معتبر باشد
                        if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', class_name):
                            return False, f"نام کلاس '{class_name}' نامعتبر است"
                        
                        # بررسی طولانی نبودن نام کلاس
                        if len(class_name) > 50:
                            return False, f"نام کلاس '{class_name}' خیلی طولانی است"
            
            # بررسی توابع
            function_pattern = r'function\s+(\w+)\s*\('
            matches = re.findall(function_pattern, php_code, re.IGNORECASE)
            for func_name in matches:
                if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', func_name):
                    return False, f"نام تابع '{func_name}' نامعتبر است"
                    
                if len(func_name) > 50:
                    return False, f"نام تابع '{func_name}' خیلی طولانی است"
            
            # بررسی متغیرها
            variable_pattern = r'\$([a-zA-Z_][a-zA-Z0-9_]*)'
            matches = re.findall(variable_pattern, php_code)
            for var_name in matches:
                if len(var_name) > 50:
                    return False, f"نام متغیر '{var_name}' خیلی طولانی است"
            
            # بررسی نحو پایه PHP
            basic_syntax_errors = [
                (r'<\?php\s*<\?php', 'تگ PHP تکراری'),
                (r'\?\>\s*\?\>', 'تگ بسته PHP تکراری'),
                (r';;+', 'نقطه ویرگول اضافی'),
                (r'\)\s*\(', 'پرانتز بسته و باز متوالی بدون operator'),
            ]
            
            for pattern, error_msg in basic_syntax_errors:
                if re.search(pattern, php_code):
                    return False, error_msg
            
            return True, "کد معتبر است"
            
        except Exception as e:
            return False, f"خطا در بررسی syntax: {str(e)}"
        
    def backup_file(self, file_path):
        """پشتیبان‌گیری از فایل"""
        backup_path = file_path + '.backup'
        
        try:
            shutil.copy2(file_path, backup_path)
            return backup_path
        except Exception as e:
            self.log(f"⚠️ خطا در پشتیبان‌گیری {file_path}: {e}")
            return None
            
    def restore_file(self, backup_path):
        """بازیابی فایل از پشتیبان"""
        if not os.path.exists(backup_path):
            return False
            
        original_path = backup_path.replace('.backup', '')
        
        try:
            shutil.copy2(backup_path, original_path)
            os.remove(backup_path)
            return True
        except Exception as e:
            self.log(f"⚠️ خطا در بازیابی {original_path}: {e}")
            return False
            
    def safe_write_file(self, file_path, content, encoding='utf-8'):
        """نوشتن امن فایل با مدیریت encoding و بررسی syntax"""
        try:
            # بررسی وجود دایرکتوری والدین
            directory = os.path.dirname(file_path)
            if not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
                self.log(f"📁 ایجاد دایرکتوری: {directory}")
            
            # بررسی مجوز نوشتن در دایرکتوری
            if not os.access(directory, os.W_OK):
                self.log(f"❌ عدم دسترسی نوشتن در {directory}")
                try:
                    os.chmod(directory, 0o755)
                    self.log(f"🔧 تغییر مجوز دایرکتوری: {directory}")
                except Exception as e:
                    self.log(f"❌ خطا در تغییر مجوز: {e}")
                    return False
            
            # بررسی syntax قبل از نوشتن (فقط برای فایل‌های PHP)
            if file_path.endswith('.php'):
                is_valid, error_msg = self.validate_php_syntax(content)
                if not is_valid:
                    self.log(f"❌ خطای syntax در {os.path.basename(file_path)}: {error_msg}", "error")
                    
                    # اگر خطا مربوط به رمزنگاری است، محتوا را پاک کن
                    if "رمزنگاری" in error_msg or "base64" in error_msg.lower():
                        self.log(f"🔧 تلاش برای پاک کردن رمزنگاری از {os.path.basename(file_path)}", "warning")
                        content = self.clean_obfuscated_content(content)
                        
                        # بررسی مجدد
                        is_valid, error_msg = self.validate_php_syntax(content)
                        if not is_valid:
                            self.log(f"❌ خطای syntax همچنان وجود دارد: {error_msg}", "error")
                            return False
                        else:
                            self.log(f"✅ syntax بعد از پاک کردن رمزنگاری معتبر شد", "success")
            
            # اگر فایل وجود دارد، پشتیبان‌گیری کن
            if os.path.exists(file_path):
                backup_path = self.create_safe_backup(file_path)
                if backup_path:
                    self.log(f"💾 پشتیبان‌گیری: {os.path.basename(backup_path)}")
            
            # تلاش برای نوشتن با encoding های مختلف
            encodings_to_try = [encoding, 'utf-8', 'utf-8-sig', 'latin-1']
            
            for enc in encodings_to_try:
                try:
                    with open(file_path, 'w', encoding=enc, errors='replace') as f:
                        f.write(content)
                    
                    # اگر موفقیت‌آمیز بود، بررسی محتوا
                    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
                        self.log(f"✅ فایل {os.path.basename(file_path)} با موفقیت ایجاد شد (encoding: {enc})")
                        return True
                        
                except UnicodeEncodeError:
                    continue
                except PermissionError as e:
                    self.log(f"❌ خطای مجوز در نوشتن {file_path}: {e}")
                    return False
                except Exception as e:
                    self.log(f"❌ خطا در نوشتن با encoding {enc}: {e}")
                    continue
            
            # اگر هیچ encoding کار نکرد
            self.log(f"❌ نتوانست فایل {file_path} را با هیچ encoding ایجاد کند")
            return False
            
        except Exception as e:
            self.log(f"❌ خطای کلی در safe_write_file: {e}")
            return False
            
    def create_directory_safely(self, directory_path):
        """ایجاد امن دایرکتوری با مدیریت مجوزها"""
        try:
            if os.path.exists(directory_path):
                return True
                
            # ایجاد دایرکتوری با مجوزهای مناسب
            os.makedirs(directory_path, mode=0o755, exist_ok=True)
            
            # بررسی ایجاد موفقیت‌آمیز
            if os.path.exists(directory_path):
                self.log(f"📁 دایرکتوری ایجاد شد: {os.path.basename(directory_path)}")
                return True
            else:
                self.log(f"❌ نتوانست دایرکتوری {directory_path} را ایجاد کند")
                return False
                
        except PermissionError as e:
            self.log(f"❌ خطای مجوز در ایجاد دایرکتوری {directory_path}: {e}")
            
            # تلاش برای ایجاد در مکان جایگزین
            try:
                import tempfile
                temp_dir = tempfile.gettempdir()
                alt_path = os.path.join(temp_dir, os.path.basename(directory_path))
                os.makedirs(alt_path, mode=0o755, exist_ok=True)
                
                if os.path.exists(alt_path):
                    self.log(f"📁 دایرکتوری جایگزین ایجاد شد: {alt_path}")
                    return True
                    
            except Exception as e2:
                self.log(f"❌ خطا در ایجاد دایرکتوری جایگزین: {e2}")
                
            return False
            
        except Exception as e:
            self.log(f"❌ خطا در ایجاد دایرکتوری {directory_path}: {e}")
            return False
            
    def create_safe_backup(self, file_path):
        """ایجاد پشتیبان امن با timestamp"""
        if not os.path.exists(file_path):
            return None
            
        try:
            # ایجاد نام فایل پشتیبان با timestamp
            import time
            timestamp = int(time.time())
            backup_name = f"{os.path.basename(file_path)}.backup.{timestamp}"
            backup_dir = os.path.join(os.path.dirname(file_path), 'backup')
            
            # ایجاد پوشه backup اگر وجود ندارد
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir, mode=0o755, exist_ok=True)
            
            backup_path = os.path.join(backup_dir, backup_name)
            
            # کپی فایل
            shutil.copy2(file_path, backup_path)
            
            return backup_path
            
        except Exception as e:
            self.log(f"⚠️ خطا در ایجاد پشتیبان امن: {e}")
            return None
            
    def handle_permission_error(self, file_path, operation="write"):
        """مدیریت خطاهای مجوز"""
        try:
            directory = os.path.dirname(file_path)
            
            # بررسی مجوزهای فعلی
            current_perms = oct(os.stat(directory).st_mode)[-3:]
            self.log(f"🔍 مجوزهای فعلی {directory}: {current_perms}")
            
            # تلاش برای تغییر مجوزها
            if operation == "write":
                os.chmod(directory, 0o755)
                self.log(f"🔧 مجوزهای دایرکتوری به 755 تغییر یافت")
                
                if os.path.exists(file_path):
                    os.chmod(file_path, 0o644)
                    self.log(f"🔧 مجوزهای فایل به 644 تغییر یافت")
                    
            return True
            
        except Exception as e:
            self.log(f"❌ خطا در تغییر مجوزها: {e}")
            return False
            
    def get_writable_directory(self):
        """دریافت دایرکتوری قابل نوشتن"""
        candidates = [
            os.getcwd(),
            os.path.expanduser("~"),
            tempfile.gettempdir(),
            "/tmp" if os.name != "nt" else os.environ.get("TEMP", "C:\\temp")
        ]
        
        for directory in candidates:
            try:
                if os.path.exists(directory) and os.access(directory, os.W_OK):
                    test_file = os.path.join(directory, "test_write.tmp")
                    with open(test_file, 'w') as f:
                        f.write("test")
                    os.remove(test_file)
                    return directory
            except:
                continue
                
        # اگر هیچ دایرکتوری قابل نوشتن پیدا نشد
        return None
            
    def clean_obfuscated_content(self, content):
        """پاک کردن محتوای رمزنگاری شده"""
        try:
            # حذف رشته‌های base64 طولانی
            content = re.sub(r'[\'"][A-Za-z0-9+/]{30,}=*[\'"]', '""', content)
            
            # حذف رشته‌های مشکوک
            content = re.sub(r'eJw[A-Za-z0-9+/]+=*', '""', content)
            
            # جایگزینی base64_decode با رشته خالی
            content = re.sub(r'base64_decode\s*\(\s*[\'"][^\'\"]*[\'"]\s*\)', '""', content)
            
            # پاک کردن کامنت‌های رمزنگاری
            content = re.sub(r'//.*?base64.*?\n', '\n', content)
            content = re.sub(r'/\*.*?base64.*?\*/', '', content, flags=re.DOTALL)
            
            return content
            
        except Exception as e:
            self.log(f"⚠️ خطا در پاک کردن رمزنگاری: {e}")
            return content
            
    def safe_read_file(self, file_path):
        """خواندن امن فایل با مدیریت encoding"""
        try:
            # ابتدا تلاش با UTF-8
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                # تلاش با UTF-8 + BOM
                with open(file_path, 'r', encoding='utf-8-sig') as f:
                    return f.read()
            except UnicodeDecodeError:
                try:
                    # تلاش با cp1252 (Windows)
                    with open(file_path, 'r', encoding='cp1252') as f:
                        return f.read()
                except UnicodeDecodeError:
                    try:
                        # آخرین تلاش با latin-1
                        with open(file_path, 'r', encoding='latin-1') as f:
                            return f.read()
                    except Exception as e:
                        self.log(f"❌ خطا در خواندن فایل {file_path}: {e}")
                        return None
        except Exception as e:
            self.log(f"❌ خطا در خواندن فایل {file_path}: {e}")
            return None
            
    def normalize_line_endings(self, content):
        """یکسان کردن پایان خطوط"""
        # تبدیل CRLF و CR به LF
        content = content.replace('\r\n', '\n')
        content = content.replace('\r', '\n')
        return content
        
    def clean_php_content(self, content):
        """تمیز کردن محتوای PHP"""
        # حذف فاصله‌های اضافی
        content = content.strip()
        
        # اطمینان از وجود تگ باز PHP
        if not content.startswith('<?php'):
            content = '<?php\n' + content
            
        # یکسان کردن پایان خطوط
        content = self.normalize_line_endings(content)
        
        return content
        
    def generate_secure_token(self, length=16):
        """تولید توکن امنیتی"""
        import secrets
        import string
        
        alphabet = string.ascii_letters + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))
        
    def calculate_file_hash(self, file_path):
        """محاسبه hash فایل"""
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
                return hashlib.sha256(content).hexdigest()
        except Exception as e:
            self.log(f"⚠️ خطا در محاسبه hash فایل {file_path}: {e}")
            return None
            
    def create_directory_safely(self, directory_path):
        """ایجاد امن دایرکتوری"""
        try:
            os.makedirs(directory_path, exist_ok=True)
            return True
        except Exception as e:
            self.log(f"❌ خطا در ایجاد دایرکتوری {directory_path}: {e}")
            return False
            
    def is_text_file(self, file_path):
        """بررسی اینکه آیا فایل متنی است"""
        try:
            with open(file_path, 'rb') as f:
                chunk = f.read(1024)
                
            # بررسی وجود کاراکترهای null
            if b'\x00' in chunk:
                return False
                
            # تلاش برای decode کردن
            try:
                chunk.decode('utf-8')
                return True
            except UnicodeDecodeError:
                try:
                    chunk.decode('latin-1')
                    return True
                except:
                    return False
                    
        except Exception:
            return False
            
    def get_file_extension(self, file_path):
        """دریافت پسوند فایل"""
        return os.path.splitext(file_path)[1].lower()
        
    def format_bytes(self, bytes_size):
        """فرمت کردن اندازه فایل"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.1f} TB"
        
    def log_file_info(self, file_path, action="Processing"):
        """لاگ اطلاعات فایل"""
        try:
            stat = os.stat(file_path)
            size = self.format_bytes(stat.st_size)
            filename = os.path.basename(file_path)
            
            self.log(f"📄 {action} {filename} ({size})")
            
        except Exception as e:
            self.log(f"⚠️ خطا در دریافت اطلاعات فایل {file_path}: {e}")
            
    def validate_settings(self):
        """اعتبارسنجی تنظیمات"""
        required_keys = ['product_name', 'product_slug', 'license_server', 'api_key']
        
        for key in required_keys:
            if not self.settings.get(key):
                raise ValueError(f"تنظیم {key} الزامی است")
                
        # بررسی فرمت URL
        license_server = self.settings.get('license_server', '')
        if not (license_server.startswith('http://') or license_server.startswith('https://')):
            raise ValueError("آدرس سرور لایسنس باید با http:// یا https:// شروع شود")
            
        # بررسی slug
        slug = self.settings.get('product_slug', '')
        if not re.match(r'^[a-z0-9-]+$', slug):
            raise ValueError("شناسه محصول فقط می‌تواند شامل حروف کوچک، اعداد و خط تیره باشد")
            
        return True
        
    def create_safe_backup(self, file_path):
        """ایجاد پشتیبان امن"""
        if not os.path.exists(file_path):
            return None
            
        try:
            # ایجاد پوشه backup در همان مکان
            backup_dir = os.path.join(os.path.dirname(file_path), 'backup')
            self.create_directory_safely(backup_dir)
            
            # نام فایل پشتیبان با timestamp
            import time
            timestamp = int(time.time())
            filename = os.path.basename(file_path)
            backup_filename = f"{timestamp}_{filename}"
            backup_path = os.path.join(backup_dir, backup_filename)
            
            # کپی فایل
            shutil.copy2(file_path, backup_path)
            
            return backup_path
            
        except Exception as e:
            self.log(f"⚠️ خطا در ایجاد پشتیبان امن: {e}")
            return None
            
    def clean_temp_files(self, temp_dir):
        """پاک کردن فایل‌های موقت"""
        try:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
                self.log("🧹 فایل‌های موقت پاک شدند")
        except Exception as e:
            self.log(f"⚠️ خطا در پاک کردن فایل‌های موقت: {e}")
            
    def verify_file_integrity(self, file_path, expected_extensions=None):
        """بررسی یکپارچگی فایل"""
        if not os.path.exists(file_path):
            return False, "فایل وجود ندارد"
            
        try:
            # بررسی پسوند
            if expected_extensions:
                ext = self.get_file_extension(file_path)
                if ext not in expected_extensions:
                    return False, f"پسوند فایل ({ext}) معتبر نیست"
            
            # بررسی اندازه فایل
            size = os.path.getsize(file_path)
            if size == 0:
                return False, "فایل خالی است"
                
            if size > 100 * 1024 * 1024:  # 100MB
                return False, "فایل خیلی بزرگ است (بیش از 100MB)"
            
            # بررسی قابلیت خواندن
            content = self.safe_read_file(file_path)
            if content is None:
                return False, "فایل قابل خواندن نیست"
                
            return True, "فایل معتبر است"
            
        except Exception as e:
            return False, f"خطا در بررسی فایل: {str(e)}"
            
    def process_template_variables(self, content, variables):
        """پردازش متغیرهای template"""
        try:
            for key, value in variables.items():
                if isinstance(value, str):
                    content = content.replace(key, value)
                else:
                    content = content.replace(key, str(value))
            return content
        except Exception as e:
            self.log(f"⚠️ خطا در پردازش متغیرهای template: {e}")
            return content
            
    def escape_php_string(self, text):
        """escape کردن رشته برای استفاده در PHP"""
        # escape کاراکترهای خاص
        text = text.replace('\\', '\\\\')
        text = text.replace("'", "\\'")
        text = text.replace('"', '\\"')
        text = text.replace('\n', '\\n')
        text = text.replace('\r', '\\r')
        text = text.replace('\t', '\\t')
        return text
        
    def minimize_php_code(self, content):
        """کمینه کردن کد PHP (حذف کامنت‌ها و فاصله‌های اضافی)"""
        try:
            # حذف کامنت‌های تک خطی
            content = re.sub(r'//.*?$', '', content, flags=re.MULTILINE)
            
            # حذف کامنت‌های چند خطی
            content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
            
            # حذف خطوط خالی اضافی
            content = re.sub(r'\n\s*\n', '\n', content)
            
            # حذف فاصله‌های ابتدا و انتهای خطوط
            lines = content.split('\n')
            lines = [line.strip() for line in lines if line.strip()]
            content = '\n'.join(lines)
            
            return content
            
        except Exception as e:
            self.log(f"⚠️ خطا در کمینه کردن کد: {e}")
            return content
            
    def add_file_header_comment(self, content, header_info):
        """اضافه کردن کامنت header به فایل"""
        try:
            header_comment = f"""<?php
/**
 * {header_info.get('title', 'فایل پردازش شده')}
 * 
 * تولید شده توسط: نرم‌افزار خودکارساز لایسنس تکنولومی
 * محصول: {self.settings.get('product_name', 'نامشخص')}
 * تاریخ: {header_info.get('date', 'نامشخص')}
 * 
 * هشدار: تغییر این فایل ممکن است باعث غیرفعال شدن لایسنس شود
 */

"""
            
            # حذف تگ PHP اگر وجود دارد
            if content.startswith('<?php'):
                content = content[5:].lstrip()
                
            return header_comment + content
            
        except Exception as e:
            self.log(f"⚠️ خطا در اضافه کردن header: {e}")
            return content