#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
کلاس تزریق کدهای امنیتی در نقاط مختلف
"""

import re
import os
import random
import string


class CodeInjector:
    def __init__(self, settings):
        self.settings = settings
        self.product_slug = settings['product_slug']
        self.constant_prefix = settings['product_slug'].upper().replace('-', '_')
        
    def inject_license_checks(self, file_path):
        """تزریق چک‌های لایسنس در فایل PHP"""
        if not file_path.endswith('.php'):
            return
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # اگر فایل خیلی کوچک است، نادیده بگیر
            if len(content) < 100:
                return
                
            original_content = content
            
            # تزریق چک در ابتدای فایل
            content = self._inject_file_header_check(content)
            
            # تزریق چک در کلاس‌ها
            content = self._inject_class_checks(content)
            
            # تزریق چک در متدهای مهم
            content = self._inject_method_checks(content)
            
            # تزریق چک در hookها
            content = self._inject_hook_checks(content)
            
            # فقط اگر تغییری ایجاد شده، فایل را ذخیره کن
            if content != original_content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                    
        except Exception as e:
            print(f"خطا در تزریق چک‌های لایسنس در {file_path}: {e}")
            
    def _inject_file_header_check(self, content):
        """تزریق چک در ابتدای فایل"""
        if 'ABSPATH' in content:
            # پیدا کردن محل مناسب بعد از چک ABSPATH
            pattern = r'(if\s*\(\s*!\s*defined\s*\(\s*[\'"]ABSPATH[\'"]\s*\)\s*\)\s*\{[^}]*\}[^;]*;?\s*)'
            match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
            
            if match:
                license_check = f"""
// چک لایسنس - محافظت از دسترسی مستقیم
if (!function_exists('get_option') || 
    !class_exists('Shared_License_Manager') || 
    !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
    exit('دسترسی غیرمجاز');
}}
"""
                return content[:match.end()] + license_check + content[match.end():]
                
        return content
        
    def _inject_class_checks(self, content):
        """تزریق چک در کلاس‌ها"""
        # پیدا کردن تعریف کلاس‌ها
        class_pattern = r'(class\s+(\w+).*?\{)'
        matches = list(re.finditer(class_pattern, content, re.IGNORECASE | re.DOTALL))
        
        for match in reversed(matches):
            class_name = match.group(2)
            
            # اگر کلاس مربوط به لایسنس است، نادیده بگیر
            if any(word in class_name.lower() for word in ['license', 'shared']):
                continue
                
            license_check = f"""
    
    /**
     * چک لایسنس کلاس {class_name}
     */
    private function _check_license_{self._generate_random_suffix()}() {{
        if (!class_exists('Shared_License_Manager') || 
            !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
            return false;
        }}
        return true;
    }}
"""
            content = content[:match.end()] + license_check + content[match.end():]
            
        return content
        
    def _inject_method_checks(self, content):
        """تزریق چک در متدهای مهم"""
        # متدهای هدف
        target_methods = [
            '__construct', 'init', 'run', 'execute', 'process', 'render', 
            'display', 'save', 'update', 'delete', 'create', 'activate'
        ]
        
        for method in target_methods:
            pattern = rf'(function\s+{method}\s*\([^)]*\)\s*\{{)'
            matches = list(re.finditer(pattern, content, re.IGNORECASE))
            
            for match in reversed(matches):
                # بررسی که در کلاس لایسنس نباشد
                before_match = content[:match.start()]
                if any(word in before_match[-500:].lower() for word in ['license', 'shared']):
                    continue
                    
                license_check = f"""
        // چک امنیتی لایسنس
        if (!$this->_check_license_{self._generate_random_suffix()}()) {{
            return;
        }}
"""
                content = content[:match.end()] + license_check + content[match.end():]
                
        return content
        
    def _inject_hook_checks(self, content):
        """تزریق چک در WordPress hooks"""
        # پیدا کردن add_action و add_filter
        hook_patterns = [
            r'(add_action\s*\(\s*[\'"][^\'\"]+[\'"],\s*)',
            r'(add_filter\s*\(\s*[\'"][^\'\"]+[\'"],\s*)'
        ]
        
        for pattern in hook_patterns:
            matches = list(re.finditer(pattern, content, re.IGNORECASE))
            
            for match in reversed(matches):
                # بررسی که hook مربوط به لایسنس نباشد
                hook_text = match.group(0)
                if any(word in hook_text.lower() for word in ['license', 'ajax']):
                    continue
                    
                # پیدا کردن callback function
                callback_pattern = r'([\'"]?\w+[\'"]?|array\([^)]+\))'
                callback_match = re.search(callback_pattern, content[match.end():])
                
                if callback_match:
                    # ایجاد wrapper function
                    wrapper_name = f"licensed_callback_{self._generate_random_suffix()}"
                    
                    wrapper_function = f"""
// Wrapper function برای چک لایسنس
function {wrapper_name}() {{
    if (!class_exists('Shared_License_Manager') || 
        !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
        return;
    }}
    call_user_func_array($original_callback, func_get_args());
}}
"""
                    
                    # اضافه کردن wrapper قبل از hook
                    content = content[:match.start()] + wrapper_function + content[match.start():]
                    
        return content
        
    def inject_frontend_protection(self, content):
        """محافظت از نمایش frontend"""
        # تزریق چک در شروع صفحه
        frontend_check = f"""
// محافظت frontend
add_action('template_redirect', function() {{
    if (!class_exists('Shared_License_Manager') || 
        !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
        // غیرفعال کردن عملکردهای frontend
        remove_all_actions('wp_head');
        remove_all_actions('wp_footer');
        remove_all_filters('the_content');
        remove_all_filters('the_excerpt');
    }}
}}, 1);
"""
        
        return self._inject_after_opening_tag(content, frontend_check)
        
    def inject_admin_protection(self, content):
        """محافظت از بخش مدیریت"""
        admin_check = f"""
// محافظت admin
add_action('admin_init', function() {{
    if (!class_exists('Shared_License_Manager') || 
        !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
        // نمایش پیام هشدار
        add_action('admin_notices', function() {{
            echo '<div class="notice notice-error"><p>لایسنس افزونه {self.settings['product_name']} معتبر نیست.</p></div>';
        }});
        
        // غیرفعال کردن برخی عملکردها
        remove_all_actions('admin_menu');
        remove_all_actions('admin_enqueue_scripts');
    }}
}}, 5);
"""
        
        return self._inject_after_opening_tag(content, admin_check)
        
    def inject_ajax_protection(self, content):
        """محافظت از درخواست‌های AJAX"""
        # پیدا کردن AJAX handlers
        ajax_pattern = r'(add_action\s*\(\s*[\'"]wp_ajax_\w+[\'"],)'
        matches = list(re.finditer(ajax_pattern, content, re.IGNORECASE))
        
        for match in reversed(matches):
            # اگر مربوط به لایسنس است، نادیده بگیر
            if 'license' in match.group(0).lower():
                continue
                
            license_check = f"""
// چک لایسنس در AJAX
if (!class_exists('Shared_License_Manager') || 
    !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
    wp_die('لایسنس معتبر مورد نیاز است');
}}
"""
            
            # پیدا کردن شروع function مربوطه
            func_start = content.find('{', match.end())
            if func_start != -1:
                content = content[:func_start+1] + license_check + content[func_start+1:]
                
        return content
        
    def inject_shortcode_protection(self, content):
        """محافظت از shortcodeها"""
        # پیدا کردن تعریف shortcode ها
        shortcode_pattern = r'(add_shortcode\s*\(\s*[\'"][^\'\"]+[\'"],\s*)'
        matches = list(re.finditer(shortcode_pattern, content, re.IGNORECASE))
        
        for match in reversed(matches):
            wrapper_name = f"licensed_shortcode_{self._generate_random_suffix()}"
            
            wrapper_function = f"""
// Wrapper function برای shortcode
function {wrapper_name}($atts, $content = null) {{
    if (!class_exists('Shared_License_Manager') || 
        !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
        return '<p style="color: red;">لایسنس معتبر مورد نیاز است</p>';
    }}
    return call_user_func_array($original_callback, func_get_args());
}}
"""
            
            content = content[:match.start()] + wrapper_function + content[match.start():]
            
        return content
        
    def inject_widget_protection(self, content):
        """محافظت از widget ها"""
        # پیدا کردن کلاس‌های widget
        widget_pattern = r'(class\s+(\w+)\s+extends\s+WP_Widget.*?\{)'
        matches = list(re.finditer(widget_pattern, content, re.IGNORECASE | re.DOTALL))
        
        for match in reversed(matches):
            license_check = f"""
    
    /**
     * چک لایسنس widget
     */
    public function widget($args, $instance) {{
        if (!class_exists('Shared_License_Manager') || 
            !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
            echo '<p style="color: red; font-size: 12px;">لایسنس معتبر مورد نیاز است</p>';
            return;
        }}
        
        // فراخوانی متد اصلی
        $this->licensed_widget($args, $instance);
    }}
    
    /**
     * متد اصلی widget (نام تغییر یافته)
     */
    public function licensed_widget($args, $instance) {{
"""
            
            content = content[:match.end()] + license_check + content[match.end():]
            
        return content
        
    def inject_cron_protection(self, content):
        """محافظت از cron jobs"""
        # پیدا کردن wp_schedule_event
        cron_pattern = r'(wp_schedule_event\s*\([^)]+\))'
        matches = list(re.finditer(cron_pattern, content, re.IGNORECASE))
        
        for match in reversed(matches):
            license_check = f"""
// چک لایسنس قبل از cron
if (!class_exists('Shared_License_Manager') || 
    !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
    return;
}}
"""
            content = content[:match.start()] + license_check + content[match.start():]
            
        return content
        
    def inject_rest_api_protection(self, content):
        """محافظت از REST API endpoints"""
        # پیدا کردن register_rest_route
        rest_pattern = r'(register_rest_route\s*\([^)]+\))'
        matches = list(re.finditer(rest_pattern, content, re.IGNORECASE))
        
        for match in reversed(matches):
            license_check = f"""
// چک لایسنس REST API
if (!class_exists('Shared_License_Manager') || 
    !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
    return new WP_Error('license_required', 'لایسنس معتبر مورد نیاز است', array('status' => 403));
}}
"""
            content = content[:match.start()] + license_check + content[match.start():]
            
        return content
        
    def _inject_after_opening_tag(self, content, code_to_inject):
        """تزریق کد بعد از تگ <?php"""
        pattern = r'(<\?php.*?\n)'
        match = re.search(pattern, content, re.DOTALL)
        
        if match:
            return content[:match.end()] + code_to_inject + content[match.end():]
        else:
            return code_to_inject + content
            
    def _generate_random_suffix(self):
        """تولید پسوند تصادفی"""
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        
    def inject_database_protection(self, content):
        """محافظت از عملیات دیتابیس"""
        # پیدا کردن استفاده از $wpdb
        db_patterns = [
            r'(\$wpdb->query\s*\()',
            r'(\$wpdb->insert\s*\()',
            r'(\$wpdb->update\s*\()',
            r'(\$wpdb->delete\s*\()',
            r'(\$wpdb->get_\w+\s*\()'
        ]
        
        for pattern in db_patterns:
            matches = list(re.finditer(pattern, content, re.IGNORECASE))
            
            for match in reversed(matches):
                # بررسی که در کلاس لایسنس نباشد
                before_match = content[:match.start()]
                if any(word in before_match[-300:].lower() for word in ['license', 'shared']):
                    continue
                    
                license_check = f"""
        // چک لایسنس قبل از عملیات دیتابیس
        if (!class_exists('Shared_License_Manager') || 
            !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
            return false;
        }}
        """
                
                # پیدا کردن شروع خط
                line_start = content.rfind('\n', 0, match.start())
                if line_start == -1:
                    line_start = 0
                    
                content = content[:line_start] + license_check + content[line_start:]
                
        return content
        
    def inject_file_operations_protection(self, content):
        """محافظت از عملیات فایل"""
        file_functions = [
            'file_get_contents', 'file_put_contents', 'fopen', 'fwrite', 
            'unlink', 'mkdir', 'rmdir', 'copy', 'move_uploaded_file'
        ]
        
        for func in file_functions:
            pattern = rf'({func}\s*\()'
            matches = list(re.finditer(pattern, content, re.IGNORECASE))
            
            for match in reversed(matches):
                # بررسی که مربوط به سیستم لایسنس نباشد
                before_match = content[:match.start()]
                if any(word in before_match[-200:].lower() for word in ['license', 'config']):
                    continue
                    
                license_check = f"""
        // چک لایسنس قبل از عملیات فایل
        if (!class_exists('Shared_License_Manager') || 
            !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
            return false;
        }}
        """
                
                line_start = content.rfind('\n', 0, match.start())
                if line_start == -1:
                    line_start = 0
                    
                content = content[:line_start] + license_check + content[line_start:]
                
        return content
        
    def inject_form_submission_protection(self, content):
        """محافظت از ارسال فرم‌ها"""
        # پیدا کردن پردازش $_POST
        post_pattern = r'(if\s*\(\s*isset\s*\(\s*\$_POST\[)'
        matches = list(re.finditer(post_pattern, content, re.IGNORECASE))
        
        for match in reversed(matches):
            license_check = f"""
        // چک لایسنس قبل از پردازش فرم
        if (!class_exists('Shared_License_Manager') || 
            !Shared_License_Manager::can_use_plugin('{self.product_slug}')) {{
            wp_die('دسترسی غیرمجاز');
        }}
        """
            
            content = content[:match.start()] + license_check + content[match.start():]
            
        return content
        
    def apply_all_protections(self, file_path):
        """اعمال تمام محافظت‌ها"""
        if not file_path.endswith('.php'):
            return
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # اعمال محافظت‌های مختلف
            content = self.inject_frontend_protection(content)
            content = self.inject_admin_protection(content)
            content = self.inject_ajax_protection(content)
            content = self.inject_shortcode_protection(content)
            content = self.inject_widget_protection(content)
            content = self.inject_cron_protection(content)
            content = self.inject_rest_api_protection(content)
            content = self.inject_database_protection(content)
            content = self.inject_file_operations_protection(content)
            content = self.inject_form_submission_protection(content)
            
            # تزریق چک‌های عمومی
            self.inject_license_checks(file_path)
            
        except Exception as e:
            print(f"خطا در اعمال محافظت‌ها در {file_path}: {e}")
            
    def create_license_validation_function(self):
        """ایجاد تابع اعتبارسنجی لایسنس"""
        return f"""
/**
 * تابع جامع اعتبارسنجی لایسنس
 * تولید شده توسط نرم‌افزار خودکارساز لایسنس
 */
function {self.product_slug.replace('-', '_')}_validate_license() {{
    static $validated = null;
    
    if ($validated !== null) {{
        return $validated;
    }}
    
    // بررسی وجود کلاس‌های مورد نیاز
    if (!class_exists('Shared_License_Manager')) {{
        $validated = false;
        return false;
    }}
    
    // دریافت اطلاعات لایسنس
    $license_info = Shared_License_Manager::get_license_info('{self.product_slug}');
    
    // بررسی وضعیت
    if ($license_info['status'] !== 3) {{
        $validated = false;
        return false;
    }}
    
    // بررسی انقضا
    if (!empty($license_info['data']['expires_at'])) {{
        $expires = strtotime($license_info['data']['expires_at']);
        if ($expires && $expires < time()) {{
            $validated = false;
            return false;
        }}
    }}
    
    $validated = true;
    return true;
}}

/**
 * تابع کوتاه برای چک سریع
 */
function {self.product_slug.replace('-', '_')}_can_use() {{
    return {self.product_slug.replace('-', '_')}_validate_license();
}}
"""
        
    def inject_critical_point_checks(self, content):
        """تزریق چک در نقاط حیاتی"""
        critical_points = [
            # WordPress hooks مهم
            'wp_loaded', 'admin_init', 'init', 'wp_head', 'wp_footer',
            # WooCommerce hooks (اگر مربوطه باشد)
            'woocommerce_init', 'woocommerce_before_checkout',
            # عمومی
            'plugins_loaded', 'after_setup_theme'
        ]
        
        for hook in critical_points:
            pattern = rf'(add_action\s*\(\s*[\'"]{hook}[\'"],)'
            matches = list(re.finditer(pattern, content, re.IGNORECASE))
            
            for match in reversed(matches):
                if 'license' in match.group(0).lower():
                    continue
                    
                check_code = f"""
                // چک حیاتی لایسنس در {hook}
                if (!{self.product_slug.replace('-', '_')}_can_use()) {{
                    return;
                }}
                """
                
                # پیدا کردن function callback
                callback_start = content.find('function', match.end())
                if callback_start != -1:
                    func_body_start = content.find('{', callback_start)
                    if func_body_start != -1:
                        content = content[:func_body_start+1] + check_code + content[func_body_start+1:]
                        
        return content