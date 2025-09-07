/**
 * جاوااسکریپت مدیریت لایسنس تکنولومی - بخش اصلی
 */

jQuery(document).ready(function($) {
    'use strict';
    
    // متغیرها
    var ajaxInProgress = false;
    var strings = {{PLUGIN_SLUG}}_ajax.strings || {};
    
    /**
     * فعالسازی لایسنس
     */
    $('#activate-license-form').on('submit', function(e) {
        e.preventDefault();
        
        if (ajaxInProgress) {
            return false;
        }
        
        var $form = $(this);
        var $button = $form.find('button[type="submit"]');
        var $input = $('#license-key');
        var licenseKey = $input.val().trim();
        
        // اعتبارسنجی
        if (!licenseKey) {
            TechnolomiLicense.showNotification(strings.enter_license_key || 'لطفاً کلید لایسنس را وارد کنید', 'error');
            $input.focus();
            return false;
        }
        
        if (!TechnolomiLicense.isValidKey(licenseKey)) {
            TechnolomiLicense.showNotification('فرمت کلید لایسنس صحیح نیست', 'error');
            $input.focus();
            return false;
        }
        
        // شروع درخواست
        ajaxInProgress = true;
        TechnolomiLicense.setButtonLoading($button, strings.activating || 'در حال فعالسازی...');
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_activate_license',
                license_key: licenseKey,
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            timeout: 30000,
            success: function(response) {
                if (response.success) {
                    TechnolomiLicense.showNotification('لایسنس با موفقیت فعال شد!', 'success');
                    setTimeout(function() {
                        location.reload();
                    }, 1500);
                } else {
                    var errorMessage = response.data || 'خطای نامشخص';
                    TechnolomiLicense.showNotification('خطا: ' + errorMessage, 'error');
                }
            },
            error: function(xhr, status, error) {
                var errorMessage = TechnolomiLicense.getErrorMessage(xhr, status);
                TechnolomiLicense.showNotification(errorMessage, 'error');
            },
            complete: function() {
                ajaxInProgress = false;
                TechnolomiLicense.resetButton($button, '<span class="dashicons dashicons-admin-network"></span> فعالسازی لایسنس');
            }
        });
    });
    
    /**
     * غیرفعالسازی لایسنس
     */
    $('#deactivate-license').on('click', function(e) {
        e.preventDefault();
        
        if (ajaxInProgress) {
            return false;
        }
        
        var confirmMessage = strings.confirm_deactivate || 'آیا مطمئن هستید که می‌خواهید لایسنس را غیرفعال کنید؟';
        
        if (!confirm(confirmMessage)) {
            return false;
        }
        
        var $button = $(this);
        
        ajaxInProgress = true;
        TechnolomiLicense.setButtonLoading($button, strings.deactivating || 'در حال غیرفعالسازی...');
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_deactivate_license',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            timeout: 30000,
            success: function(response) {
                if (response.success) {
                    TechnolomiLicense.showNotification('لایسنس غیرفعال شد', 'success');
                    setTimeout(function() {
                        location.reload();
                    }, 1500);
                } else {
                    var errorMessage = response.data || 'خطا در غیرفعالسازی';
                    TechnolomiLicense.showNotification('خطا: ' + errorMessage, 'error');
                }
            },
            error: function(xhr, status, error) {
                var errorMessage = TechnolomiLicense.getErrorMessage(xhr, status);
                TechnolomiLicense.showNotification(errorMessage, 'error');
            },
            complete: function() {
                ajaxInProgress = false;
                TechnolomiLicense.resetButton($button, '<span class="dashicons dashicons-dismiss"></span> غیرفعال کردن لایسنس');
            }
        });
    });
    
    /**
     * بررسی لایسنس
     */
    $('#check-license').on('click', function(e) {
        e.preventDefault();
        
        if (ajaxInProgress) {
            return false;
        }
        
        var $button = $(this);
        var isUpdate = $button.text().indexOf('مجدد') !== -1;
        
        ajaxInProgress = true;
        TechnolomiLicense.setButtonLoading($button, strings.checking || 'در حال بررسی...');
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_check_license',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            timeout: 30000,
            success: function(response) {
                if (response.success) {
                    TechnolomiLicense.showNotification('لایسنس معتبر است', 'success');
                    if (isUpdate) {
                        setTimeout(function() {
                            location.reload();
                        }, 1500);
                    }
                } else {
                    var errorMessage = response.data || 'لایسنس نامعتبر است';
                    TechnolomiLicense.showNotification(errorMessage, 'error');
                }
            },
            error: function(xhr, status, error) {
                var errorMessage = TechnolomiLicense.getErrorMessage(xhr, status);
                TechnolomiLicense.showNotification(errorMessage, 'error');
            },
            complete: function() {
                ajaxInProgress = false;
                
                if (isUpdate) {
                    TechnolomiLicense.resetButton($button, '<span class="dashicons dashicons-update"></span> بررسی مجدد');
                } else {
                    TechnolomiLicense.resetButton($button, '<span class="dashicons dashicons-search"></span> بررسی لایسنس');
                }
            }
        });
    });
    
    /**
     * فرمت کردن کلید لایسنس
     */
    $('#license-key').on('input', function() {
        var $input = $(this);
        var value = $input.val().toUpperCase().replace(/[^A-Z0-9]/g, '');
        
        // فرمت XXXX-XXXX-XXXX-XXXX
        if (value.length > 0) {
            value = value.match(/.{1,4}/g).join('-');
            if (value.length > 19) {
                value = value.substring(0, 19);
            }
        }
        
        $input.val(value);
        
        // تغییر رنگ border
        if (TechnolomiLicense.isValidKey(value)) {
            $input.removeClass('invalid').addClass('valid');
        } else {
            $input.removeClass('valid').addClass('invalid');
        }
    });
    
    /**
     * مدیریت کلید Enter
     */
    $(document).on('keypress', '#license-key', function(e) {
        if (e.which === 13) {
            e.preventDefault();
            $('#activate-license-form').submit();
        }
    });
    
    /**
     * کپی کلید لایسنس
     */
    $('.copy-license-key').on('click', function(e) {
        e.preventDefault();
        
        var $button = $(this);
        var licenseKey = $button.data('key') || $('#license-key').val();
        
        if (!licenseKey) {
            TechnolomiLicense.showNotification('هیچ کلید لایسنسی برای کپی وجود ندارد', 'error');
            return;
        }
        
        if (TechnolomiLicense.copyToClipboard(licenseKey)) {
            TechnolomiLicense.showNotification('کلید لایسنس کپی شد', 'success');
            
            var originalText = $button.html();
            $button.html('<span class="dashicons dashicons-yes"></span> کپی شد');
            
            setTimeout(function() {
                $button.html(originalText);
            }, 2000);
        } else {
            TechnolomiLicense.showNotification('خطا در کپی کردن', 'error');
        }
    });
    
    // راه‌اندازی اولیه
    TechnolomiLicense.init();
    
    // Debug mode
    if (typeof console !== 'undefined' && {{PLUGIN_SLUG}}_ajax.debug) {
        console.log('Technolomi License Manager loaded for: {{PRODUCT_NAME}}');
    }
});