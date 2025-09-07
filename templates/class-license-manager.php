<?php
/**
 * کلاس مدیریت لایسنس - {{PLUGIN_NAME}}
 * تولید شده توسط نرم‌افزار خودکارساز لایسنس تکنولومی
 * تاریخ: {{CURRENT_DATE}}
 */

if (!defined('ABSPATH')) {
    exit;
}

class {{CLASS_PREFIX}}_License_Manager {
    
    private static $instance = null;
    private $api;
    private $product_slug;
    private $product_name;
    
    /**
     * Singleton Pattern
     */
    public static function get_instance() {
        if (self::$instance === null) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    /**
     * Constructor
     */
    private function __construct() {
        $this->product_slug = '{{PRODUCT_SLUG}}';
        $this->product_name = '{{PRODUCT_NAME}}';
        $this->api = new {{CLASS_PREFIX}}_License_API();
        $this->init_hooks();
    }
    
    /**
     * راه‌اندازی hooks
     */
    private function init_hooks() {
        {{#IF_PERIODIC_CHECK}}
        // چک دوره‌ای لایسنس
        add_action('admin_init', array($this, 'check_license_status'));
        add_action('wp_loaded', array($this, 'check_license_status'));
        {{/IF_PERIODIC_CHECK}}
        
        // نمایش پیام‌های لایسنس
        add_action('admin_notices', array($this, 'show_license_notices'));
        
        // AJAX handlers
        add_action('wp_ajax_{{PLUGIN_SLUG}}_activate_license', array($this, 'ajax_activate_license'));
        add_action('wp_ajax_{{PLUGIN_SLUG}}_deactivate_license', array($this, 'ajax_deactivate_license'));
        add_action('wp_ajax_{{PLUGIN_SLUG}}_check_license', array($this, 'ajax_check_license'));
        
        // محافظت از deactivation
        add_action('deactivate_plugin', array($this, 'handle_plugin_deactivation'));
        
        // Hook برای بررسی لایسنس در frontend
        add_action('template_redirect', array($this, 'frontend_license_check'), 1);
    }
    
    {{#IF_PERIODIC_CHECK}}
    /**
     * بررسی وضعیت لایسنس
     */
    public function check_license_status() {
        // جلوگیری از چک مکرر در یک درخواست
        static $checked = false;
        if ($checked) {
            return;
        }
        $checked = true;
        
        // فقط در admin و اگر کاربر دسترسی مدیریت دارد
        if (!is_admin() || !current_user_can('manage_options')) {
            return;
        }
        
        $license_info = Shared_License_Manager::get_license_info($this->product_slug);
        
        // اگر لایسنس وجود ندارد یا غیرفعال است، چک نکن
        if ($license_info['status'] != 3) {
            return;
        }
        
        // بررسی نیاز به چک مجدد
        if (!Shared_License_Manager::needs_check($this->product_slug, {{CHECK_INTERVAL}})) {
            return;
        }
        
        // چک لایسنس از سرور
        $this->verify_license_from_server();
    }
    {{/IF_PERIODIC_CHECK}}
    
    /**
     * بررسی لایسنس از سرور
     */
    public function verify_license_from_server() {
        $license_info = Shared_License_Manager::get_license_info($this->product_slug);
        
        if (empty($license_info['key'])) {
            Shared_License_Manager::save_license_data(
                $this->product_slug,
                $this->product_name,
                '',
                0, // لایسنس ایجاد نشده
                array()
            );
            return false;
        }
        
        try {
            $result = $this->api->verify_license($license_info['key']);
            
            if ($result['valid']) {
                Shared_License_Manager::save_license_data(
                    $this->product_slug,
                    $this->product_name,
                    $license_info['key'],
                    3, // معتبر
                    $result['data'] ?? array(),
                    $result['data']['expires_at'] ?? null
                );
                
                // به‌روزرسانی زمان آخرین چک
                Shared_License_Manager::update_last_check($this->product_slug);
                
                return true;
            } else {
                {{#IF_CONNECTION_FAIL_CONTINUE}}
                // بررسی اینکه آیا خطا مربوط به اتصال است
                if (strpos(strtolower($result['message']), 'connection') !== false || 
                    strpos(strtolower($result['message']), 'timeout') !== false ||
                    strpos(strtolower($result['message']), 'اتصال') !== false) {
                    // در صورت مشکل اتصال، ادامه عملکرد
                    return true;
                }
                {{/IF_CONNECTION_FAIL_CONTINUE}}
                
                Shared_License_Manager::save_license_data(
                    $this->product_slug,
                    $this->product_name,
                    $license_info['key'],
                    2, // نامعتبر
                    array()
                );
                return false;
            }
        } catch (Exception $e) {
            {{#IF_CONNECTION_FAIL_CONTINUE}}
            // در صورت خطا در اتصال، ادامه عملکرد
            error_log('License verification failed for {{PRODUCT_SLUG}}: ' . $e->getMessage());
            return true;
            {{/IF_CONNECTION_FAIL_CONTINUE}}
            {{#IF_CONNECTION_FAIL_STOP}}
            return false;
            {{/IF_CONNECTION_FAIL_STOP}}
        }
    }
    
    /**
     * بررسی لایسنس برای استفاده عمومی
     */
    public static function verify_license() {
        $instance = self::get_instance();
        return $instance->verify_license_from_server();
    }
    
    /**
     * AJAX: فعالسازی لایسنس
     */
    public function ajax_activate_license() {
        // بررسی امنیت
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
            // فعالسازی لایسنس
            $result = $this->api->activate_license($license_key);
            
            if ($result['success']) {
                Shared_License_Manager::save_license_data(
                    $this->product_slug,
                    $this->product_name,
                    $license_key,
                    3, // معتبر
                    $result['data'] ?? array(),
                    $result['data']['expires_at'] ?? null
                );
                
                wp_send_json_success(array(
                    'message' => 'لایسنس با موفقیت فعال شد',
                    'data' => $result['data'] ?? array()
                ));
            } else {
                Shared_License_Manager::save_license_data(
                    $this->product_slug,
                    $this->product_name,
                    $license_key,
                    2, // نامعتبر
                    array()
                );
                wp_send_json_error($result['message'] ?? 'فعالسازی ناموفق بود');
            }
        } catch (Exception $e) {
            wp_send_json_error('خطا در فعالسازی: ' . $e->getMessage());
        }
    }
    
    /**
     * AJAX: غیرفعالسازی لایسنس
     */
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
            
            // در هر صورت لایسنس را در پایگاه داده غیرفعال کن
            Shared_License_Manager::save_license_data(
                $this->product_slug,
                $this->product_name,
                '',
                5, // غیرفعال شده
                array()
            );
            
            wp_send_json_success(array(
                'message' => 'لایسنس غیرفعال شد'
            ));
            
        } catch (Exception $e) {
            wp_send_json_error('خطا در غیرفعالسازی: ' . $e->getMessage());
        }
    }
    
    /**
     * AJAX: بررسی لایسنس
     */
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
    
    /**
     * دریافت اطلاعات لایسنس برای نمایش
     */
    public static function get_license_info() {
        $instance = self::get_instance();
        $info = Shared_License_Manager::get_license_info($instance->product_slug);
        
        // اطمینان از وجود status
        if (!isset($info['status']) || $info['status'] === null) {
            $info['status'] = 0; // پیش‌فرض
        }
        
        return array(
            'key' => $info['key'] ?? '',
            'status' => (int)$info['status'],
            'data' => $info['data'] ?? array(),
            'activated_at' => $info['activated_at'] ?? null,
            'expires_at' => $info['expires_at'] ?? null,
            'deactivated_by' => $info['deactivated_by'] ?? null,
            'domain' => $info['domain'] ?? '',
            'last_check' => $info['last_check'] ?? null
        );
    }
    
    /**
     * بررسی امکان استفاده از افزونه
     */
    public static function can_use_plugin() {
        $instance = self::get_instance();
        return Shared_License_Manager::can_use_plugin($instance->product_slug);
    }
    
    /**
     * نمایش اعلان‌های لایسنس
     */
    public function show_license_notices() {
        if (!current_user_can('manage_options')) {
            return;
        }
        
        // فقط در صفحات مربوطه نمایش بده
        $screen = get_current_screen();
        if (!$screen || strpos($screen->id, 'plugins') === false) {
            return;
        }
        
        $license_info = self::get_license_info();
        
        if ($license_info['status'] !== 3) {
            $status_name = Shared_License_Manager::get_status_name($license_info['status']);
            $class = $license_info['status'] == 0 ? 'notice-warning' : 'notice-error';
            
            echo '<div class="notice ' . esc_attr($class) . ' notice-license is-dismissible">';
            echo '<p><strong>' . esc_html($this->product_name) . ':</strong> لایسنس معتبر مورد نیاز است. وضعیت فعلی: ' . esc_html($status_name) . '</p>';
            echo '<p><a href="' . admin_url('admin.php?page={{MENU_SLUG}}-{{PRODUCT_SLUG}}') . '" class="button button-primary">مدیریت لایسنس</a></p>';
            echo '</div>';
        } elseif ($license_info['expires_at']) {
            $expires_timestamp = strtotime($license_info['expires_at']);
            $days_remaining = ceil(($expires_timestamp - time()) / (24 * 3600));
            
            // هشدار قبل از انقضا (30 روز)
            if ($days_remaining <= 30 && $days_remaining > 0) {
                echo '<div class="notice notice-warning notice-license is-dismissible">';
                echo '<p><strong>' . esc_html($this->product_name) . ':</strong> لایسنس شما ' . $days_remaining . ' روز دیگر منقضی می‌شود.</p>';
                echo '<p><a href="' . admin_url('admin.php?page={{MENU_SLUG}}-{{PRODUCT_SLUG}}') . '" class="button">تمدید لایسنس</a></p>';
                echo '</div>';
            }
        }
    }
    
    /**
     * بررسی لایسنس در frontend
     */
    public function frontend_license_check() {
        if (!self::can_use_plugin()) {
            // می‌توانید اقدامات محدودکننده انجام دهید
            // مثل حذف برخی ویژگی‌ها یا نمایش پیام
            
            // مثال: اضافه کردن متا تگ در head
            add_action('wp_head', function() {
                echo '<!-- License: Invalid or Expired -->' . "\n";
            });
            
            // محدود کردن برخی عملکردها
            add_filter('the_content', array($this, 'restrict_content_if_needed'), 999);
        }
    }
    
    /**
     * محدود کردن محتوا در صورت نیاز
     */
    public function restrict_content_if_needed($content) {
        // فقط در صورتی که لایسنس نامعتبر باشد
        if (!self::can_use_plugin() && !is_admin()) {
            // می‌توانید محدودیت‌هایی اعمال کنید
            // این مثال فقط برای نمایش است
        }
        return $content;
    }
    
    /**
     * مدیریت غیرفعالسازی افزونه
     */
    public function handle_plugin_deactivation($plugin) {
        $current_plugin = plugin_basename({{CONSTANT_PREFIX}}_PLUGIN_PATH . '/{{PLUGIN_SLUG}}.php');
        
        if ($plugin === $current_plugin) {
            // می‌توانید اقدامات لازم قبل از غیرفعالسازی انجام دهید
            // مثل اطلاع رسانی به سرور
            
            $license_info = Shared_License_Manager::get_license_info($this->product_slug);
            if ($license_info['status'] == 3 && !empty($license_info['key'])) {
                try {
                    $this->api->deactivate_license($license_info['key']);
                } catch (Exception $e) {
                    // لاگ خطا
                    error_log('Failed to deactivate license on plugin deactivation: ' . $e->getMessage());
                }
            }
        }
    }
    
    /**
     * دریافت وضعیت لایسنس به صورت متنی
     */
    public static function get_license_status_text() {
        $license_info = self::get_license_info();
        $status_name = Shared_License_Manager::get_status_name($license_info['status']);
        
        if ($license_info['status'] == 3 && $license_info['expires_at']) {
            $expires_timestamp = strtotime($license_info['expires_at']);
            $days_remaining = ceil(($expires_timestamp - time()) / (24 * 3600));
            
            if ($days_remaining > 0) {
                $status_name .= ' (' . $days_remaining . ' روز باقی‌مانده)';
            }
        }
        
        return $status_name;
    }
    
    /**
     * بررسی اینکه آیا لایسنس نیاز به تمدید دارد
     */
    public static function needs_renewal($days_threshold = 30) {
        $license_info = self::get_license_info();
        
        if ($license_info['status'] != 3 || !$license_info['expires_at']) {
            return false;
        }
        
        $expires_timestamp = strtotime($license_info['expires_at']);
        $threshold_timestamp = time() + ($days_threshold * 24 * 3600);
        
        return $expires_timestamp <= $threshold_timestamp;
    }
    
    /**
     * دریافت URL مدیریت لایسنس
     */
    public static function get_license_management_url() {
        return admin_url('admin.php?page={{MENU_SLUG}}-{{PRODUCT_SLUG}}');
    }
    
    /**
     * تولید نام کلاس CSS برای وضعیت
     */
    public static function get_status_css_class() {
        $license_info = self::get_license_info();
        return Shared_License_Manager::get_status_class($license_info['status']);
    }
    
    /**
     * دریافت اطلاعات کامل برای نمایش در داشبورد
     */
    public static function get_dashboard_info() {
        $license_info = self::get_license_info();
        
        return array(
            'product_name' => '{{PRODUCT_NAME}}',
            'product_slug' => '{{PRODUCT_SLUG}}',
            'status' => $license_info['status'],
            'status_name' => Shared_License_Manager::get_status_name($license_info['status']),
            'status_class' => Shared_License_Manager::get_status_class($license_info['status']),
            'license_key' => $license_info['key'],
            'activated_at' => $license_info['activated_at'],
            'expires_at' => $license_info['expires_at'],
            'needs_renewal' => self::needs_renewal(),
            'management_url' => self::get_license_management_url(),
            'last_check' => $license_info['last_check']
        );
    }
    
    /**
     * validation اضافی برای امنیت
     */
    private function validate_license_request() {
        // بررسی IP در صورت نیاز
        $allowed_ips = array('127.0.0.1', '::1');
        $current_ip = $_SERVER['REMOTE_ADDR'] ?? '';
        
        // بررسی user agent
        $user_agent = $_SERVER['HTTP_USER_AGENT'] ?? '';
        
        // می‌توانید validationهای بیشتری اضافه کنید
        
        return true;
    }
    
    /**
     * لاگ فعالیت‌های لایسنس
     */
    private function log_license_activity($action, $details = array()) {
        $log_data = array(
            'product' => $this->product_slug,
            'action' => $action,
            'details' => $details,
            'timestamp' => current_time('mysql'),
            'user_id' => get_current_user_id(),
            'ip' => $_SERVER['REMOTE_ADDR'] ?? ''
        );
        
        // ذخیره در option یا فایل لاگ
        $logs = get_option('{{PLUGIN_SLUG}}_license_logs', array());
        $logs[] = $log_data;
        
        // نگه داشتن فقط 100 لاگ آخر
        if (count($logs) > 100) {
            $logs = array_slice($logs, -100);
        }
        
        update_option('{{PLUGIN_SLUG}}_license_logs', $logs);
    }
}

// راه‌اندازی خودکار
add_action('plugins_loaded', function() {
    if (class_exists('{{CLASS_PREFIX}}_License_Manager')) {
        {{CLASS_PREFIX}}_License_Manager::get_instance();
    }
});