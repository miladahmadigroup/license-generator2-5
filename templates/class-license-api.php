<?php
/**
 * کلاس ارتباط با API سرور لایسنس - {{PLUGIN_NAME}}
 * تولید شده توسط نرم‌افزار خودکارساز لایسنس تکنولومی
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
    private $user_agent;
    
    public function __construct() {
        $this->api_url = rtrim('{{LICENSE_SERVER}}', '/') . '/wp-json/license-manager/v1/';
        $this->api_key = '{{API_KEY}}';
        $this->product_name = '{{PRODUCT_NAME}}';
        $this->product_slug = '{{PRODUCT_SLUG}}';
        $this->timeout = {{TIMEOUT}};
        $this->user_agent = $this->get_user_agent();
    }
    
    /**
     * فعالسازی لایسنس
     */
    public function activate_license($license_key) {
        $url = $this->api_url . 'activate';
        
        $data = array(
            'i0' => $this->product_name,
            'i1' => $this->product_slug,
            'i2' => sanitize_text_field($license_key),
            'i3' => $this->get_domain(),
            'i4' => $this->api_key,
            'i5' => $this->get_server_info()
        );
        
        $response = $this->make_request($url, $data, 'POST');
        
        if (is_wp_error($response)) {
            return array(
                'success' => false,
                'message' => 'خطا در ارتباط با سرور: ' . $response->get_error_message(),
                'data' => array()
            );
        }
        
        $response_code = wp_remote_retrieve_response_code($response);
        $body = wp_remote_retrieve_body($response);
        
        if ($response_code !== 200) {
            return array(
                'success' => false,
                'message' => 'خطا در سرور (کد: ' . $response_code . ')',
                'data' => array()
            );
        }
        
        $decoded_body = json_decode($body, true);
        
        if (json_last_error() !== JSON_ERROR_NONE) {
            return array(
                'success' => false,
                'message' => 'پاسخ سرور نامعتبر است',
                'data' => array()
            );
        }
        
        // بررسی پاسخ API
        if (isset($decoded_body['i5']) && $decoded_body['i5'] == 2) {
            return array(
                'success' => true,
                'message' => $decoded_body['message'] ?? 'لایسنس با موفقیت فعال شد',
                'data' => $decoded_body
            );
        } else {
            return array(
                'success' => false,
                'message' => $decoded_body['message'] ?? 'فعالسازی ناموفق بود',
                'data' => $decoded_body ?? array()
            );
        }
    }
    
    /**
     * بررسی اعتبار لایسنس
     */
    public function verify_license($license_key) {
        $url = $this->api_url . 'verify';
        
        $data = array(
            'i0' => $this->product_name,
            'i1' => $this->product_slug,
            'i2' => sanitize_text_field($license_key),
            'i3' => $this->get_domain(),
            'i4' => $this->api_key,
            'i5' => $this->get_server_info()
        );
        
        $response = $this->make_request($url, $data, 'POST');
        
        if (is_wp_error($response)) {
            {{#IF_CONNECTION_FAIL_CONTINUE}}
            // در صورت قطع اتصال، لایسنس را معتبر در نظر بگیر
            return array(
                'valid' => true,
                'message' => 'خطا در ارتباط با سرور - ادامه عملکرد',
                'data' => array()
            );
            {{/IF_CONNECTION_FAIL_CONTINUE}}
            {{#IF_CONNECTION_FAIL_STOP}}
            return array(
                'valid' => false,
                'message' => 'خطا در ارتباط با سرور: ' . $response->get_error_message(),
                'data' => array()
            );
            {{/IF_CONNECTION_FAIL_STOP}}
        }
        
        $response_code = wp_remote_retrieve_response_code($response);
        $body = wp_remote_retrieve_body($response);
        
        if ($response_code !== 200) {
            {{#IF_CONNECTION_FAIL_CONTINUE}}
            return array(
                'valid' => true,
                'message' => 'خطا در سرور - ادامه عملکرد',
                'data' => array()
            );
            {{/IF_CONNECTION_FAIL_CONTINUE}}
            {{#IF_CONNECTION_FAIL_STOP}}
            return array(
                'valid' => false,
                'message' => 'خطا در سرور (کد: ' . $response_code . ')',
                'data' => array()
            );
            {{/IF_CONNECTION_FAIL_STOP}}
        }
        
        $decoded_body = json_decode($body, true);
        
        if (json_last_error() !== JSON_ERROR_NONE) {
            {{#IF_CONNECTION_FAIL_CONTINUE}}
            return array(
                'valid' => true,
                'message' => 'پاسخ نامعتبر - ادامه عملکرد',
                'data' => array()
            );
            {{/IF_CONNECTION_FAIL_CONTINUE}}
            {{#IF_CONNECTION_FAIL_STOP}}
            return array(
                'valid' => false,
                'message' => 'پاسخ سرور نامعتبر است',
                'data' => array()
            );
            {{/IF_CONNECTION_FAIL_STOP}}
        }
        
        if (isset($decoded_body['i5']) && $decoded_body['i5'] == 2) {
            return array(
                'valid' => true,
                'message' => 'لایسنس معتبر است',
                'data' => $decoded_body
            );
        } else {
            return array(
                'valid' => false,
                'message' => $decoded_body['message'] ?? 'لایسنس نامعتبر است',
                'data' => $decoded_body ?? array()
            );
        }
    }
    
    /**
     * غیرفعالسازی لایسنس
     */
    public function deactivate_license($license_key) {
        $url = $this->api_url . 'deactivate';
        
        $data = array(
            'i0' => $this->product_name,
            'i1' => $this->product_slug,
            'i2' => sanitize_text_field($license_key),
            'i3' => $this->get_domain(),
            'i4' => $this->api_key,
            'i5' => $this->get_server_info()
        );
        
        $response = $this->make_request($url, $data, 'POST');
        
        if (is_wp_error($response)) {
            return array(
                'success' => false,
                'message' => 'خطا در ارتباط با سرور: ' . $response->get_error_message(),
                'data' => array()
            );
        }
        
        $response_code = wp_remote_retrieve_response_code($response);
        $body = wp_remote_retrieve_body($response);
        
        if ($response_code !== 200) {
            return array(
                'success' => false,
                'message' => 'خطا در سرور (کد: ' . $response_code . ')',
                'data' => array()
            );
        }
        
        $decoded_body = json_decode($body, true);
        
        if (json_last_error() !== JSON_ERROR_NONE) {
            return array(
                'success' => false,
                'message' => 'پاسخ سرور نامعتبر است',
                'data' => array()
            );
        }
        
        return array(
            'success' => true,
            'message' => $decoded_body['message'] ?? 'لایسنس غیرفعال شد',
            'data' => $decoded_body
        );
    }
    
    /**
     * دریافت اطلاعات لایسنس از سرور
     */
    public function get_license_info($license_key) {
        $url = $this->api_url . 'info';
        
        $data = array(
            'i0' => $this->product_name,
            'i1' => $this->product_slug,
            'i2' => sanitize_text_field($license_key),
            'i3' => $this->get_domain(),
            'i4' => $this->api_key
        );
        
        $response = $this->make_request($url, $data, 'POST');
        
        if (is_wp_error($response)) {
            return array(
                'success' => false,
                'message' => 'خطا در ارتباط با سرور',
                'data' => array()
            );
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        
        if (isset($body['i5']) && $body['i5'] == 2) {
            return array(
                'success' => true,
                'data' => $body
            );
        } else {
            return array(
                'success' => false,
                'message' => $body['message'] ?? 'خطا در دریافت اطلاعات',
                'data' => array()
            );
        }
    }
    
    /**
     * ارسال درخواست به API
     */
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
                'User-Agent' => $this->user_agent,
                'X-License-Client' => 'WordPress-Plugin',
                'X-Product-Slug' => $this->product_slug
            ),
            'body' => wp_json_encode($data),
            'cookies' => array(),
            'sslverify' => true, // بهتر است true باشد در production
            'compress' => true
        );
        
        // اضافه کردن header های امنیتی
        if (function_exists('wp_generate_uuid4')) {
            $args['headers']['X-Request-ID'] = wp_generate_uuid4();
        }
        
        // Retry mechanism
        $max_retries = 2;
        $retry_count = 0;
        
        do {
            $response = wp_remote_request($url, $args);
            
            if (!is_wp_error($response)) {
                break;
            }
            
            $retry_count++;
            
            // انتظار قبل از تلاش مجدد
            if ($retry_count < $max_retries) {
                sleep(1);
            }
            
        } while ($retry_count < $max_retries);
        
        return $response;
    }
    
    {{#IF_DOMAIN_BINDING}}
    /**
     * دریافت دامنه فعلی
     */
    private function get_domain() {
        $domain = $_SERVER['HTTP_HOST'] ?? '';
        
        // حذف www
        $domain = preg_replace('/^www\./', '', $domain);
        
        // حذف پورت
        $domain = explode(':', $domain)[0];
        
        // حذف فاصله‌های اضافی
        $domain = trim(strtolower($domain));
        
        // اعتبارسنجی دامنه
        if (!filter_var($domain, FILTER_VALIDATE_DOMAIN)) {
            $domain = 'localhost';
        }
        
        return $domain;
    }
    {{/IF_DOMAIN_BINDING}}
    {{^IF_DOMAIN_BINDING}}
    /**
     * دریافت دامنه فعلی (غیرفعال)
     */
    private function get_domain() {
        return 'unrestricted';
    }
    {{/IF_DOMAIN_BINDING}}
    
    /**
     * تولید User Agent
     */
    private function get_user_agent() {
        $wp_version = get_bloginfo('version');
        $php_version = PHP_VERSION;
        $plugin_version = '{{PLUGIN_VERSION}}';
        
        return "{{PLUGIN_SLUG}}/{$plugin_version} (WordPress/{$wp_version}; PHP/{$php_version}; " . home_url() . ")";
    }
    
    /**
     * دریافت اطلاعات سرور
     */
    private function get_server_info() {
        return array(
            'wp_version' => get_bloginfo('version'),
            'php_version' => PHP_VERSION,
            'server_software' => $_SERVER['SERVER_SOFTWARE'] ?? 'Unknown',
            'mysql_version' => $this->get_mysql_version(),
            'site_url' => home_url(),
            'admin_email' => get_option('admin_email'),
            'timezone' => get_option('timezone_string') ?: 'UTC',
            'language' => get_locale(),
            'multisite' => is_multisite(),
            'ssl' => is_ssl()
        );
    }
    
    /**
     * دریافت نسخه MySQL
     */
    private function get_mysql_version() {
        global $wpdb;
        
        try {
            return $wpdb->get_var("SELECT VERSION()");
        } catch (Exception $e) {
            return 'Unknown';
        }
    }
    
    /**
     * تست اتصال به سرور
     */
    public function test_connection() {
        $url = $this->api_url . 'ping';
        
        $args = array(
            'method' => 'GET',
            'timeout' => 10,
            'headers' => array(
                'User-Agent' => $this->user_agent
            ),
            'sslverify' => true
        );
        
        $response = wp_remote_request($url, $args);
        
        if (is_wp_error($response)) {
            return array(
                'success' => false,
                'message' => 'خطا در اتصال: ' . $response->get_error_message()
            );
        }
        
        $response_code = wp_remote_retrieve_response_code($response);
        
        if ($response_code === 200) {
            return array(
                'success' => true,
                'message' => 'اتصال برقرار است'
            );
        } else {
            return array(
                'success' => false,
                'message' => 'سرور پاسخ نمی‌دهد (کد: ' . $response_code . ')'
            );
        }
    }
    
    /**
     * دریافت وضعیت سرور
     */
    public function get_server_status() {
        $url = $this->api_url . 'status';
        
        $response = $this->make_request($url, array(), 'GET');
        
        if (is_wp_error($response)) {
            return array(
                'success' => false,
                'message' => 'خطا در ارتباط با سرور'
            );
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        
        return array(
            'success' => true,
            'data' => $body
        );
    }
    
    /**
     * انکود کردن داده‌ها برای امنیت بیشتر
     */
    private function encode_data($data) {
        return base64_encode(wp_json_encode($data));
    }
    
    /**
     * دیکود کردن داده‌ها
     */
    private function decode_data($encoded_data) {
        $decoded = base64_decode($encoded_data);
        return json_decode($decoded, true);
    }
    
    /**
     * validation امنیتی اضافی
     */
    private function validate_response($response_data) {
        // بررسی structure پاسخ
        $required_fields = array('i5');
        
        foreach ($required_fields as $field) {
            if (!isset($response_data[$field])) {
                return false;
            }
        }
        
        return true;
    }
    
    /**
     * لاگ درخواست‌های API
     */
    private function log_api_request($url, $method, $response_code) {
        if (defined('WP_DEBUG') && WP_DEBUG) {
            $log_entry = sprintf(
                '[%s] API Request: %s %s - Response: %d',
                current_time('Y-m-d H:i:s'),
                $method,
                $url,
                $response_code
            );
            
            error_log($log_entry);
        }
    }
}