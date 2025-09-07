#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مدیریت تنظیمات نرم‌افزار
"""

import json
import os
from pathlib import Path


class ConfigManager:
    def __init__(self):
        self.config_dir = Path.home() / ".license_automation"
        self.config_file = self.config_dir / "settings.json"
        self.create_config_dir()
        
    def create_config_dir(self):
        """ایجاد پوشه تنظیمات"""
        try:
            self.config_dir.mkdir(exist_ok=True)
        except:
            # اگر نتوانست در home directory ایجاد کند، در پوشه برنامه ایجاد کند
            self.config_dir = Path(__file__).parent.parent / "config"
            self.config_file = self.config_dir / "settings.json"
            self.config_dir.mkdir(exist_ok=True)
            
    def load_settings(self):
        """بارگذاری تنظیمات"""
        default_settings = {
            'license_server': 'https://technolomi.com',
            'api_key': '',
            'periodic_check': True,
            'check_interval': '12',
            'connection_fail_action': 'continue',
            'obfuscate_code': True,
            'multiple_checks': True,
            'domain_binding': True,
            'timeout': 30,
            'retry_attempts': 3,
            'last_used_directory': '',
            'output_directory': ''
        }
        
        if not self.config_file.exists():
            return default_settings
            
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                settings = json.load(f)
                
            # ادغام با تنظیمات پیش‌فرض (برای کلیدهای جدید)
            for key, value in default_settings.items():
                if key not in settings:
                    settings[key] = value
                    
            return settings
            
        except Exception as e:
            print(f"خطا در بارگذاری تنظیمات: {e}")
            return default_settings
            
    def save_settings(self, settings):
        """ذخیره تنظیمات"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            raise Exception(f"خطا در ذخیره تنظیمات: {e}")
            
    def get_output_directory(self):
        """دریافت پوشه خروجی"""
        settings = self.load_settings()
        output_dir = settings.get('output_directory', '')
        
        if not output_dir or not os.path.exists(output_dir):
            # پوشه پیش‌فرض در دسکتاپ
            desktop = Path.home() / "Desktop"
            if desktop.exists():
                output_dir = str(desktop / "Licensed_Plugins")
            else:
                output_dir = str(Path.home() / "Licensed_Plugins")
                
        return output_dir
        
    def set_output_directory(self, directory):
        """تنظیم پوشه خروجی"""
        settings = self.load_settings()
        settings['output_directory'] = directory
        self.save_settings(settings)
        
    def get_last_used_directory(self):
        """دریافت آخرین پوشه استفاده شده"""
        settings = self.load_settings()
        return settings.get('last_used_directory', str(Path.home()))
        
    def set_last_used_directory(self, directory):
        """تنظیم آخرین پوشه استفاده شده"""
        settings = self.load_settings()
        settings['last_used_directory'] = directory
        self.save_settings(settings)
        
    def get_template_settings(self):
        """دریافت تنظیمات قالب‌ها"""
        return {
            'shared_menu_title': 'لایسنس تکنولومی',
            'shared_menu_slug': 'technolomi-licenses',
            'shared_menu_icon': 'dashicons-admin-network',
            'company_name': 'تکنولومی',
            'support_url': 'https://technolomi.com/support',
            'documentation_url': 'https://technolomi.com/docs'
        }
        
    def export_settings(self, filepath):
        """صادرات تنظیمات"""
        settings = self.load_settings()
        
        # حذف اطلاعات حساس
        export_settings = settings.copy()
        if 'api_key' in export_settings:
            export_settings['api_key'] = '***'
            
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_settings, f, ensure_ascii=False, indent=2)
            
    def import_settings(self, filepath):
        """وارد کردن تنظیمات"""
        with open(filepath, 'r', encoding='utf-8') as f:
            imported_settings = json.load(f)
            
        current_settings = self.load_settings()
        
        # ادغام تنظیمات (بدون جایگزینی کلید API)
        for key, value in imported_settings.items():
            if key != 'api_key' or value != '***':
                current_settings[key] = value
                
        self.save_settings(current_settings)
        
    def reset_to_defaults(self):
        """بازگشت به تنظیمات پیش‌فرض"""
        if self.config_file.exists():
            self.config_file.unlink()
            
    def validate_settings(self, settings):
        """اعتبارسنجی تنظیمات"""
        errors = []
        
        # بررسی فیلدهای اجباری
        required_fields = ['license_server', 'api_key']
        for field in required_fields:
            if not settings.get(field, '').strip():
                errors.append(f"فیلد {field} الزامی است")
                
        # بررسی فرمت URL
        license_server = settings.get('license_server', '')
        if license_server and not (license_server.startswith('http://') or license_server.startswith('https://')):
            errors.append("آدرس سرور باید با http:// یا https:// شروع شود")
            
        # بررسی بازه زمانی
        try:
            interval = int(settings.get('check_interval', 12))
            if interval < 1 or interval > 168:  # بین 1 ساعت تا 1 هفته
                errors.append("بازه زمانی باید بین 1 تا 168 ساعت باشد")
        except ValueError:
            errors.append("بازه زمانی باید عدد باشد")
            
        # بررسی timeout
        try:
            timeout = int(settings.get('timeout', 30))
            if timeout < 5 or timeout > 300:  # بین 5 ثانیه تا 5 دقیقه
                errors.append("مهلت زمانی باید بین 5 تا 300 ثانیه باشد")
        except ValueError:
            errors.append("مهلت زمانی باید عدد باشد")
            
        return errors