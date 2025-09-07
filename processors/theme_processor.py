#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
پردازشگر قالب‌های وردپرس
تبدیل قالب معمولی به لایسنس‌دار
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


class ThemeProcessor(BaseProcessor):
    def __init__(self, settings, log_callback, progress_callback):
        super().__init__(settings, log_callback, progress_callback)
        self.template_manager = TemplateManager('theme')
        self.code_injector = CodeInjector(settings)
        self.security_manager = SecurityManager(settings)
        
    def process(self, input_file):
        """پردازش اصلی قالب"""
        try:
            self.log("🎨 شروع پردازش قالب...", "info")
            self.update_progress(5)
            
            # اعتبارسنجی تنظیمات
            self.validate_settings()
            
            # ایجاد پوشه‌های موقت
            with tempfile.TemporaryDirectory() as temp_dir:
                extract_dir = os.path.join(temp_dir, "extracted")
                output_dir = os.path.join(temp_dir, "output")
                
                # استخراج فایل ZIP
                self.extract_theme(input_file, extract_dir)
                self.update_progress(15)
                
                # تحلیل ساختار قالب
                theme_info = self.analyze_theme_structure(extract_dir)
                self.update_progress(25)
                
                # کپی کردن فایل‌ها به پوشه خروجی
                shutil.copytree(extract_dir, output_dir)
                self.update_progress(35)
                
                # اضافه کردن سیستم لایسنس
                self.add_license_system(output_dir, theme_info)
                self.update_progress(55)
                
                # تغییر فایل functions.php
                self.modify_functions_file(output_dir, theme_info)
                self.update_progress(65)
                
                # تغییر فایل style.css
                self.modify_style_file(output_dir, theme_info)
                self.update_progress(75)
                
                # اعمال امنیت
                self.apply_security_measures(output_dir)
                self.update_progress(85)
                
                # ایجاد فایل نهایی
                output_file = self.create_output_file(output_dir, theme_info)
                self.update_progress(100)
                
                self.log("✅ پردازش قالب با موفقیت تکمیل شد", "success")
                return output_file
                
        except Exception as e:
            self.log(f"❌ خطا در پردازش: {str(e)}", "error")
            raise
            
    def extract_theme(self, zip_file, extract_dir):
        """استخراج فایل ZIP قالب"""
        self.log("📂 استخراج فایل‌های قالب...", "info")
        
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
            
    def analyze_theme_structure(self, theme_dir):
        """تحلیل ساختار قالب"""
        self.log("🔍 تحلیل ساختار قالب...", "info")
        
        theme_info = {
            'name': self.settings['product_name'],
            'slug': self.settings['product_slug'],
            'version': '1.0.0',
            'description': '',
            'author': '',
            'template': '',
            'text_domain': self.settings['product_slug'],
            'namespace': self.generate_namespace(),
            'has_functions': False,
            'has_customizer': False,
            'has_widgets': False,
            'php_files': [],
            'template_files': [],
            'child_theme': False
        }
        
        # بررسی وجود فایل‌های ضروری
        required_files = ['style.css', 'index.php']
        for file in required_files:
            if not os.path.exists(os.path.join(theme_dir, file)):
                raise Exception(f"فایل ضروری {file} در قالب موجود نیست")
                
        # استخراج اطلاعات از style.css
        style_path = os.path.join(theme_dir, 'style.css')
        if os.path.exists(style_path):
            header_info = self.extract_theme_header(style_path)
            theme_info.update(header_info)
            
        # بررسی functions.php
        functions_path = os.path.join(theme_dir, 'functions.php')
        if os.path.exists(functions_path):
            theme_info['has_functions'] = True
            
        # اسکن فایل‌های قالب
        self.scan_theme_files(theme_dir, theme_info)
        
        self.log(f"📄 فایل‌های PHP: {len(theme_info['php_files'])}", "info")
        
        return theme_info
        
    def extract_theme_header(self, style_path):
        """استخراج اطلاعات header قالب"""
        header_info = {}
        
        try:
            content = self.safe_read_file(style_path)
            if content is None:
                return header_info
                
            content_chunk = content[:2000]  # فقط 2000 کاراکتر اول
                
            # الگوهای header
            patterns = {
                'name': r'Theme Name:\s*(.+)',
                'version': r'Version:\s*(.+)',
                'description': r'Description:\s*(.+)',
                'author': r'Author:\s*(.+)',
                'template': r'Template:\s*(.+)',
                'text_domain': r'Text Domain:\s*(.+)',
                'domain_path': r'Domain Path:\s*(.+)'
            }
            
            for key, pattern in patterns.items():
                match = re.search(pattern, content_chunk)
                if match:
                    header_info[key] = match.group(1).strip()
                    
            # بررسی child theme
            if header_info.get('template'):
                header_info['child_theme'] = True
                
        except Exception as e:
            self.log(f"⚠️ خطا در استخراج header: {e}", "warning")
            
        return header_info
        
    def scan_theme_files(self, theme_dir, theme_info):
        """اسکن فایل‌های قالب"""
        for root, dirs, files in os.walk(theme_dir):
            for file in files:
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, theme_dir)
                
                if file.endswith('.php'):
                    theme_info['php_files'].append(rel_path)
                    
                    # بررسی نوع فایل
                    if 'customizer' in rel_path.lower():
                        theme_info['has_customizer'] = True
                    if 'widget' in rel_path.lower():
                        theme_info['has_widgets'] = True
                        
                elif file.endswith(('.html', '.twig')):
                    theme_info['template_files'].append(rel_path)
                    
    def add_license_system(self, theme_dir, theme_info):
        """اضافه کردن سیستم لایسنس"""
        self.log("🔐 اضافه کردن سیستم لایسنس...", "info")
        
        # ایجاد پوشه license
        license_dir = os.path.join(theme_dir, 'license')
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
                    theme_info, 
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
                        theme_info, 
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
            
    def modify_functions_file(self, theme_dir, theme_info):
        """تغییر فایل functions.php"""
        self.log("✏️ تغییر فایل functions.php...", "info")
        
        functions_path = os.path.join(theme_dir, 'functions.php')
        
        # اگر فایل functions.php وجود ندارد، ایجاد کن
        if not os.path.exists(functions_path):
            self.create_functions_file(functions_path, theme_info)
        else:
            self.modify_existing_functions_file(functions_path, theme_info)
            
    def create_functions_file(self, functions_path, theme_info):
        """ایجاد فایل functions.php جدید"""
        functions_content = f"""<?php
/**
 * فایل functions.php قالب {theme_info['name']}
 * تولید شده توسط نرم‌افزار خودکارساز لایسنس تکنولومی
 */

if (!defined('ABSPATH')) {{
    exit;
}}

{self.generate_theme_constants(theme_info)}

{self.generate_license_integration_code(theme_info)}

{self.generate_theme_setup_function(theme_info)}

{self.generate_license_protection_code(theme_info)}
"""
        
        self.safe_write_file(functions_path, functions_content)
            
    def modify_existing_functions_file(self, functions_path, theme_info):
        """تغییر فایل functions.php موجود"""
        content = self.safe_read_file(functions_path)
        if content is None:
            raise Exception(f"نتوانست فایل {functions_path} را بخواند")
            
        # اضافه کردن ثابت‌ها
        constants = self.generate_theme_constants(theme_info)
        content = self.inject_after_opening_tag(content, constants)
        
        # اضافه کردن کد لایسنس
        license_code = self.generate_license_integration_code(theme_info)
        content = self.inject_before_theme_setup(content, license_code)
        
        # اضافه کردن محافظت
        protection_code = self.generate_license_protection_code(theme_info)
        content = self.inject_at_end(content, protection_code)
        
        # اعمال امنیت
        if self.settings.get('obfuscate_code', True):
            content = self.security_manager.obfuscate_license_parts(content)
            
        if not self.safe_write_file(functions_path, content):
            raise Exception(f"نتوانست فایل {functions_path} را بنویسد")
            
    def generate_theme_constants(self, theme_info):
        """تولید ثابت‌های قالب"""
        slug_upper = theme_info['slug'].upper().replace('-', '_')
        
        constants = f"""
// ثابت‌های لایسنس - اضافه شده توسط نرم‌افزار خودکارساز
define('{slug_upper}_VERSION', '{theme_info['version']}');
define('{slug_upper}_THEME_PATH', get_template_directory());
define('{slug_upper}_THEME_URL', get_template_directory_uri());

// مشخصات محصول برای لایسنس
define('{slug_upper}_PRODUCT_NAME', '{self.settings['product_name']}');
define('{slug_upper}_PRODUCT_SLUG', '{self.settings['product_slug']}');
define('{slug_upper}_API_KEY', '{self.settings['api_key']}');
define('{slug_upper}_LICENSE_SERVER', '{self.settings['license_server']}');
"""
        return constants
        
    def generate_license_integration_code(self, theme_info):
        """تولید کد یکپارچه‌سازی لایسنس"""
        slug_upper = theme_info['slug'].upper().replace('-', '_')
        
        code = f"""
// بارگذاری سیستم لایسنس
require_once {slug_upper}_THEME_PATH . '/license/class-shared-license-manager.php';
require_once {slug_upper}_THEME_PATH . '/license/class-license-manager.php';
require_once {slug_upper}_THEME_PATH . '/license/class-license-api.php';
require_once {slug_upper}_THEME_PATH . '/license/class-license-admin.php';

// راه‌اندازی سیستم لایسنس
add_action('after_setup_theme', function() {{
    if (class_exists('Shared_License_Manager')) {{
        Shared_License_Manager::create_shared_license_table();
    }}
}});
"""
        return code
        
    def generate_theme_setup_function(self, theme_info):
        """تولید تابع setup قالب"""
        setup_function = f"""
/**
 * تنظیمات قالب
 */
function {theme_info['slug'].replace('-', '_')}_setup() {{
    // چک لایسنس
    if (!class_exists('Shared_License_Manager') || 
        !Shared_License_Manager::can_use_plugin('{self.settings['product_slug']}')) {{
        return;
    }}
    
    // پشتیبانی از ویژگی‌های قالب
    add_theme_support('post-thumbnails');
    add_theme_support('title-tag');
    add_theme_support('custom-logo');
    add_theme_support('html5', array('search-form', 'comment-form', 'comment-list', 'gallery', 'caption'));
    
    // منوها
    register_nav_menus(array(
        'primary' => esc_html__('منوی اصلی', '{theme_info['text_domain']}'),
    ));
}}
add_action('after_setup_theme', '{theme_info['slug'].replace('-', '_')}_setup');
"""
        return setup_function
        
    def generate_license_protection_code(self, theme_info):
        """تولید کد محافظت لایسنس"""
        protection_code = f"""
/**
 * محافظت قالب با لایسنس
 */
class {theme_info['namespace']}_Protection {{
    
    public function __construct() {{
        add_action('wp_head', array($this, 'check_license_frontend'));
        add_action('admin_notices', array($this, 'show_license_notices'));
        add_filter('theme_page_templates', array($this, 'filter_templates'));
    }}
    
    public function check_license_frontend() {{
        if (!class_exists('Shared_License_Manager') || 
            !Shared_License_Manager::can_use_plugin('{self.settings['product_slug']}')) {{
            
            // غیرفعال کردن برخی ویژگی‌ها
            remove_all_actions('wp_footer');
            remove_all_filters('the_content');
            
            // نمایش پیام
            echo '<style>body::after {{content: "لایسنس معتبر مورد نیاز است"; position: fixed; bottom: 10px; right: 10px; background: #ff0000; color: #fff; padding: 10px; z-index: 9999;}}</style>';
        }}
    }}
    
    public function show_license_notices() {{
        if (!class_exists('Shared_License_Manager')) return;
        
        $license_info = Shared_License_Manager::get_license_info('{self.settings['product_slug']}');
        
        if ($license_info['status'] !== 3) {{
            $status_name = Shared_License_Manager::get_status_name($license_info['status']);
            echo '<div class="notice notice-error"><p>قالب {theme_info['name']} نیاز به لایسنس معتبر دارد. وضعیت فعلی: ' . $status_name . '</p></div>';
        }}
    }}
    
    public function filter_templates($templates) {{
        if (!class_exists('Shared_License_Manager') || 
            !Shared_License_Manager::can_use_plugin('{self.settings['product_slug']}')) {{
            return array(); // حذف تمام template ها
        }}
        return $templates;
    }}
}}

new {theme_info['namespace']}_Protection();
"""
        return protection_code
        
    def modify_style_file(self, theme_dir, theme_info):
        """تغییر فایل style.css"""
        self.log("🎨 تغییر فایل style.css...", "info")
        
        style_path = os.path.join(theme_dir, 'style.css')
        
        content = self.safe_read_file(style_path)
        if content is None:
            raise Exception(f"نتوانست فایل {style_path} را بخواند")
            
        # به‌روزرسانی header
        content = self.update_theme_header(content, theme_info)
        
        # اضافه کردن کامنت لایسنس
        license_comment = f"""
/*
این قالب توسط نرم‌افزار خودکارساز لایسنس تکنولومی محافظت می‌شود.
استفاده بدون لایسنس معتبر ممنوع است.
سایت: https://technolomi.com
*/
"""
        
        # اضافه کردن کامنت بعد از header
        header_end = content.find('*/')
        if header_end != -1:
            content = content[:header_end+2] + license_comment + content[header_end+2:]
            
        if not self.safe_write_file(style_path, content):
            raise Exception(f"نتوانست فایل {style_path} را بنویسد")
            
    def update_theme_header(self, content, theme_info):
        """به‌روزرسانی header قالب"""
        # الگوی header
        header_pattern = r'(/\*.*?\*/)'
        match = re.search(header_pattern, content, re.DOTALL)
        
        if match:
            new_header = f"""/*
Theme Name: {theme_info['name']}
Description: {theme_info.get('description', 'قالب محافظت شده با لایسنس تکنولومی')}
Version: {theme_info['version']}
Author: {theme_info.get('author', 'تکنولومی')}
Text Domain: {theme_info['text_domain']}
License: Commercial
License URI: https://technolomi.com/license
*/"""
            
            content = content.replace(match.group(0), new_header)
            
        return content
        
    def apply_security_measures(self, theme_dir):
        """اعمال اقدامات امنیتی"""
        self.log("🔒 اعمال اقدامات امنیتی...", "info")
        
        try:
            # محافظت از فایل‌های PHP
            for root, dirs, files in os.walk(theme_dir):
                for file in files:
                    if file.endswith('.php'):
                        file_path = os.path.join(root, file)
                        
                        # اضافه کردن چک لایسنس
                        self.code_injector.inject_license_checks(file_path)
                        
            # رمزنگاری فایل‌های لایسنس
            if self.settings.get('obfuscate_code', True):
                self.security_manager.obfuscate_license_files(theme_dir)
                
            # اضافه کردن محدودیت دامنه
            if self.settings.get('domain_binding', True):
                self.security_manager.add_domain_binding(theme_dir)
                
            # اضافه کردن فایل .htaccess برای محافظت از پوشه license
            htaccess_content = """# محافظت از فایل‌های لایسنس
<Files "*.php">
    Order Allow,Deny
    Deny from all
</Files>

<FilesMatch "\\.(css|js)$">
    Order Allow,Deny
    Allow from all
</FilesMatch>
"""
            
            htaccess_path = os.path.join(theme_dir, 'license', '.htaccess')
            self.safe_write_file(htaccess_path, htaccess_content)
            
            self.log("✅ اقدامات امنیتی اعمال شد", "success")
            
        except Exception as e:
            self.log(f"⚠️ خطا در اعمال امنیت: {str(e)}", "warning")
            
    def create_output_file(self, theme_dir, theme_info):
        """ایجاد فایل ZIP نهایی"""
        self.log("📦 ایجاد فایل نهایی...", "info")
        
        try:
            # تعیین نام فایل خروجی
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{theme_info['slug']}_licensed_{timestamp}.zip"
            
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
                for root, dirs, files in os.walk(theme_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, theme_dir)
                        zipf.write(file_path, arcname)
                        file_count += 1
                        
            self.log(f"✅ فایل ZIP با {file_count} فایل ایجاد شد", "success")
            self.log(f"📁 مسیر: {output_path}", "info")
            
            return output_path
            
        except Exception as e:
            raise Exception(f"خطا در ایجاد فایل نهایی: {str(e)}")
        
    def inject_after_opening_tag(self, content, code_to_inject):
        """تزریق کد بعد از تگ <?php"""
        pattern = r'(<\?php.*?\n)'
        match = re.search(pattern, content, re.DOTALL)
        
        if match:
            return content[:match.end()] + code_to_inject + content[match.end():]
        else:
            return code_to_inject + content
            
    def inject_before_theme_setup(self, content, code_to_inject):
        """تزریق کد قبل از تابع setup قالب"""
        setup_patterns = [
            r'(function\s+\w*setup\w*\s*\(\s*\)\s*\{)',
            r'(add_action\s*\(\s*[\'"]after_setup_theme[\'"])',
        ]
        
        for pattern in setup_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return content[:match.start()] + code_to_inject + "\n\n" + content[match.start():]
                
        # اگر setup function پیدا نشد، در انتها اضافه کن
        return content + "\n\n" + code_to_inject
        
    def inject_at_end(self, content, code_to_inject):
        """تزریق کد در انتهای فایل"""
        return content + "\n\n" + code_to_inject
        
    def generate_namespace(self):
        """تولید namespace منحصر به فرد"""
        slug = self.settings['product_slug']
        # تبدیل slug به PascalCase
        parts = slug.split('-')
        return ''.join(word.capitalize() for word in parts) + 'License'