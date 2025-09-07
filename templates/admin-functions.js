/**
 * توابع کمکی مدیریت لایسنس تکنولومی
 */

(function() {
    'use strict';
    
    // ایجاد namespace
    window.TechnolomiLicense = window.TechnolomiLicense || {};
    
    var $ = jQuery;
    
    /**
     * نمایش اعلان
     */
    TechnolomiLicense.showNotification = function(message, type) {
        type = type || 'info';
        
        // حذف اعلان‌های قبلی
        $('.technolomi-notification').remove();
        
        var $notification = $('<div class="notice notice-' + type + ' technolomi-notification is-dismissible">')
            .html('<p>' + TechnolomiLicense.escapeHtml(message) + '</p>')
            .hide();
        
        // دکمه بستن
        $notification.append('<button type="button" class="notice-dismiss"><span class="screen-reader-text">بستن اعلان</span></button>');
        
        // نمایش
        $('.technolomi-license-wrap').prepend($notification);
        $notification.slideDown();
        
        // بستن خودکار
        setTimeout(function() {
            $notification.fadeOut(function() {
                $(this).remove();
            });
        }, 5000);
        
        // بستن دستی
        $notification.on('click', '.notice-dismiss', function() {
            $notification.fadeOut(function() {
                $(this).remove();
            });
        });
    };
    
    /**
     * تنظیم حالت loading برای دکمه
     */
    TechnolomiLicense.setButtonLoading = function($button, text) {
        $button.data('original-html', $button.html());
        $button.html(text)
            .addClass('loading')
            .prop('disabled', true);
    };
    
    /**
     * بازگردانی حالت عادی دکمه
     */
    TechnolomiLicense.resetButton = function($button, originalText) {
        var text = originalText || $button.data('original-html');
        $button.html(text)
            .removeClass('loading')
            .prop('disabled', false)
            .removeData('original-html');
    };
    
    /**
     * اعتبارسنجی فرمت کلید لایسنس
     */
    TechnolomiLicense.isValidKey = function(key) {
        var pattern = /^[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$/;
        return pattern.test(key);
    };
    
    /**
     * کپی به clipboard
     */
    TechnolomiLicense.copyToClipboard = function(text) {
        try {
            // روش جدید
            if (navigator.clipboard && window.isSecureContext) {
                navigator.clipboard.writeText(text);
                return true;
            }
            
            // روش قدیمی
            var textArea = document.createElement('textarea');
            textArea.value = text;
            textArea.style.position = 'absolute';
            textArea.style.left = '-999999px';
            
            document.body.appendChild(textArea);
            textArea.focus();
            textArea.select();
            
            var successful = document.execCommand('copy');
            document.body.removeChild(textArea);
            
            return successful;
        } catch (err) {
            console.error('خطا در کپی کردن:', err);
            return false;
        }
    };
    
    /**
     * escape HTML
     */
    TechnolomiLicense.escapeHtml = function(text) {
        var map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        };
        
        return text.replace(/[&<>"']/g, function(m) {
            return map[m];
        });
    };
    
    /**
     * دریافت پیام خطا
     */
    TechnolomiLicense.getErrorMessage = function(xhr, status) {
        if (status === 'timeout') {
            return 'زمان درخواست تمام شد. لطفاً مجدداً تلاش کنید.';
        } else if (xhr.status === 0) {
            return 'عدم دسترسی به اینترنت یا سرور';
        } else if (xhr.status >= 500) {
            return 'خطای داخلی سرور';
        } else {
            return 'خطا در ارتباط با سرور';
        }
    };
    
    /**
     * نمایش خطای input
     */
    TechnolomiLicense.showInputError = function($input, message) {
        TechnolomiLicense.clearInputError($input);
        
        $input.addClass('error');
        
        var $error = $('<div class="input-error">' + TechnolomiLicense.escapeHtml(message) + '</div>');
        $input.after($error);
    };
    
    /**
     * پاک کردن خطای input
     */
    TechnolomiLicense.clearInputError = function($input) {
        $input.removeClass('error');
        $input.siblings('.input-error').remove();
    };
    
    /**
     * راه‌اندازی اولیه
     */
    TechnolomiLicense.init = function() {
        // اضافه کردن CSS
        TechnolomiLicense.addInlineCSS();
        
        // فوکوس روی input در صورت خطا
        if ($('.notice-error').length && $('#license-key').length) {
            setTimeout(function() {
                $('#license-key').focus();
            }, 500);
        }
    };
    
    /**
     * اضافه کردن CSS inline
     */
    TechnolomiLicense.addInlineCSS = function() {
        if ($('#technolomi-inline-css').length) {
            return;
        }
        
        var css = 
            '.technolomi-license-wrap input.error {' +
                'border-color: #d63638 !important;' +
                'box-shadow: 0 0 0 1px #d63638 !important;' +
            '}' +
            '.input-error {' +
                'color: #d63638;' +
                'font-size: 12px;' +
                'margin-top: 5px;' +
                'display: block;' +
            '}' +
            '.technolomi-license-wrap input.valid {' +
                'border-color: #00a32a !important;' +
                'box-shadow: 0 0 0 1px #00a32a !important;' +
            '}' +
            '.button.loading {' +
                'position: relative;' +
                'color: transparent !important;' +
                'pointer-events: none;' +
            '}' +
            '.button.loading::after {' +
                'content: "";' +
                'position: absolute;' +
                'top: 50%;' +
                'left: 50%;' +
                'width: 16px;' +
                'height: 16px;' +
                'margin: -8px 0 0 -8px;' +
                'border: 2px solid #fff;' +
                'border-radius: 50%;' +
                'border-top-color: transparent;' +
                'animation: spin 1s linear infinite;' +
            '}' +
            '@keyframes spin {' +
                'to { transform: rotate(360deg); }' +
            '}';
            
        $('<style id="technolomi-inline-css">')
            .text(css)
            .appendTo('head');
    };
    
})();