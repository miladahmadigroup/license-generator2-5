#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
پردازشگر افزونه‌های وردپرس
تبدیل افزونه معمولی به لایسنس‌دار
"""

import os
import zipfile
import shutil
import tempfile
import re
from pathlib import Path
from datetime import datetime

from .base_processor import BaseProcessor
from utils.template_manager import TemplateManager
from utils.code_injector import CodeInjector
from utils.security_manager import SecurityManager


class PluginProcessor(BaseProcessor):
    def __init__(self, settings, log_callback, progress_callback):
        super().__init__(settings, log_callback, progress_callback)
        self.template_manager = TemplateManager('plugin')
        self.code_injector = CodeInjector(settings)
        self.security_manager = SecurityManager(settings)
        
    def process(self, input_file):
        """پردازش اصلی افزونه"""
        try:
            self.log("🔍 شروع پردازش افزونه...", "info")
            self.update_progress(5)
            
            # اعتبارسنجی تنظیمات
            self.validate_settings()
            
            # ایجاد پوشه‌های موقت
            with tempfile.TemporaryDirectory() as temp_dir:
                extract_dir = os.path.join(temp_dir, "extracted")
                output_dir = os.path.join(temp_dir, "output")
                
                # استخراج فایل ZIP
                self.extract_plugin(input_file, extract_dir)
                self.update_progress(15)
                
                # تحلیل ساختار افزونه
                plugin_info = self.analyze_plugin_structure(extract_dir)
                self.update_progress(25)
                
                # کپی کردن فایل‌ها به پوشه خروجی
                shutil.copytree(extract_dir, output_dir)
                self.update_progress(35)
                
                # اضافه کردن سیستم لایسنس
                self.add_license_system(output_dir, plugin_info)
                self.update_progress(55)
                
                # تغییر فایل اصلی افزونه
                self.modify_main_plugin_file(output_dir, plugin_info)
                self.update_progress(75)
                
                # اعمال امنیت
                self.apply_security_measures(output_dir)
                self.update_progress(85)
                
                # ایجاد فایل نهایی
                output_file = self.create_output_file(output_dir, plugin_info)
                self.update_progress(100)
                
                self.log("✅ پردازش افزونه با موفقیت تکمیل شد", "success")
                return output_file
                
        except Exception as e:
            self.log(f"❌ خطا در پردازش: {str(e)}", "error")
            raise
            
    def extract_plugin(self, zip_file, extract_dir):
        """استخراج فایل ZIP افزونه"""
        self.log("📂 استخراج فایل‌های افزونه...", "info")
        
        try:
            with zipfile.ZipFile(zip_file, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
                
            # اگر همه چیز در یک پوشه است، آن را بیرون بکش
            contents = os.listdir(extract_dir)
            if len(contents) == 1 and os.path.isdir(os.path.join(extract_dir, contents[0])):
                inner_dir = os.path.join(extract_dir, contents[0])
                temp_dir = extract_dir + "_temp"
                shutil.move(inner_dir, temp_dir)
                shutil.rmtree(extract_dir)
                shutil.move(temp_dir, extract_dir)
                
        except Exception as e:
            raise Exception(f"خطا در استخراج فایل ZIP: {str(e)}")
            
    def analyze_plugin_structure(self, plugin_dir):
        """تحلیل ساختار افزونه"""
        self.log("🔍 تحلیل ساختار افزونه...", "info")
        
        plugin_info = {
            'main_file': None,
            'name': self.settings['product_name'],
            'slug': self.settings['product_slug'],
            'version': '1.0.0',
            'description': '',
            'author': '',
            'text_domain': self.settings['product_slug'],
            'namespace': self.generate_namespace(),
            'has_admin': False,
            'has_frontend': False,
            'php_files': [],
            'template_files': []
        }
        
        # پیدا کردن فایل اصلی افزونه
        for file in os.listdir(plugin_dir):
            if file.endswith('.php'):
                file_path = os.path.join(plugin_dir, file)
                if self.is_main_plugin_file(file_path):
                    plugin_info['main_file'] = file
                    # استخراج اطلاعات header
                    header_info = self.extract_plugin_header(file_path)
                    plugin_info.update(header_info)
                    break
                    
        if not plugin_info['main_file']:
            raise Exception("فایل اصلی افزونه پیدا نشد")
            
        # شناسایی فایل‌های مختلف
        self.scan_plugin_files(plugin_dir, plugin_info)
        
        self.log(f"📄 فایل اصلی: {plugin_info['main_file']}", "info")
        self.log(f"📊 تعداد فایل‌های PHP: {len(plugin_info['php_files'])}", "info")
        
        return plugin_info
        
    def is_main_plugin_file(self, file_path):
        """بررسی اینکه آیا فایل، فایل اصلی افزونه است"""
        try:
            content = self.safe_read_file(file_path)
            if content is None:
                return False
            
            # بررسی 2000 کاراکتر اول
            content_chunk = content[:2000]
            return 'Plugin Name:' in content_chunk
            
        except:
            return False
            
    def extract_plugin_header(self, file_path):
        """استخراج اطلاعات header افزونه"""
        header_info = {}
        
        try:
            content = self.safe_read_file(file_path)
            if content is None:
                return header_info
                
            content_chunk = content[:3000]
                
            # الگوهای header
            patterns = {
                'name': r'Plugin Name:\s*(.+)',
                'version': r'Version:\s*(.+)',
                'description': r'Description:\s*(.+)',
                'author': r'Author:\s*(.+)',
                'text_domain': r'Text Domain:\s*(.+)',
                'domain_path': r'Domain Path:\s*(.+)'
            }
            
            for key, pattern in patterns.items():
                match = re.search(pattern, content_chunk)
                if match:
                    header_info[key] = match.group(1).strip()
                    
        except Exception as e:
            self.log(f"⚠️ خطا در استخراج header: {e}", "warning")
            
        return header_info
        
    def scan_plugin_files(self, plugin_dir, plugin_info):
        """اسکن فایل‌های افزونه"""
        for root, dirs, files in os.walk(plugin_dir):
            for file in files:
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, plugin_dir)
                
                if file.endswith('.php'):
                    plugin_info['php_files'].append(rel_path)
                    
                    # بررسی نوع فایل
                    if 'admin' in rel_path.lower():
                        plugin_info['has_admin'] = True
                    if any(x in rel_path.lower() for x in ['public', 'frontend', 'shortcode']):
                        plugin_info['has_frontend'] = True
                        
                elif file.endswith(('.tpl', '.html', '.htm')):
                    plugin_info['template_files'].append(rel_path)
                    
    def add_license_system(self, plugin_dir, plugin_info):
        """اضافه کردن سیستم لایسنس"""
        self.log("🔐 اضافه کردن سیستم لایسنس...", "info")
        
        # ایجاد پوشه license
        license_dir = os.path.join(plugin_dir, 'license')
        if not self.create_directory_safely(license_dir):
            raise Exception("نتوانست پوشه license را ایجاد کند")
        
        # ایجاد فایل‌های لایسنس PHP
        license_files = [
            'class-shared-license-manager.php',
            'class-license-manager.php',
            'class-license-api.php',
            'class-license-admin.php'
        ]
        
        for file_name in license_files:
            try:
                template_content = self.template_manager.get_template(file_name)
                file_content = self.template_manager.process_template(
                    template_content, 
                    plugin_info, 
                    self.settings
                )
                
                file_path = os.path.join(license_dir, file_name)
                if not self.safe_write_file(file_path, file_content):
                    raise Exception(f"نتوانست فایل {file_name} را ایجاد کند")
                    
                self.log(f"✅ فایل {file_name} ایجاد شد", "success")
                
            except Exception as e:
                raise Exception(f"خطا در ایجاد {file_name}: {str(e)}")
                
        # ایجاد پوشه assets
        assets_dir = os.path.join(license_dir, 'assets')
        if not self.create_directory_safely(assets_dir):
            raise Exception("نتوانست پوشه assets را ایجاد کند")
        
        # ایجاد فایل‌های assets
        asset_files = {
            'admin.css': 'admin.css',
            'admin.js': 'admin.js', 
            'admin-functions.js': 'admin-functions.js',
            'admin-ui.js': 'admin-ui.js'
        }
        
        for template_name, file_name in asset_files.items():
            try:
                template_content = self.template_manager.get_template(template_name)
                
                # پردازش قالب (فقط برای JS فایل‌ها که ممکن است متغیر داشته باشند)
                if file_name.endswith('.js'):
                    file_content = self.template_manager.process_template(
                        template_content, 
                        plugin_info, 
                        self.settings
                    )
                else:
                    file_content = template_content
                
                file_path = os.path.join(assets_dir, file_name)
                if not self.safe_write_file(file_path, file_content):
                    self.log(f"⚠️ خطا در ایجاد فایل {file_name}", "warning")
                else:
                    self.log(f"✅ فایل {file_name} ایجاد شد", "success")
                    
            except Exception as e:
                self.log(f"⚠️ خطا در ایجاد {file_name}: {str(e)}", "warning")
            
    def modify_main_plugin_file(self, plugin_dir, plugin_info):
        """تغییر فایل اصلی افزونه"""
        self.log("✏️ تغییر فایل اصلی افزونه...", "info")
        
        main_file_path = os.path.join(plugin_dir, plugin_info['main_file'])
        
        # خواندن امن فایل
        content = self.safe_read_file(main_file_path)
        if content is None:
            raise Exception(f"نتوانست فایل {main_file_path} را بخواند")
                
        # اضافه کردن ثابت‌ها
        constants = self.generate_plugin_constants(plugin_info)
        content = self.inject_after_opening_tag(content, constants)
        
        # اضافه کردن کد لایسنس
        license_code = self.generate_license_integration_code(plugin_info)
        content = self.inject_before_main_class(content, license_code)
        
        # اضافه کردن چک لایسنس به کلاس اصلی
        content = self.inject_license_checks_in_class(content, plugin_info)
        
        # اعمال امنیت
        if self.settings.get('obfuscate_code', True):
            content = self.security_manager.obfuscate_license_parts(content)
            
        # نوشتن امن فایل
        if not self.safe_write_file(main_file_path, content):
            raise Exception(f"نتوانست فایل {main_file_path} را بنویسد")
            
        self.log("✅ فایل اصلی با موفقیت تغییر یافت", "success")
            
    def generate_plugin_constants(self, plugin_info):
        """تولید ثابت‌های افزونه"""
        slug_upper = plugin_info['slug'].upper().replace('-', '_')
        
        constants = f"""
// ثابت‌های لایسنس - اضافه شده توسط نرم‌افزار خودکارساز
if (!defined('ABSPATH')) exit;

define('{slug_upper}_VERSION', '{plugin_info['version']}');
define('{slug_upper}_PLUGIN_PATH', plugin_dir_path(__FILE__));
define('{slug_upper}_PLUGIN_URL', plugin_dir_url(__FILE__));
define('{slug_upper}_PLUGIN_BASENAME', plugin_basename(__FILE__));

// مشخصات محصول برای لایسنس
define('{slug_upper}_PRODUCT_NAME', '{self.settings['product_name']}');
define('{slug_upper}_PRODUCT_SLUG', '{self.settings['product_slug']}');
define('{slug_upper}_API_KEY', '{self.settings['api_key']}');
define('{slug_upper}_LICENSE_SERVER', '{self.settings['license_server']}');
"""
        return constants
        
    def generate_license_integration_code(self, plugin_info):
        """تولید کد یکپارچه‌سازی لایسنس"""
        code = f"""
// بارگذاری سیستم لایسنس
require_once {plugin_info['slug'].upper().replace('-', '_')}_PLUGIN_PATH . 'license/class-shared-license-manager.php';
require_once {plugin_info['slug'].upper().replace('-', '_')}_PLUGIN_PATH . 'license/class-license-manager.php';
require_once {plugin_info['slug'].upper().replace('-', '_')}_PLUGIN_PATH . 'license/class-license-api.php';
require_once {plugin_info['slug'].upper().replace('-', '_')}_PLUGIN_PATH . 'license/class-license-admin.php';

// راه‌اندازی سیستم لایسنس
add_action('plugins_loaded', function() {{
    if (class_exists('Shared_License_Manager')) {{
        Shared_License_Manager::create_shared_license_table();
    }}
    
    // راه‌اندازی مدیریت لایسنس
    if (class_exists('{plugin_info['slug'].upper().replace('-', '_')}_License_Manager')) {{
        {plugin_info['slug'].upper().replace('-', '_')}_License_Manager::get_instance();
    }}
    
    // راه‌اندازی رابط مدیریت
    if (is_admin() && class_exists('{plugin_info['slug'].upper().replace('-', '_')}_License_Admin')) {{
        {plugin_info['slug'].upper().replace('-', '_')}_License_Admin::get_instance();
    }}
}});
"""
        return code
        
    def inject_after_opening_tag(self, content, code_to_inject):
        """تزریق کد بعد از تگ <?php"""
        pattern = r'(<\?php.*?\n)'
        match = re.search(pattern, content, re.DOTALL)
        
        if match:
            return content[:match.end()] + code_to_inject + content[match.end():]
        else:
            return code_to_inject + content
            
    def inject_before_main_class(self, content, code_to_inject):
        """تزریق کد قبل از کلاس اصلی"""
        # جستجو برای اولین تعریف کلاس
        pattern = r'(class\s+\w+.*?\{)'
        match = re.search(pattern, content, re.IGNORECASE)
        
        if match:
            return content[:match.start()] + code_to_inject + "\n\n" + content[match.start():]
        else:
            # اگر کلاسی پیدا نشد، در انتها اضافه کن
            return content + "\n\n" + code_to_inject
            
    def inject_license_checks_in_class(self, content, plugin_info):
        """تزریق چک‌های لایسنس در کلاس"""
        if not self.settings.get('multiple_checks', True):
            return content
            
        # پیدا کردن متدهای مهم و اضافه کردن چک لایسنس
        methods_to_protect = ['__construct', 'init', 'run', 'activate', 'load']
        
        for method in methods_to_protect:
            pattern = rf'(function\s+{method}\s*\([^)]*\)\s*\{{)'
            matches = list(re.finditer(pattern, content, re.IGNORECASE))
            
            for match in reversed(matches):  # از آخر شروع کن تا index ها تغییر نکند
                license_check = f"""
        // چک لایسنس - اضافه شده توسط سیستم امنیتی
        if (!class_exists('Shared_License_Manager') || 
            !Shared_License_Manager::can_use_plugin('{self.settings['product_slug']}')) {{
            return;
        }}
"""
                content = content[:match.end()] + license_check + content[match.end():]
                
        return content
        
    def apply_security_measures(self, plugin_dir):
        """اعمال اقدامات امنیتی"""
        self.log("🔒 اعمال اقدامات امنیتی...", "info")
        
        try:
            if self.settings.get('obfuscate_code', True):
                self.security_manager.obfuscate_license_files(plugin_dir)
                
            if self.settings.get('domain_binding', True):
                self.security_manager.add_domain_binding(plugin_dir)
                
            # اضافه کردن فایل .htaccess برای محافظت از پوشه license
            htaccess_content = """# محافظت از فایل‌های لایسنس
<Files "*.php">
    Order Allow,Deny
    Deny from all
</Files>

# فقط مجوز دسترسی به فایل‌های CSS و JS
<FilesMatch "\.(css|js)$">
    Order Allow,Deny
    Allow from all
</FilesMatch>
"""
            
            htaccess_path = os.path.join(plugin_dir, 'license', '.htaccess')
            self.safe_write_file(htaccess_path, htaccess_content)
            
            self.log("✅ اقدامات امنیتی اعمال شد", "success")
            
        except Exception as e:
            self.log(f"⚠️ خطا در اعمال امنیت: {str(e)}", "warning")
            
    def create_output_file(self, plugin_dir, plugin_info):
        """ایجاد فایل ZIP نهایی"""
        self.log("📦 ایجاد فایل نهایی...", "info")
        
        try:
            # تعیین نام فایل خروجی
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{plugin_info['slug']}_licensed_{timestamp}.zip"
            
            # تعیین مسیر خروجی
            from utils.config_manager import ConfigManager
            config = ConfigManager()
            output_dir = config.get_output_directory()
            
            if not self.create_directory_safely(output_dir):
                raise Exception("نتوانست پوشه خروجی را ایجاد کند")
            
            output_path = os.path.join(output_dir, output_filename)
            
            # ایجاد فایل ZIP
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                file_count = 0
                for root, dirs, files in os.walk(plugin_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, plugin_dir)
                        zipf.write(file_path, arcname)
                        file_count += 1
                        
            self.log(f"✅ فایل ZIP با {file_count} فایل ایجاد شد", "success")
            self.log(f"📁 مسیر: {output_path}", "info")
            
            return output_path
            
        except Exception as e:
            raise Exception(f"خطا در ایجاد فایل نهایی: {str(e)}")
        
    def generate_namespace(self):
        """تولید namespace منحصر به فرد"""
        slug = self.settings['product_slug']
        # تبدیل slug به PascalCase
        parts = slug.split('-')
        return ''.join(word.capitalize() for word in parts) + 'License'