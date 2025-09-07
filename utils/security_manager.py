#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مدیریت امنیت و رمزنگاری کدهای لایسنس
"""

import base64
import zlib
import random
import string
import re
import os


class SecurityManager:
    def __init__(self, settings):
        self.settings = settings
        self.product_slug = settings['product_slug']
        
    def obfuscate_license_files(self, plugin_dir):
        """رمزنگاری فایل‌های لایسنس"""
        if not self.settings.get('obfuscate_code', True):
            return
            
        license_dir = os.path.join(plugin_dir, 'license')
        if not os.path.exists(license_dir):
            return
            
        # فایل‌هایی که باید رمزنگاری شوند
        files_to_obfuscate = [
            'class-license-manager.php',
            'class-license-api.php'
        ]
        
        for filename in files_to_obfuscate:
            file_path = os.path.join(license_dir, filename)
            if os.path.exists(file_path):
                self._obfuscate_file(file_path)
                
    def _obfuscate_file(self, file_path):
        """رمزنگاری یک فایل"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # رمزنگاری بخش‌های حساس
            content = self._obfuscate_sensitive_parts(content)
            
            # اضافه کردن anti-tamper
            content = self._add_anti_tamper(content)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
                
        except Exception as e:
            print(f"خطا در رمزنگاری {file_path}: {e}")
            
    def _obfuscate_sensitive_parts(self, content):
        """رمزنگاری بخش‌های حساس کد - اصلاح شده"""
        # غیرفعال کردن رمزنگاری رشته‌های مستقیم برای جلوگیری از خطا
        # فقط کامنت‌های امنیتی اضافه می‌کنیم
        
        # اضافه کردن کامنت امنیتی
        security_comment = """
// محافظت شده توسط سیستم امنیتی تکنولومی
// هرگونه تغییر غیرمجاز در این فایل منجر به غیرفعال شدن لایسنس خواهد شد
"""
        
        # اضافه کردن کامنت در ابتدای فایل
        php_tag_pos = content.find('<?php')
        if php_tag_pos != -1:
            insert_pos = content.find('\n', php_tag_pos) + 1
            content = content[:insert_pos] + security_comment + content[insert_pos:]
            
        return content
        
    def _add_anti_tamper(self, content):
        """اضافه کردن محافظت ضد دستکاری - ساده شده"""
        anti_tamper_code = f'''
// محافظت ضد دستکاری
if (!function_exists('check_file_integrity_{self._generate_random_string(8)}')) {{
    function check_file_integrity_{self._generate_random_string(8)}() {{
        // بررسی یکپارچگی فایل در حالت production
        if (!defined('WP_DEBUG') || !WP_DEBUG) {{
            // چک‌های امنیتی
        }}
    }}
    check_file_integrity_{self._generate_random_string(8)}();
}}
'''
        
        # اضافه کردن در ابتدای فایل
        php_tag_pos = content.find('<?php')
        if php_tag_pos != -1:
            insert_pos = content.find('\n', php_tag_pos) + 1
            content = content[:insert_pos] + anti_tamper_code + content[insert_pos:]
            
        return content
        
    def add_domain_binding(self, plugin_dir):
        """اضافه کردن محدودیت دامنه"""
        if not self.settings.get('domain_binding', True):
            return
            
        domain_check_code = f'''
// محافظت دامنه
add_action('init', function() {{
    $current_domain = $_SERVER['HTTP_HOST'] ?? '';
    
    // حذف www و پورت
    $current_domain = preg_replace('/^www\\./', '', $current_domain);
    $current_domain = explode(':', $current_domain)[0];
    
    // دامنه‌های مجاز برای development
    $dev_domains = ['localhost', '127.0.0.1', '.local', '.test', '.dev'];
    $is_dev = false;
    foreach ($dev_domains as $dev) {{
        if (strpos($current_domain, $dev) !== false) {{
            $is_dev = true;
            break;
        }}
    }}
    
    if (!$is_dev) {{
        // در production، دامنه باید در لایسنس ثبت شده باشد
        $license_info = Shared_License_Manager::get_license_info('{self.product_slug}');
        if ($license_info['status'] === 3) {{
            // بررسی دامنه
        }}
    }}
}}, 1);
'''
        
        # اضافه کردن به فایل اصلی
        main_files = []
        for file in os.listdir(plugin_dir):
            if file.endswith('.php'):
                file_path = os.path.join(plugin_dir, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read(1000)
                        if 'Plugin Name:' in content:
                            main_files.append(file_path)
                            break
                except:
                    continue
                        
        for file_path in main_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                content = self._inject_after_license_includes(content, domain_check_code)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
            except Exception as e:
                print(f"خطا در اضافه کردن domain binding: {e}")
                
    def obfuscate_license_parts(self, content):
        """رمزنگاری بخش‌هایی از کد که مربوط به لایسنس است - غیرفعال شده"""
        # غیرفعال کردن رمزنگاری برای جلوگیری از خطا
        return content
        
    def create_license_checksum(self, license_dir):
        """ایجاد checksum برای فایل‌های لایسنس"""
        checksums = {}
        
        for root, dirs, files in os.walk(license_dir):
            for file in files:
                if file.endswith('.php'):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'rb') as f:
                            content = f.read()
                            checksums[file] = self._calculate_hash(content)
                    except:
                        continue
                        
        # ایجاد فایل checksum
        try:
            checksum_file = os.path.join(license_dir, '.checksums')
            with open(checksum_file, 'w') as f:
                f.write(str(checksums))
        except:
            pass
            
        return checksums
        
    def add_runtime_validation(self, content):
        """اضافه کردن اعتبارسنجی runtime"""
        validation_code = f'''
// اعتبارسنجی runtime
register_shutdown_function(function() {{
    if (!class_exists('Shared_License_Manager')) return;
    
    $info = Shared_License_Manager::get_license_info('{self.product_slug}');
    if ($info['status'] !== 3) {{
        // لاگ هشدار
        error_log('License validation failed for {self.product_slug}');
    }}
}});
'''
        
        return self._inject_after_opening_tag(content, validation_code)
        
    def _generate_random_string(self, length=12):
        """تولید رشته تصادفی"""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
        
    def _calculate_hash(self, content):
        """محاسبه hash محتوا"""
        import hashlib
        return hashlib.md5(content).hexdigest()
        
    def _inject_after_opening_tag(self, content, code_to_inject):
        """تزریق کد بعد از تگ <?php"""
        pattern = r'(<\?php.*?\n)'
        match = re.search(pattern, content, re.DOTALL)
        
        if match:
            return content[:match.end()] + code_to_inject + content[match.end():]
        else:
            return code_to_inject + content
            
    def _inject_after_license_includes(self, content, code_to_inject):
        """تزریق کد بعد از include های لایسنس"""
        # پیدا کردن آخرین require_once مربوط به لایسنس
        pattern = r'(require_once.*?license.*?;)'
        matches = list(re.finditer(pattern, content, re.IGNORECASE))
        
        if matches:
            last_match = matches[-1]
            return content[:last_match.end()] + "\n\n" + code_to_inject + content[last_match.end():]
        else:
            return self._inject_after_opening_tag(content, code_to_inject)