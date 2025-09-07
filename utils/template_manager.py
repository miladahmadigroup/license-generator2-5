#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مدیریت قالب‌های کد لایسنس
"""

import os
import re
from pathlib import Path


class TemplateManager:
    def __init__(self, product_type='plugin'):
        self.product_type = product_type  # 'plugin' or 'theme'
        self.templates_dir = Path(__file__).parent.parent / 'templates'
        
    def get_template(self, template_name):
        """دریافت محتوای قالب"""
        try:
            template_path = self.templates_dir / template_name
            
            # اگر فایل وجود دارد و قابل خواندن است
            if template_path.exists() and template_path.is_file():
                try:
                    with open(template_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    if content.strip():  # اگر محتوا خالی نیست
                        return content
                except Exception as e:
                    print(f"خطا در خواندن فایل {template_name}: {e}")
                    
            # اگر فایل وجود ندارد یا خالی است، از template های داخلی استفاده کن
            return self._get_builtin_template(template_name)
            
        except Exception as e:
            print(f"خطا در دریافت template {template_name}: {e}")
            return self._get_builtin_template(template_name)
            
    def _get_builtin_template(self, template_name):
        """دریافت template های داخلی"""
        templates = {
            'class-shared-license-manager.php': self._get_shared_license_manager_template(),
            'class-license-manager.php': self._get_license_manager_template(),
            'class-license-api.php': self._get_license_api_template(),
            'class-license-admin.php': self._get_license_admin_template(),
            'admin.css': self._get_admin_css_template(),
            'admin.js': self._get_admin_js_template(),
            'admin-functions.js': self._get_admin_functions_js_template(),
            'admin-ui.js': self._get_admin_ui_js_template()
        }
        
        return templates.get(template_name, f'// Template {template_name} not found')
        
    def process_template(self, template_content, plugin_info, settings):
        """پردازش قالب و جایگزینی متغیرها"""
        try:
            # متغیرهای قابل جایگزینی
            variables = {
                '{{PLUGIN_NAME}}': plugin_info.get('name', settings['product_name']),
                '{{PLUGIN_SLUG}}': plugin_info.get('slug', settings['product_slug']),
                '{{PLUGIN_VERSION}}': plugin_info.get('version', '1.0.0'),
                '{{PLUGIN_DESCRIPTION}}': plugin_info.get('description', ''),
                '{{PLUGIN_AUTHOR}}': plugin_info.get('author', ''),
                '{{TEXT_DOMAIN}}': plugin_info.get('text_domain', settings['product_slug']),
                '{{NAMESPACE}}': plugin_info.get('namespace', self._generate_namespace(settings['product_slug'])),
                '{{PRODUCT_NAME}}': settings['product_name'],
                '{{PRODUCT_SLUG}}': settings['product_slug'],
                '{{LICENSE_SERVER}}': settings['license_server'],
                '{{API_KEY}}': settings['api_key'],
                '{{CONSTANT_PREFIX}}': settings['product_slug'].upper().replace('-', '_'),
                '{{CLASS_PREFIX}}': self._generate_class_prefix(settings['product_slug']),
                '{{MENU_TITLE}}': 'لایسنس تکنولومی',
                '{{MENU_SLUG}}': 'technolomi-licenses',
                '{{MENU_ICON}}': 'dashicons-admin-network',
                '{{COMPANY_NAME}}': 'تکنولومی',
                '{{SUPPORT_URL}}': 'https://technolomi.com/support',
                '{{CHECK_INTERVAL}}': str(settings.get('check_interval', 12)),
                '{{CONNECTION_FAIL_ACTION}}': settings.get('connection_fail_action', 'continue'),
                '{{TIMEOUT}}': str(settings.get('timeout', 30)),
                '{{CURRENT_YEAR}}': str(2024),
                '{{CURRENT_DATE}}': self._get_current_date(),
            }
            
            # جایگزینی متغیرها
            processed_content = template_content
            for placeholder, value in variables.items():
                processed_content = processed_content.replace(placeholder, str(value))
                
            # پردازش بلوک‌های شرطی
            processed_content = self._process_conditional_blocks(processed_content, settings)
            
            return processed_content
            
        except Exception as e:
            print(f"خطا در پردازش template: {e}")
            return template_content
        
    def _generate_namespace(self, slug):
        """تولید namespace از slug"""
        parts = slug.split('-')
        return ''.join(word.capitalize() for word in parts)
        
    def _generate_class_prefix(self, slug):
        """تولید پیشوند کلاس"""
        return slug.upper().replace('-', '_')
        
    def _get_current_date(self):
        """دریافت تاریخ فعلی"""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
    def _process_conditional_blocks(self, content, settings):
        """پردازش بلوک‌های شرطی در قالب"""
        try:
            # بلوک برای چک دوره‌ای
            if settings.get('periodic_check', True):
                content = re.sub(r'{{#IF_PERIODIC_CHECK}}(.*?){{/IF_PERIODIC_CHECK}}', r'\1', content, flags=re.DOTALL)
            else:
                content = re.sub(r'{{#IF_PERIODIC_CHECK}}(.*?){{/IF_PERIODIC_CHECK}}', '', content, flags=re.DOTALL)
                
            # بلوک برای رمزنگاری
            if settings.get('obfuscate_code', True):
                content = re.sub(r'{{#IF_OBFUSCATE}}(.*?){{/IF_OBFUSCATE}}', r'\1', content, flags=re.DOTALL)
            else:
                content = re.sub(r'{{#IF_OBFUSCATE}}(.*?){{/IF_OBFUSCATE}}', '', content, flags=re.DOTALL)
                
            # بلوک برای چک‌های متعدد
            if settings.get('multiple_checks', True):
                content = re.sub(r'{{#IF_MULTIPLE_CHECKS}}(.*?){{/IF_MULTIPLE_CHECKS}}', r'\1', content, flags=re.DOTALL)
            else:
                content = re.sub(r'{{#IF_MULTIPLE_CHECKS}}(.*?){{/IF_MULTIPLE_CHECKS}}', '', content, flags=re.DOTALL)
                
            # بلوک برای اتصال دامنه
            if settings.get('domain_binding', True):
                content = re.sub(r'{{#IF_DOMAIN_BINDING}}(.*?){{/IF_DOMAIN_BINDING}}', r'\1', content, flags=re.DOTALL)
            else:
                content = re.sub(r'{{#IF_DOMAIN_BINDING}}(.*?){{/IF_DOMAIN_BINDING}}', '', content, flags=re.DOTALL)
                
            # بلوک برای نحوه رفتار در قطع اتصال
            if settings.get('connection_fail_action', 'continue') == 'continue':
                content = re.sub(r'{{#IF_CONNECTION_FAIL_CONTINUE}}(.*?){{/IF_CONNECTION_FAIL_CONTINUE}}', r'\1', content, flags=re.DOTALL)
                content = re.sub(r'{{#IF_CONNECTION_FAIL_STOP}}(.*?){{/IF_CONNECTION_FAIL_STOP}}', '', content, flags=re.DOTALL)
            else:
                content = re.sub(r'{{#IF_CONNECTION_FAIL_CONTINUE}}(.*?){{/IF_CONNECTION_FAIL_CONTINUE}}', '', content, flags=re.DOTALL)
                content = re.sub(r'{{#IF_CONNECTION_FAIL_STOP}}(.*?){{/IF_CONNECTION_FAIL_STOP}}', r'\1', content, flags=re.DOTALL)
                
            # حذف بلوک‌های باقی‌مانده
            content = re.sub(r'{{#.*?}}.*?{{/.*?}}', '', content, flags=re.DOTALL)
            
            return content
            
        except Exception as e:
            print(f"خطا در پردازش بلوک‌های شرطی: {e}")
            return content
        
    def _get_shared_license_manager_template(self):
        """قالب مدیر مشترک لایسنس"""
        return """<?php
/**
 * کلاس مشترک مدیریت لایسنس
 * برای استفاده توسط چندین افزونه/قالب
 */

if (!defined('ABSPATH')) {
    exit;
}

if (!class_exists('Shared_License_Manager')) {
    
    class Shared_License_Manager {
        
        const TABLE_NAME = 'technolomi_licenses';
        
        /**
         * ایجاد جدول مشترک لایسنس‌ها
         */
        public static function create_shared_license_table() {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            $charset_collate = $wpdb->get_charset_collate();
            
            $sql = "CREATE TABLE IF NOT EXISTS $table_name (
                id bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
                product_name varchar(255) NOT NULL,
                product_slug varchar(100) NOT NULL,
                license_key varchar(255) DEFAULT NULL,
                status tinyint(1) DEFAULT 0,
                activated_at datetime DEFAULT NULL,
                expires_at datetime DEFAULT NULL,
                license_data longtext DEFAULT NULL,
                domain varchar(255) DEFAULT NULL,
                last_check datetime DEFAULT NULL,
                created_at datetime DEFAULT CURRENT_TIMESTAMP,
                updated_at datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY product_slug (product_slug)
            ) $charset_collate;";
            
            require_once(ABSPATH . 'wp-admin/includes/upgrade.php');
            dbDelta($sql);
        }
        
        /**
         * ذخیره اطلاعات لایسنس
         */
        public static function save_license_data($product_slug, $product_name, $license_key, $status, $data = array(), $expires_at = null) {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            $license_data = array(
                'product_name' => sanitize_text_field($product_name),
                'product_slug' => sanitize_text_field($product_slug),
                'license_key' => sanitize_text_field($license_key),
                'status' => intval($status),
                'license_data' => wp_json_encode($data),
                'domain' => self::get_current_domain(),
                'updated_at' => current_time('mysql')
            );
            
            if ($status == 3 && $license_key) {
                $license_data['activated_at'] = current_time('mysql');
                $license_data['last_check'] = current_time('mysql');
            }
            
            if ($expires_at) {
                $license_data['expires_at'] = $expires_at;
            }
            
            $existing = $wpdb->get_row($wpdb->prepare(
                "SELECT id FROM $table_name WHERE product_slug = %s",
                $product_slug
            ));
            
            if ($existing) {
                $wpdb->update(
                    $table_name,
                    $license_data,
                    array('product_slug' => $product_slug)
                );
            } else {
                $license_data['created_at'] = current_time('mysql');
                $wpdb->insert($table_name, $license_data);
            }
        }
        
        /**
         * دریافت اطلاعات لایسنس
         */
        public static function get_license_info($product_slug) {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            $result = $wpdb->get_row($wpdb->prepare(
                "SELECT * FROM $table_name WHERE product_slug = %s",
                sanitize_text_field($product_slug)
            ), ARRAY_A);
            
            if (!$result) {
                return array(
                    'key' => '',
                    'status' => 0,
                    'data' => array(),
                    'activated_at' => null,
                    'expires_at' => null,
                    'domain' => self::get_current_domain(),
                    'last_check' => null
                );
            }
            
            $license_data = array();
            if (!empty($result['license_data'])) {
                $license_data = json_decode($result['license_data'], true);
                if (!is_array($license_data)) {
                    $license_data = array();
                }
            }
            
            return array(
                'key' => $result['license_key'] ?? '',
                'status' => (int)($result['status'] ?? 0),
                'data' => $license_data,
                'activated_at' => $result['activated_at'],
                'expires_at' => $result['expires_at'],
                'domain' => $result['domain'],
                'last_check' => $result['last_check']
            );
        }
        
        /**
         * بررسی امکان استفاده از محصول
         */
        public static function can_use_plugin($product_slug) {
            $license_info = self::get_license_info($product_slug);
            
            if ($license_info['status'] != 3) {
                return false;
            }
            
            if ($license_info['expires_at']) {
                $expires_timestamp = strtotime($license_info['expires_at']);
                if ($expires_timestamp && $expires_timestamp < time()) {
                    self::save_license_data(
                        $product_slug,
                        '',
                        $license_info['key'],
                        4,
                        $license_info['data'],
                        $license_info['expires_at']
                    );
                    return false;
                }
            }
            
            return true;
        }
        
        /**
         * دریافت نام وضعیت
         */
        public static function get_status_name($status) {
            $statuses = array(
                0 => 'ایجاد نشده',
                1 => 'در انتظار فعالسازی',
                2 => 'نامعتبر',
                3 => 'معتبر',
                4 => 'منقضی شده',
                5 => 'غیرفعال شده'
            );
            
            return $statuses[$status] ?? 'نامشخص';
        }
        
        /**
         * دریافت کلاس CSS وضعیت
         */
        public static function get_status_class($status) {
            $classes = array(
                0 => 'status-inactive',
                1 => 'status-pending',
                2 => 'status-invalid',
                3 => 'status-active',
                4 => 'status-expired',
                5 => 'status-deactivated'
            );
            
            return $classes[$status] ?? 'status-unknown';
        }
        
        /**
         * دریافت تمام لایسنس‌ها
         */
        public static function get_all_licenses() {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            $results = $wpdb->get_results(
                "SELECT * FROM $table_name ORDER BY status DESC, updated_at DESC",
                ARRAY_A
            );
            
            return $results ?: array();
        }
        
        /**
         * دریافت آمار لایسنس‌ها
         */
        public static function get_license_stats() {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            $stats = $wpdb->get_results(
                "SELECT status, COUNT(*) as count FROM $table_name GROUP BY status",
                ARRAY_A
            );
            
            $formatted_stats = array(
                'total' => 0,
                'active' => 0,
                'inactive' => 0,
                'expired' => 0
            );
            
            foreach ($stats as $stat) {
                $formatted_stats['total'] += $stat['count'];
                
                switch ($stat['status']) {
                    case 3:
                        $formatted_stats['active'] = $stat['count'];
                        break;
                    case 4:
                        $formatted_stats['expired'] = $stat['count'];
                        break;
                    default:
                        $formatted_stats['inactive'] += $stat['count'];
                }
            }
            
            return $formatted_stats;
        }
        
        /**
         * به‌روزرسانی زمان آخرین چک
         */
        public static function update_last_check($product_slug) {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            return $wpdb->update(
                $table_name,
                array('last_check' => current_time('mysql')),
                array('product_slug' => sanitize_text_field($product_slug))
            );
        }
        
        /**
         * دریافت دامنه فعلی
         */
        public static function get_current_domain() {
            $domain = $_SERVER['HTTP_HOST'] ?? '';
            
            $domain = preg_replace('/^www\\./', '', $domain);
            $domain = explode(':', $domain)[0];
            
            return strtolower(trim($domain));
        }
        
        /**
         * بررسی نیاز به چک مجدد
         */
        public static function needs_check($product_slug, $interval_hours = 12) {
            $license_info = self::get_license_info($product_slug);
            
            if (!$license_info['last_check']) {
                return true;
            }
            
            $last_check_time = strtotime($license_info['last_check']);
            $next_check_time = $last_check_time + ($interval_hours * 3600);
            
            return time() >= $next_check_time;
        }
        
        /**
         * تبدیل وضعیت به رنگ
         */
        public static function get_status_color($status) {
            $colors = array(
                0 => '#6c757d',
                1 => '#ffc107',
                2 => '#dc3545',
                3 => '#28a745',
                4 => '#fd7e14',
                5 => '#6f42c1'
            );
            
            return $colors[$status] ?? '#6c757d';
        }
    }
}"""

    def _get_license_manager_template(self):
        """قالب مدیر لایسنس"""
        return """<?php
/**
 * کلاس مدیریت لایسنس - {{PLUGIN_NAME}}
 */

if (!defined('ABSPATH')) {
    exit;
}

class {{CLASS_PREFIX}}_License_Manager {
    
    private static $instance = null;
    private $api;
    private $product_slug;
    private $product_name;
    
    public static function get_instance() {
        if (self::$instance === null) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    private function __construct() {
        $this->product_slug = '{{PRODUCT_SLUG}}';
        $this->product_name = '{{PRODUCT_NAME}}';
        $this->api = new {{CLASS_PREFIX}}_License_API();
        $this->init_hooks();
    }
    
    private function init_hooks() {
        add_action('admin_notices', array($this, 'show_license_notices'));
        add_action('wp_ajax_{{PLUGIN_SLUG}}_activate_license', array($this, 'ajax_activate_license'));
        add_action('wp_ajax_{{PLUGIN_SLUG}}_deactivate_license', array($this, 'ajax_deactivate_license'));
        add_action('wp_ajax_{{PLUGIN_SLUG}}_check_license', array($this, 'ajax_check_license'));
    }
    
    public function ajax_activate_license() {
        if (!check_ajax_referer('{{PLUGIN_SLUG}}_license_nonce', 'nonce', false)) {
            wp_send_json_error('نشست امنیتی نامعتبر است');
        }
        
        if (!current_user_can('manage_options')) {
            wp_send_json_error('دسترسی غیرمجاز');
        }
        
        $license_key = sanitize_text_field($_POST['license_key'] ?? '');
        
        if (empty($license_key)) {
            wp_send_json_error('لطفاً کلید لایسنس را وارد کنید');
        }
        
        try {
            $result = $this->api->activate_license($license_key);
            
            if ($result['success']) {
                Shared_License_Manager::save_license_data(
                    $this->product_slug,
                    $this->product_name,
                    $license_key,
                    3,
                    $result['data'] ?? array(),
                    $result['data']['expires_at'] ?? null
                );
                
                wp_send_json_success(array(
                    'message' => 'لایسنس با موفقیت فعال شد',
                    'data' => $result['data'] ?? array()
                ));
            } else {
                wp_send_json_error($result['message'] ?? 'فعالسازی ناموفق بود');
            }
        } catch (Exception $e) {
            wp_send_json_error('خطا در فعالسازی: ' . $e->getMessage());
        }
    }
    
    public function ajax_deactivate_license() {
        if (!check_ajax_referer('{{PLUGIN_SLUG}}_license_nonce', 'nonce', false)) {
            wp_send_json_error('نشست امنیتی نامعتبر است');
        }
        
        if (!current_user_can('manage_options')) {
            wp_send_json_error('دسترسی غیرمجاز');
        }
        
        try {
            $license_info = Shared_License_Manager::get_license_info($this->product_slug);
            
            if (!empty($license_info['key'])) {
                $result = $this->api->deactivate_license($license_info['key']);
            }
            
            Shared_License_Manager::save_license_data(
                $this->product_slug,
                $this->product_name,
                '',
                5,
                array()
            );
            
            wp_send_json_success(array(
                'message' => 'لایسنس غیرفعال شد'
            ));
            
        } catch (Exception $e) {
            wp_send_json_error('خطا در غیرفعالسازی: ' . $e->getMessage());
        }
    }
    
    public function ajax_check_license() {
        if (!check_ajax_referer('{{PLUGIN_SLUG}}_license_nonce', 'nonce', false)) {
            wp_send_json_error('نشست امنیتی نامعتبر است');
        }
        
        if (!current_user_can('manage_options')) {
            wp_send_json_error('دسترسی غیرمجاز');
        }
        
        try {
            $is_valid = $this->verify_license_from_server();
            
            if ($is_valid) {
                wp_send_json_success(array(
                    'message' => 'لایسنس معتبر است'
                ));
            } else {
                wp_send_json_error('لایسنس نامعتبر یا منقضی شده است');
            }
        } catch (Exception $e) {
            wp_send_json_error('خطا در بررسی لایسنس: ' . $e->getMessage());
        }
    }
    
    public function verify_license_from_server() {
        $license_info = Shared_License_Manager::get_license_info($this->product_slug);
        
        if (empty($license_info['key'])) {
            return false;
        }
        
        try {
            $result = $this->api->verify_license($license_info['key']);
            
            if ($result['valid']) {
                Shared_License_Manager::save_license_data(
                    $this->product_slug,
                    $this->product_name,
                    $license_info['key'],
                    3,
                    $result['data'] ?? array(),
                    $result['data']['expires_at'] ?? null
                );
                
                Shared_License_Manager::update_last_check($this->product_slug);
                return true;
            } else {
                Shared_License_Manager::save_license_data(
                    $this->product_slug,
                    $this->product_name,
                    $license_info['key'],
                    2,
                    array()
                );
                return false;
            }
        } catch (Exception $e) {
            return false;
        }
    }
    
    public static function get_license_info() {
        $instance = self::get_instance();
        $info = Shared_License_Manager::get_license_info($instance->product_slug);
        
        if (!isset($info['status']) || $info['status'] === null) {
            $info['status'] = 0;
        }
        
        return $info;
    }
    
    public static function can_use_plugin() {
        $instance = self::get_instance();
        return Shared_License_Manager::can_use_plugin($instance->product_slug);
    }
    
    public function show_license_notices() {
        if (!current_user_can('manage_options')) {
            return;
        }
        
        $license_info = self::get_license_info();
        
        if ($license_info['status'] !== 3) {
            $status_name = Shared_License_Manager::get_status_name($license_info['status']);
            $class = $license_info['status'] == 0 ? 'notice-warning' : 'notice-error';
            
            echo '<div class="notice ' . esc_attr($class) . ' notice-license is-dismissible">';
            echo '<p><strong>' . esc_html($this->product_name) . ':</strong> لایسنس معتبر مورد نیاز است. وضعیت فعلی: ' . esc_html($status_name) . '</p>';
            echo '</div>';
        }
    }
}

add_action('plugins_loaded', function() {
    if (class_exists('{{CLASS_PREFIX}}_License_Manager')) {
        {{CLASS_PREFIX}}_License_Manager::get_instance();
    }
});"""

    def _get_license_api_template(self):
        """قالب API لایسنس"""
        return """<?php
/**
 * کلاس ارتباط با API سرور لایسنس - {{PLUGIN_NAME}}
 */

if (!defined('ABSPATH')) {
    exit;
}

class {{CLASS_PREFIX}}_License_API {
    
    private $api_url;
    private $api_key;
    private $product_name;
    private $product_slug;
    private $timeout;
    
    public function __construct() {
        $this->api_url = rtrim('{{LICENSE_SERVER}}', '/') . '/wp-json/license-manager/v1/';
        $this->api_key = '{{API_KEY}}';
        $this->product_name = '{{PRODUCT_NAME}}';
        $this->product_slug = '{{PRODUCT_SLUG}}';
        $this->timeout = {{TIMEOUT}};
    }
    
    public function activate_license($license_key) {
        $url = $this->api_url . 'activate';
        
        $data = array(
            'product_name' => $this->product_name,
            'product_slug' => $this->product_slug,
            'license_key' => sanitize_text_field($license_key),
            'domain' => $this->get_domain(),
            'api_key' => $this->api_key
        );
        
        $response = $this->make_request($url, $data, 'POST');
        
        if (is_wp_error($response)) {
            return array(
                'success' => false,
                'message' => 'خطا در ارتباط با سرور: ' . $response->get_error_message(),
                'data' => array()
            );
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        
        if (isset($body['success']) && $body['success']) {
            return array(
                'success' => true,
                'message' => $body['message'] ?? 'لایسنس فعال شد',
                'data' => $body
            );
        } else {
            return array(
                'success' => false,
                'message' => $body['message'] ?? 'فعالسازی ناموفق بود'
            );
        }
    }
    
    public function verify_license($license_key) {
        $url = $this->api_url . 'verify';
        
        $data = array(
            'product_name' => $this->product_name,
            'product_slug' => $this->product_slug,
            'license_key' => sanitize_text_field($license_key),
            'domain' => $this->get_domain(),
            'api_key' => $this->api_key
        );
        
        $response = $this->make_request($url, $data, 'POST');
        
        if (is_wp_error($response)) {
            return array(
                'valid' => false,
                'message' => 'خطا در ارتباط با سرور: ' . $response->get_error_message(),
                'data' => array()
            );
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        
        if (isset($body['valid']) && $body['valid']) {
            return array(
                'valid' => true,
                'message' => 'لایسنس معتبر است',
                'data' => $body
            );
        } else {
            return array(
                'valid' => false,
                'message' => $body['message'] ?? 'لایسنس نامعتبر است',
                'data' => $body ?? array()
            );
        }
    }
    
    public function deactivate_license($license_key) {
        $url = $this->api_url . 'deactivate';
        
        $data = array(
            'product_name' => $this->product_name,
            'product_slug' => $this->product_slug,
            'license_key' => sanitize_text_field($license_key),
            'domain' => $this->get_domain(),
            'api_key' => $this->api_key
        );
        
        $response = $this->make_request($url, $data, 'POST');
        
        if (is_wp_error($response)) {
            return array(
                'success' => false,
                'message' => 'خطا در ارتباط با سرور: ' . $response->get_error_message(),
                'data' => array()
            );
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        
        return array(
            'success' => true,
            'message' => $body['message'] ?? 'لایسنس غیرفعال شد',
            'data' => $body
        );
    }
    
    private function make_request($url, $data, $method = 'POST') {
        $args = array(
            'method' => $method,
            'timeout' => $this->timeout,
            'redirection' => 3,
            'httpversion' => '1.1',
            'blocking' => true,
            'headers' => array(
                'Content-Type' => 'application/json',
                'Accept' => 'application/json',
                'User-Agent' => $this->get_user_agent()
            ),
            'body' => wp_json_encode($data),
            'sslverify' => false
        );
        
        return wp_remote_request($url, $args);
    }
    
    private function get_domain() {
        $domain = $_SERVER['HTTP_HOST'] ?? '';
        $domain = preg_replace('/^www\\./', '', $domain);
        $domain = explode(':', $domain)[0];
        return strtolower(trim($domain));
    }
    
    private function get_user_agent() {
        $wp_version = get_bloginfo('version');
        $php_version = PHP_VERSION;
        
        return "{{PLUGIN_SLUG}}/{{PLUGIN_VERSION}} (WordPress/{$wp_version}; PHP/{$php_version}; " . home_url() . ")";
    }
}"""

    def _get_license_admin_template(self):
        """قالب رابط کاربری مدیریت"""
        return """<?php
/**
 * کلاس مدیریت رابط کاربری لایسنس - {{PLUGIN_NAME}}
 */

if (!defined('ABSPATH')) {
    exit;
}

class {{CLASS_PREFIX}}_License_Admin {
    
    private static $instance = null;
    
    public static function get_instance() {
        if (self::$instance === null) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    private function __construct() {
        add_action('admin_menu', array($this, 'add_admin_menu'));
        add_action('admin_enqueue_scripts', array($this, 'enqueue_scripts'));
    }
    
    public function add_admin_menu() {
        global $menu;
        
        $shared_menu_exists = false;
        foreach ($menu as $item) {
            if (isset($item[2]) && $item[2] === '{{MENU_SLUG}}') {
                $shared_menu_exists = true;
                break;
            }
        }
        
        if (!$shared_menu_exists) {
            add_menu_page(
                '{{MENU_TITLE}}',
                '{{MENU_TITLE}}',
                'manage_options',
                '{{MENU_SLUG}}',
                array($this, 'render_main_page'),
                '{{MENU_ICON}}',
                80
            );
        }
        
        add_submenu_page(
            '{{MENU_SLUG}}',
            '{{PRODUCT_NAME}}',
            '{{PRODUCT_NAME}}',
            'manage_options',
            '{{MENU_SLUG}}-{{PRODUCT_SLUG}}',
            array($this, 'render_product_page')
        );
    }
    
    public function enqueue_scripts($hook) {
        if (strpos($hook, '{{MENU_SLUG}}') === false) {
            return;
        }
        
        $plugin_url = plugin_dir_url(__FILE__);
        
        wp_enqueue_style(
            '{{PLUGIN_SLUG}}-admin-css',
            $plugin_url . 'assets/admin.css',
            array(),
            '{{PLUGIN_VERSION}}'
        );
        
        wp_enqueue_script(
            '{{PLUGIN_SLUG}}-admin-js',
            $plugin_url . 'assets/admin.js',
            array('jquery'),
            '{{PLUGIN_VERSION}}',
            true
        );
        
        wp_localize_script(
            '{{PLUGIN_SLUG}}-admin-js',
            '{{PLUGIN_SLUG}}_ajax',
            array(
                'ajax_url' => admin_url('admin-ajax.php'),
                'nonce' => wp_create_nonce('{{PLUGIN_SLUG}}_license_nonce')
            )
        );
    }
    
    public function render_main_page() {
        $licenses = Shared_License_Manager::get_all_licenses();
        $stats = Shared_License_Manager::get_license_stats();
        ?>
        <div class="wrap technolomi-license-wrap">
            <h1>مدیریت لایسنس‌های تکنولومی</h1>
            
            <div class="technolomi-stats-row">
                <div class="stat-box stat-total">
                    <span class="stat-number"><?php echo esc_html($stats['total']); ?></span>
                    <span class="stat-label">کل محصولات</span>
                </div>
                <div class="stat-box stat-active">
                    <span class="stat-number"><?php echo esc_html($stats['active']); ?></span>
                    <span class="stat-label">فعال</span>
                </div>
                <div class="stat-box stat-inactive">
                    <span class="stat-number"><?php echo esc_html($stats['inactive']); ?></span>
                    <span class="stat-label">غیرفعال</span>
                </div>
                <div class="stat-box stat-expired">
                    <span class="stat-number"><?php echo esc_html($stats['expired']); ?></span>
                    <span class="stat-label">منقضی</span>
                </div>
            </div>
            
            <div class="technolomi-licenses-grid">
                <?php if (empty($licenses)): ?>
                    <div class="no-licenses">
                        <h3>هیچ محصول لایسنس‌داری نصب نشده است</h3>
                        <p>پس از نصب افزونه‌ها یا قالب‌های لایسنس‌دار تکنولومی، آن‌ها در این‌جا نمایش داده می‌شوند.</p>
                    </div>
                <?php else: ?>
                    <?php foreach ($licenses as $license): ?>
                        <div class="license-card <?php echo esc_attr(Shared_License_Manager::get_status_class($license['status'])); ?>">
                            <div class="license-card-header">
                                <h3><?php echo esc_html($license['product_name']); ?></h3>
                                <span class="license-status-badge" style="background-color: <?php echo esc_attr(Shared_License_Manager::get_status_color($license['status'])); ?>">
                                    <?php echo esc_html(Shared_License_Manager::get_status_name($license['status'])); ?>
                                </span>
                            </div>
                            
                            <div class="license-card-footer">
                                <a href="<?php echo esc_url(admin_url('admin.php?page={{MENU_SLUG}}-' . $license['product_slug'])); ?>" class="button button-primary">
                                    مدیریت لایسنس
                                </a>
                            </div>
                        </div>
                    <?php endforeach; ?>
                <?php endif; ?>
            </div>
        </div>
        <?php
    }
    
    public function render_product_page() {
        $license_info = {{CLASS_PREFIX}}_License_Manager::get_license_info();
        ?>
        <div class="wrap technolomi-license-wrap">
            <h1>لایسنس {{PRODUCT_NAME}}</h1>
            
            <div class="license-status-card">
                <h2>وضعیت لایسنس</h2>
                <div class="status-indicator status-<?php echo esc_attr($license_info['status']); ?>">
                    <?php echo esc_html(Shared_License_Manager::get_status_name($license_info['status'])); ?>
                </div>
                
                <?php if ($license_info['status'] == 3): ?>
                    <div class="license-details">
                        <p><strong>کلید لایسنس:</strong> <code><?php echo esc_html($license_info['key']); ?></code></p>
                        <?php if ($license_info['activated_at']): ?>
                            <p><strong>تاریخ فعالسازی:</strong> <?php echo esc_html(date_i18n('Y/m/d H:i', strtotime($license_info['activated_at']))); ?></p>
                        <?php endif; ?>
                    </div>
                <?php endif; ?>
            </div>
            
            <div class="license-actions">
                <?php if ($license_info['status'] != 3): ?>
                    <form id="activate-license-form">
                        <table class="form-table">
                            <tr>
                                <th scope="row">کلید لایسنس</th>
                                <td>
                                    <input type="text" id="license-key" class="regular-text" 
                                           value="<?php echo esc_attr($license_info['key']); ?>" 
                                           placeholder="کلید لایسنس خود را وارد کنید">
                                    <p class="description">کلید لایسنس را از حساب کاربری خود در سایت تکنولومی دریافت کنید.</p>
                                </td>
                            </tr>
                        </table>
                        
                        <p class="submit">
                            <button type="submit" class="button button-primary">فعالسازی لایسنس</button>
                            <button type="button" id="check-license" class="button">بررسی لایسنس</button>
                        </p>
                    </form>
                <?php else: ?>
                    <p class="submit">
                        <button type="button" id="deactivate-license" class="button button-secondary">غیرفعال کردن لایسنس</button>
                        <button type="button" id="check-license" class="button">بررسی مجدد</button>
                    </p>
                <?php endif; ?>
            </div>
        </div>
        <?php
    }
}

if (is_admin()) {
    add_action('init', function() {
        if (class_exists('{{CLASS_PREFIX}}_License_Admin')) {
            {{CLASS_PREFIX}}_License_Admin::get_instance();
        }
    });
}"""

    def _get_admin_css_template(self):
        """قالب CSS مدیریت"""
        return """.technolomi-license-wrap {
    max-width: 1200px;
}

.license-status-card {
    background: #fff;
    border: 1px solid #c3c4c7;
    border-radius: 4px;
    padding: 20px;
    margin-bottom: 20px;
}

.status-indicator {
    display: inline-block;
    padding: 8px 12px;
    border-radius: 3px;
    font-weight: 600;
    text-transform: uppercase;
    font-size: 12px;
    letter-spacing: 0.5px;
}

.status-indicator.status-0 {
    background-color: #f8f9fa;
    color: #6c757d;
    border: 1px solid #dee2e6;
}

.status-indicator.status-3 {
    background-color: #d4edda;
    color: #155724;
    border: 1px solid #c3e6cb;
}

.license-details {
    margin-top: 15px;
    padding: 15px;
    background-color: #f8f9fa;
    border-radius: 3px;
}

.license-actions {
    background: #fff;
    border: 1px solid #c3c4c7;
    border-radius: 4px;
    padding: 20px;
    margin-bottom: 20px;
}

.technolomi-stats-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
    margin: 20px 0;
}

.stat-box {
    background: #fff;
    border: 1px solid #c3c4c7;
    border-radius: 8px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.stat-number {
    display: block;
    font-size: 32px;
    font-weight: bold;
    line-height: 1;
    margin-bottom: 8px;
}

.stat-label {
    display: block;
    font-size: 14px;
    color: #666;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.stat-active .stat-number { color: #00a32a; }
.stat-inactive .stat-number { color: #dba617; }
.stat-expired .stat-number { color: #d63638; }

.technolomi-licenses-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 20px;
    margin-top: 20px;
}

.license-card {
    background: #fff;
    border: 1px solid #c3c4c7;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.license-card-header {
    padding: 20px 20px 15px;
    border-bottom: 1px solid #f0f0f1;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 15px;
}

.license-card-header h3 {
    margin: 0;
    font-size: 16px;
    color: #1d2327;
    line-height: 1.4;
    flex: 1;
}

.license-status-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 600;
    color: #fff;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    white-space: nowrap;
}

.license-card-footer {
    padding: 15px 20px 20px;
}

.license-card-footer .button {
    width: 100%;
    text-align: center;
    justify-content: center;
}

.no-licenses {
    grid-column: 1 / -1;
    text-align: center;
    padding: 60px 20px;
    color: #646970;
    background: #fff;
    border: 1px solid #c3c4c7;
    border-radius: 8px;
}"""

    def _get_admin_js_template(self):
        """قالب JavaScript مدیریت"""
        return """jQuery(document).ready(function($) {
    
    $('#activate-license-form').on('submit', function(e) {
        e.preventDefault();
        
        var licenseKey = $('#license-key').val().trim();
        
        if (!licenseKey) {
            alert('لطفاً کلید لایسنس را وارد کنید');
            return;
        }
        
        var $button = $(this).find('button[type="submit"]');
        var originalText = $button.text();
        
        $button.text('در حال فعالسازی...').prop('disabled', true);
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_activate_license',
                license_key: licenseKey,
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            success: function(response) {
                if (response.success) {
                    alert('لایسنس با موفقیت فعال شد!');
                    location.reload();
                } else {
                    alert('خطا: ' + response.data);
                }
            },
            error: function() {
                alert('خطا در ارتباط با سرور');
            },
            complete: function() {
                $button.text(originalText).prop('disabled', false);
            }
        });
    });
    
    $('#deactivate-license').on('click', function() {
        if (!confirm('آیا مطمئن هستید که می‌خواهید لایسنس را غیرفعال کنید؟')) {
            return;
        }
        
        var $button = $(this);
        var originalText = $button.text();
        
        $button.text('در حال غیرفعالسازی...').prop('disabled', true);
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_deactivate_license',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            success: function(response) {
                if (response.success) {
                    alert('لایسنس غیرفعال شد');
                    location.reload();
                } else {
                    alert('خطا: ' + response.data);
                }
            },
            error: function() {
                alert('خطا در ارتباط با سرور');
            },
            complete: function() {
                $button.text(originalText).prop('disabled', false);
            }
        });
    });
    
    $('#check-license').on('click', function() {
        var $button = $(this);
        var originalText = $button.text();
        
        $button.text('در حال بررسی...').prop('disabled', true);
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_check_license',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            success: function(response) {
                if (response.success) {
                    alert('لایسنس معتبر است');
                    location.reload();
                } else {
                    alert('لایسنس نامعتبر است: ' + response.data);
                }
            },
            error: function() {
                alert('خطا در ارتباط با سرور');
            },
            complete: function() {
                $button.text(originalText).prop('disabled', false);
            }
        });
    });
});"""

    def _get_admin_functions_js_template(self):
        """قالب JavaScript توابع کمکی"""
        return """// توابع کمکی مدیریت لایسنس تکنولومی
console.log('License management functions loaded');"""

    def _get_admin_ui_js_template(self):
        """قالب JavaScript رابط کاربری"""
        return """// رابط کاربری لایسنس تکنولومی
jQuery(document).ready(function($) {
    console.log('License UI loaded');
});"""