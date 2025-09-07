<?php
/**
 * کلاس مدیریت رابط کاربری لایسنس - {{PLUGIN_NAME}}
 * تولید شده توسط نرم‌افزار خودکارساز لایسنس تکنولومی
 */

if (!defined('ABSPATH')) {
    exit;
}

class {{CLASS_PREFIX}}_License_Admin {
    
    private static $instance = null;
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
        
        add_action('admin_menu', array($this, 'add_admin_menu'));
        add_action('admin_enqueue_scripts', array($this, 'enqueue_scripts'));
        add_action('admin_init', array($this, 'handle_license_actions'));
    }
    
    /**
     * اضافه کردن منو به داشبورد
     */
    public function add_admin_menu() {
        // بررسی وجود منوی مشترک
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
        
        // اضافه کردن زیرمنو برای این محصول
        add_submenu_page(
            '{{MENU_SLUG}}',
            '{{PRODUCT_NAME}}',
            '{{PRODUCT_NAME}}',
            'manage_options',
            '{{MENU_SLUG}}-{{PRODUCT_SLUG}}',
            array($this, 'render_product_page')
        );
    }
    
    /**
     * بارگذاری فایل‌های CSS و JS
     */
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
        
        // JavaScript - توابع کمکی (باید اول لود شود)
        wp_enqueue_script(
            '{{PLUGIN_SLUG}}-admin-functions',
            $plugin_url . 'assets/admin-functions.js',
            array('jquery'),
            '{{PLUGIN_VERSION}}',
            true
        );
        
        // JavaScript - اصلی
        wp_enqueue_script(
            '{{PLUGIN_SLUG}}-admin-js',
            $plugin_url . 'assets/admin.js',
            array('jquery', '{{PLUGIN_SLUG}}-admin-functions'),
            '{{PLUGIN_VERSION}}',
            true
        );
        
        // JavaScript - رابط کاربری
        wp_enqueue_script(
            '{{PLUGIN_SLUG}}-admin-ui',
            $plugin_url . 'assets/admin-ui.js',
            array('jquery', '{{PLUGIN_SLUG}}-admin-functions'),
            '{{PLUGIN_VERSION}}',
            true
        );
        
        wp_localize_script(
            '{{PLUGIN_SLUG}}-admin-js',
            '{{PLUGIN_SLUG}}_ajax',
            array(
                'ajax_url' => admin_url('admin-ajax.php'),
                'nonce' => wp_create_nonce('{{PLUGIN_SLUG}}_license_nonce'),
                'debug' => (defined('WP_DEBUG') && WP_DEBUG),
                'strings' => array(
                    'activating' => 'در حال فعالسازی...',
                    'deactivating' => 'در حال غیرفعالسازی...',
                    'checking' => 'در حال بررسی...',
                    'success' => 'موفقیت',
                    'error' => 'خطا',
                    'confirm_deactivate' => 'آیا مطمئن هستید که می‌خواهید لایسنس را غیرفعال کنید؟',
                    'enter_license_key' => 'لطفاً کلید لایسنس را وارد کنید',
                    'connection_error' => 'خطا در ارتباط با سرور'
                )
            )
        );
    }واهید لایسنس را غیرفعال کنید؟',
                    'enter_license_key' => 'لطفاً کلید لایسنس را وارد کنید',
                    'connection_error' => 'خطا در ارتباط با سرور'
                )
            )
        );
    }
    
    /**
     * مدیریت اقدامات لایسنس از طریق GET
     */
    public function handle_license_actions() {
        if (!current_user_can('manage_options')) {
            return;
        }
        
        if (!isset($_GET['page']) || $_GET['page'] !== '{{MENU_SLUG}}-{{PRODUCT_SLUG}}') {
            return;
        }
        
        if (!isset($_GET['action']) || !isset($_GET['_wpnonce'])) {
            return;
        }
        
        if (!wp_verify_nonce($_GET['_wpnonce'], '{{PLUGIN_SLUG}}_license_action')) {
            wp_die('امنیت تأیید نشد');
        }
        
        $action = sanitize_text_field($_GET['action']);
        
        switch ($action) {
            case 'test_connection':
                $this->test_connection();
                break;
                
            case 'refresh_status':
                $this->refresh_license_status();
                break;
        }
    }
    
    /**
     * تست اتصال به سرور
     */
    private function test_connection() {
        $api = new {{CLASS_PREFIX}}_License_API();
        $result = $api->test_connection();
        
        if ($result['success']) {
            add_settings_error(
                '{{PLUGIN_SLUG}}_license',
                'connection_success',
                'اتصال به سرور موفقیت‌آمیز بود',
                'success'
            );
        } else {
            add_settings_error(
                '{{PLUGIN_SLUG}}_license',
                'connection_failed',
                'خطا در اتصال: ' . $result['message'],
                'error'
            );
        }
    }
    
    /**
     * تازه‌سازی وضعیت لایسنس
     */
    private function refresh_license_status() {
        $license_manager = {{CLASS_PREFIX}}_License_Manager::get_instance();
        $result = $license_manager->verify_license_from_server();
        
        if ($result) {
            add_settings_error(
                '{{PLUGIN_SLUG}}_license',
                'status_refreshed',
                'وضعیت لایسنس تازه‌سازی شد',
                'success'
            );
        } else {
            add_settings_error(
                '{{PLUGIN_SLUG}}_license',
                'status_refresh_failed',
                'خطا در تازه‌سازی وضعیت لایسنس',
                'error'
            );
        }
    }
    
    /**
     * نمایش صفحه اصلی
     */
    public function render_main_page() {
        $licenses = Shared_License_Manager::get_all_licenses();
        $stats = Shared_License_Manager::get_license_stats();
        ?>
        <div class="wrap technolomi-license-wrap">
            <h1 class="wp-heading-inline">
                <span class="dashicons dashicons-admin-network"></span>
                مدیریت لایسنس‌های تکنولومی
            </h1>
            
            <?php settings_errors('{{PLUGIN_SLUG}}_license'); ?>
            
            <!-- آمار کلی -->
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
                        <div class="no-licenses-icon">
                            <span class="dashicons dashicons-admin-plugins"></span>
                        </div>
                        <h3>هیچ محصول لایسنس‌داری نصب نشده است</h3>
                        <p>پس از نصب افزونه‌ها یا قالب‌های لایسنس‌دار تکنولومی، آن‌ها در این‌جا نمایش داده می‌شوند.</p>
                    </div>
                <?php else: ?>
                    <?php foreach ($licenses as $license): ?>
                        <?php 
                        $status_class = Shared_License_Manager::get_status_class($license['status']);
                        $status_color = Shared_License_Manager::get_status_color($license['status']);
                        ?>
                        <div class="license-card <?php echo esc_attr($status_class); ?>">
                            <div class="license-card-header">
                                <h3><?php echo esc_html($license['product_name']); ?></h3>
                                <span class="license-status-badge" style="background-color: <?php echo esc_attr($status_color); ?>">
                                    <?php echo esc_html(Shared_License_Manager::get_status_name($license['status'])); ?>
                                </span>
                            </div>
                            
                            <div class="license-card-body">
                                <?php if ($license['status'] == 3): ?>
                                    <div class="license-info">
                                        <?php if ($license['activated_at']): ?>
                                            <p><strong>فعال شده:</strong> <?php echo esc_html(date_i18n('Y/m/d H:i', strtotime($license['activated_at']))); ?></p>
                                        <?php endif; ?>
                                        
                                        <?php if ($license['expires_at']): ?>
                                            <?php 
                                            $expires_timestamp = strtotime($license['expires_at']);
                                            $days_remaining = ceil(($expires_timestamp - time()) / (24 * 3600));
                                            ?>
                                            <p><strong>انقضا:</strong> 
                                                <?php echo esc_html(date_i18n('Y/m/d', $expires_timestamp)); ?>
                                                <?php if ($days_remaining > 0): ?>
                                                    <span class="days-remaining">(<?php echo $days_remaining; ?> روز باقی‌مانده)</span>
                                                <?php endif; ?>
                                            </p>
                                        <?php endif; ?>
                                        
                                        <?php if ($license['last_check']): ?>
                                            <p><strong>آخرین بررسی:</strong> <?php echo esc_html(date_i18n('Y/m/d H:i', strtotime($license['last_check']))); ?></p>
                                        <?php endif; ?>
                                    </div>
                                <?php endif; ?>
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
            
            <!-- راهنمای سریع -->
            <div class="technolomi-help-section">
                <h2>راهنمای سریع</h2>
                <div class="help-grid">
                    <div class="help-item">
                        <span class="dashicons dashicons-admin-plugins"></span>
                        <h4>نصب محصولات</h4>
                        <p>محصولات تکنولومی را از طریق بخش افزونه‌ها یا قالب‌ها نصب کنید</p>
                    </div>
                    <div class="help-item">
                        <span class="dashicons dashicons-admin-network"></span>
                        <h4>فعالسازی لایسنس</h4>
                        <p>کلید لایسنس خود را از حساب کاربری تکنولومی دریافت و وارد کنید</p>
                    </div>
                    <div class="help-item">
                        <span class="dashicons dashicons-update"></span>
                        <h4>به‌روزرسانی خودکار</h4>
                        <p>محصولات لایسنس‌دار به‌صورت خودکار به‌روزرسانی می‌شوند</p>
                    </div>
                    <div class="help-item">
                        <span class="dashicons dashicons-sos"></span>
                        <h4>پشتیبانی</h4>
                        <p>در صورت مشکل با تیم پشتیبانی تکنولومی تماس بگیرید</p>
                    </div>
                </div>
            </div>
        </div>
        <?php
    }
    
    /**
     * نمایش صفحه محصول
     */
    public function render_product_page() {
        $license_info = {{CLASS_PREFIX}}_License_Manager::get_license_info();
        $api = new {{CLASS_PREFIX}}_License_API();
        
        // URLs برای اقدامات
        $test_connection_url = wp_nonce_url(
            admin_url('admin.php?page={{MENU_SLUG}}-{{PRODUCT_SLUG}}&action=test_connection'),
            '{{PLUGIN_SLUG}}_license_action'
        );
        
        $refresh_status_url = wp_nonce_url(
            admin_url('admin.php?page={{MENU_SLUG}}-{{PRODUCT_SLUG}}&action=refresh_status'),
            '{{PLUGIN_SLUG}}_license_action'
        );
        ?>
        <div class="wrap technolomi-license-wrap">
            <h1 class="wp-heading-inline">
                <span class="dashicons dashicons-admin-plugins"></span>
                لایسنس {{PRODUCT_NAME}}
            </h1>
            
            <a href="<?php echo esc_url(admin_url('admin.php?page={{MENU_SLUG}}')); ?>" class="page-title-action">
                ← بازگشت به لیست
            </a>
            
            <?php settings_errors('{{PLUGIN_SLUG}}_license'); ?>
            
            <div class="license-management-container">
                <!-- کارت وضعیت لایسنس -->
                <div class="license-status-card">
                    <div class="status-header">
                        <h2>وضعیت لایسنس</h2>
                        <div class="status-actions">
                            <a href="<?php echo esc_url($refresh_status_url); ?>" class="button button-small">
                                <span class="dashicons dashicons-update"></span>
                                تازه‌سازی
                            </a>
                            <a href="<?php echo esc_url($test_connection_url); ?>" class="button button-small">
                                <span class="dashicons dashicons-admin-site"></span>
                                تست اتصال
                            </a>
                        </div>
                    </div>
                    
                    <div class="status-indicator-container">
                        <div class="status-indicator status-<?php echo esc_attr($license_info['status']); ?>">
                            <span class="status-icon">
                                <?php 
                                switch($license_info['status']) {
                                    case 3: echo '<span class="dashicons dashicons-yes-alt"></span>'; break;
                                    case 2: echo '<span class="dashicons dashicons-dismiss"></span>'; break;
                                    case 4: echo '<span class="dashicons dashicons-clock"></span>'; break;
                                    default: echo '<span class="dashicons dashicons-warning"></span>';
                                }
                                ?>
                            </span>
                            <span class="status-text">
                                <?php echo esc_html(Shared_License_Manager::get_status_name($license_info['status'])); ?>
                            </span>
                        </div>
                        
                        <?php if ($license_info['status'] == 3): ?>
                            <div class="license-details">
                                <div class="detail-row">
                                    <span class="detail-label">کلید لایسنس:</span>
                                    <span class="detail-value">
                                        <code class="license-key"><?php echo esc_html($this->mask_license_key($license_info['key'])); ?></code>
                                        <button type="button" class="button-link show-full-key" onclick="toggleLicenseKey(this)">نمایش کامل</button>
                                        <span class="full-key" style="display: none;"><?php echo esc_html($license_info['key']); ?></span>
                                    </span>
                                </div>
                                
                                <?php if ($license_info['activated_at']): ?>
                                <div class="detail-row">
                                    <span class="detail-label">تاریخ فعالسازی:</span>
                                    <span class="detail-value"><?php echo esc_html(date_i18n('Y/m/d H:i', strtotime($license_info['activated_at']))); ?></span>
                                </div>
                                <?php endif; ?>
                                
                                <?php if (isset($license_info['data']['expires_at']) && $license_info['data']['expires_at']): ?>
                                <?php 
                                $expires_timestamp = strtotime($license_info['data']['expires_at']);
                                $days_remaining = ceil(($expires_timestamp - time()) / (24 * 3600));
                                ?>
                                <div class="detail-row">
                                    <span class="detail-label">تاریخ انقضا:</span>
                                    <span class="detail-value">
                                        <?php echo esc_html(date_i18n('Y/m/d', $expires_timestamp)); ?>
                                        <?php if ($days_remaining > 0): ?>
                                            <span class="days-remaining">(<?php echo $days_remaining; ?> روز باقی‌مانده)</span>
                                        <?php elseif ($days_remaining <= 0): ?>
                                            <span class="expired-warning">منقضی شده</span>
                                        <?php endif; ?>
                                    </span>
                                </div>
                                <?php endif; ?>
                                
                                <?php if ($license_info['domain']): ?>
                                <div class="detail-row">
                                    <span class="detail-label">دامنه:</span>
                                    <span class="detail-value"><?php echo esc_html($license_info['domain']); ?></span>
                                </div>
                                <?php endif; ?>
                                
                                <?php if ($license_info['last_check']): ?>
                                <div class="detail-row">
                                    <span class="detail-label">آخرین بررسی:</span>
                                    <span class="detail-value"><?php echo esc_html(date_i18n('Y/m/d H:i', strtotime($license_info['last_check']))); ?></span>
                                </div>
                                <?php endif; ?>
                            </div>
                        <?php endif; ?>
                    </div>
                </div>
                
                <!-- کارت مدیریت لایسنس -->
                <div class="license-actions-card">
                    <h2>مدیریت لایسنس</h2>
                    
                    <?php if ($license_info['status'] != 3): ?>
                        <form id="activate-license-form" class="license-form">
                            <div class="form-group">
                                <label for="license-key">کلید لایسنس</label>
                                <input type="text" id="license-key" class="regular-text" 
                                       value="<?php echo esc_attr($license_info['key']); ?>" 
                                       placeholder="مثال: XXXX-XXXX-XXXX-XXXX">
                                <p class="description">
                                    کلید لایسنس خود را از 
                                    <a href="{{SUPPORT_URL}}/my-account/" target="_blank">حساب کاربری</a> 
                                    خود در سایت تکنولومی دریافت کنید.
                                </p>
                            </div>
                            
                            <div class="form-actions">
                                <button type="submit" class="button button-primary button-large">
                                    <span class="dashicons dashicons-admin-network"></span>
                                    فعالسازی لایسنس
                                </button>
                                <button type="button" id="check-license" class="button button-secondary">
                                    <span class="dashicons dashicons-search"></span>
                                    بررسی لایسنس
                                </button>
                            </div>
                        </form>
                    <?php else: ?>
                        <div class="license-active-actions">
                            <button type="button" id="deactivate-license" class="button button-secondary">
                                <span class="dashicons dashicons-dismiss"></span>
                                غیرفعال کردن لایسنس
                            </button>
                            <button type="button" id="check-license" class="button button-secondary">
                                <span class="dashicons dashicons-update"></span>
                                بررسی مجدد
                            </button>
                        </div>
                    <?php endif; ?>
                </div>
                
                <!-- کارت اطلاعات محصول -->
                <div class="product-info-card">
                    <h2>اطلاعات محصول</h2>
                    <div class="product-details">
                        <div class="detail-row">
                            <span class="detail-label">نام محصول:</span>
                            <span class="detail-value">{{PRODUCT_NAME}}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">شناسه محصول:</span>
                            <span class="detail-value"><code>{{PRODUCT_SLUG}}</code></span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">نسخه:</span>
                            <span class="detail-value">{{PLUGIN_VERSION}}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">سرور لایسنس:</span>
                            <span class="detail-value">{{LICENSE_SERVER}}</span>
                        </div>
                    </div>
                </div>
                
                <!-- کارت پشتیبانی -->
                <div class="support-card">
                    <h2>پشتیبانی و منابع</h2>
                    <div class="support-links">
                        <a href="{{SUPPORT_URL}}" target="_blank" class="support-link">
                            <span class="dashicons dashicons-sos"></span>
                            <span>تماس با پشتیبانی</span>
                        </a>
                        <a href="{{SUPPORT_URL}}/docs" target="_blank" class="support-link">
                            <span class="dashicons dashicons-book"></span>
                            <span>مستندات</span>
                        </a>
                        <a href="{{SUPPORT_URL}}/my-account/" target="_blank" class="support-link">
                            <span class="dashicons dashicons-admin-users"></span>
                            <span>حساب کاربری</span>
                        </a>
                        <a href="{{SUPPORT_URL}}/contact/" target="_blank" class="support-link">
                            <span class="dashicons dashicons-email"></span>
                            <span>تماس با ما</span>
                        </a>
                    </div>
                    
                    <div class="support-note">
                        <p><strong>نکته:</strong> در صورت مشکل با لایسنس، لطفاً کلید لایسنس و آدرس سایت خود را در اختیار تیم پشتیبانی قرار دهید.</p>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
        function toggleLicenseKey(button) {
            var maskedKey = button.parentNode.querySelector('.license-key');
            var fullKey = button.parentNode.querySelector('.full-key');
            
            if (fullKey.style.display === 'none') {
                maskedKey.style.display = 'none';
                fullKey.style.display = 'inline';
                button.textContent = 'مخفی کردن';
            } else {
                maskedKey.style.display = 'inline';
                fullKey.style.display = 'none';
                button.textContent = 'نمایش کامل';
            }
        }
        </script>
        <?php
    }
    
    /**
     * مخفی کردن قسمتی از کلید لایسنس
     */
    private function mask_license_key($key) {
        if (strlen($key) <= 8) {
            return $key;
        }
        
        $start = substr($key, 0, 4);
        $end = substr($key, -4);
        $middle = str_repeat('*', strlen($key) - 8);
        
        return $start . $middle . $end;
    }
    
    /**
     * دریافت وضعیت محصول برای API
     */
    public function get_product_status() {
        return {{CLASS_PREFIX}}_License_Manager::get_dashboard_info();
    }
    
    /**
     * نمایش هشدارها در dashboard
     */
    public function show_dashboard_widgets() {
        $license_info = {{CLASS_PREFIX}}_License_Manager::get_license_info();
        
        if ($license_info['status'] !== 3) {
            add_action('admin_notices', function() use ($license_info) {
                $status_name = Shared_License_Manager::get_status_name($license_info['status']);
                echo '<div class="notice notice-warning license-dashboard-notice">';
                echo '<p><strong>{{PRODUCT_NAME}}:</strong> لایسنس در وضعیت ' . esc_html($status_name) . ' قرار دارد.</p>';
                echo '<p><a href="' . esc_url(admin_url('admin.php?page={{MENU_SLUG}}-{{PRODUCT_SLUG}}')) . '" class="button">مدیریت لایسنس</a></p>';
                echo '</div>';
            });
        }
    }
}

// راه‌اندازی خودکار در admin
if (is_admin()) {
    add_action('init', function() {
        if (class_exists('{{CLASS_PREFIX}}_License_Admin')) {
            {{CLASS_PREFIX}}_License_Admin::get_instance();
        }
    });
}