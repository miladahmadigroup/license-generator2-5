<?php
/**
 * کلاس مشترک مدیریت لایسنس
 * برای استفاده توسط چندین افزونه/قالب
 * تولید شده توسط نرم‌افزار خودکارساز لایسنس تکنولومی
 */

if (!defined('ABSPATH')) {
    exit;
}

if (!class_exists('Shared_License_Manager')) {
    
    class Shared_License_Manager {
        
        const TABLE_NAME = 'technolomi_licenses';
        const VERSION = '1.0.0';
        
        /**
         * ایجاد جدول مشترک لایسنس‌ها
         */
        public static function create_shared_license_table() {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            // بررسی وجود جدول
            if ($wpdb->get_var("SHOW TABLES LIKE '$table_name'") == $table_name) {
                return;
            }
            
            $charset_collate = $wpdb->get_charset_collate();
            
            $sql = "CREATE TABLE $table_name (
                id bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
                product_name varchar(255) NOT NULL,
                product_slug varchar(100) NOT NULL,
                license_key varchar(255) DEFAULT NULL,
                status tinyint(1) DEFAULT 0 COMMENT '0=ایجاد نشده, 1=در انتظار, 2=نامعتبر, 3=معتبر, 4=منقضی, 5=غیرفعال',
                activated_at datetime DEFAULT NULL,
                expires_at datetime DEFAULT NULL,
                deactivated_by varchar(100) DEFAULT NULL,
                license_data longtext DEFAULT NULL,
                domain varchar(255) DEFAULT NULL,
                last_check datetime DEFAULT NULL,
                created_at datetime DEFAULT CURRENT_TIMESTAMP,
                updated_at datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY product_slug (product_slug),
                KEY status (status),
                KEY domain (domain),
                KEY expires_at (expires_at)
            ) $charset_collate;";
            
            require_once(ABSPATH . 'wp-admin/includes/upgrade.php');
            dbDelta($sql);
            
            // ایجاد index ها
            $wpdb->query("CREATE INDEX idx_product_status ON $table_name (product_slug, status)");
            $wpdb->query("CREATE INDEX idx_domain_status ON $table_name (domain, status)");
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
            
            // تنظیم تاریخ فعالسازی
            if ($status == 3 && $license_key) {
                $license_data['activated_at'] = current_time('mysql');
                $license_data['last_check'] = current_time('mysql');
            }
            
            // تنظیم تاریخ انقضا
            if ($expires_at) {
                $license_data['expires_at'] = $expires_at;
            }
            
            // بررسی وجود رکورد
            $existing = $wpdb->get_row($wpdb->prepare(
                "SELECT id FROM $table_name WHERE product_slug = %s",
                $product_slug
            ));
            
            if ($existing) {
                $result = $wpdb->update(
                    $table_name,
                    $license_data,
                    array('product_slug' => $product_slug),
                    array('%s', '%s', '%s', '%d', '%s', '%s', '%s'),
                    array('%s')
                );
            } else {
                $license_data['created_at'] = current_time('mysql');
                $result = $wpdb->insert(
                    $table_name,
                    $license_data,
                    array('%s', '%s', '%s', '%d', '%s', '%s', '%s', '%s')
                );
            }
            
            if ($result === false) {
                error_log('License Manager: Failed to save license data for ' . $product_slug);
            }
            
            return $result !== false;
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
                    'deactivated_by' => null,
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
                'deactivated_by' => $result['deactivated_by'],
                'domain' => $result['domain'],
                'last_check' => $result['last_check']
            );
        }
        
        /**
         * بررسی امکان استفاده از محصول
         */
        public static function can_use_plugin($product_slug) {
            $license_info = self::get_license_info($product_slug);
            
            // بررسی وضعیت معتبر
            if ($license_info['status'] != 3) {
                return false;
            }
            
            // بررسی انقضا
            if ($license_info['expires_at']) {
                $expires_timestamp = strtotime($license_info['expires_at']);
                if ($expires_timestamp && $expires_timestamp < time()) {
                    // لایسنس منقضی شده
                    self::save_license_data(
                        $product_slug,
                        '',
                        $license_info['key'],
                        4, // منقضی
                        $license_info['data'],
                        $license_info['expires_at']
                    );
                    return false;
                }
            }
            
            // بررسی دامنه (اگر تنظیم شده باشد)
            if (!empty($license_info['domain']) && $license_info['domain'] !== self::get_current_domain()) {
                $allowed_domains = array('localhost', '127.0.0.1', 'local.test', 'example.com');
                if (!in_array(self::get_current_domain(), $allowed_domains)) {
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
         * حذف لایسنس
         */
        public static function delete_license($product_slug) {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            return $wpdb->delete(
                $table_name,
                array('product_slug' => sanitize_text_field($product_slug)),
                array('%s')
            );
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
                array('product_slug' => sanitize_text_field($product_slug)),
                array('%s'),
                array('%s')
            );
        }
        
        /**
         * دریافت دامنه فعلی
         */
        public static function get_current_domain() {
            $domain = $_SERVER['HTTP_HOST'] ?? '';
            
            // حذف www
            $domain = preg_replace('/^www\./', '', $domain);
            
            // حذف پورت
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
                'expired' => 0,
                'invalid' => 0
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
                    case 2:
                        $formatted_stats['invalid'] = $stat['count'];
                        break;
                    default:
                        $formatted_stats['inactive'] += $stat['count'];
                }
            }
            
            return $formatted_stats;
        }
        
        /**
         * پاک‌سازی لایسنس‌های قدیمی
         */
        public static function cleanup_old_licenses($days = 90) {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            // حذف لایسنس‌های غیرفعال بیش از X روز
            $result = $wpdb->query($wpdb->prepare(
                "DELETE FROM $table_name WHERE status IN (0, 2, 5) AND created_at < %s",
                date('Y-m-d H:i:s', time() - ($days * 24 * 3600))
            ));
            
            return $result;
        }
        
        /**
         * تبدیل وضعیت به رنگ
         */
        public static function get_status_color($status) {
            $colors = array(
                0 => '#6c757d', // خاکستری
                1 => '#ffc107', // زرد
                2 => '#dc3545', // قرمز
                3 => '#28a745', // سبز
                4 => '#fd7e14', // نارنجی
                5 => '#6f42c1'  // بنفش
            );
            
            return $colors[$status] ?? '#6c757d';
        }
    }
}