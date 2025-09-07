/**
 * مدیریت رابط کاربری لایسنس تکنولومی
 */

jQuery(document).ready(function($) {
    'use strict';
    
    /**
     * انیمیشن کارت‌ها
     */
    $('.license-card').hover(function() {
        $(this).addClass('hovered');
    }, function() {
        $(this).removeClass('hovered');
    });
    
    /**
     * اسکرول هموار
     */
    $('a[href^="#"]').on('click', function(e) {
        var target = $(this.getAttribute('href'));
        if (target.length) {
            e.preventDefault();
            $('html, body').animate({
                scrollTop: target.offset().top - 50
            }, 500);
        }
    });
    
    /**
     * مدیریت تب‌ها
     */
    $('.nav-tab').on('click', function(e) {
        e.preventDefault();
        
        var $tab = $(this);
        var targetId = $tab.attr('href');
        
        // تغییر تب فعال
        $('.nav-tab').removeClass('nav-tab-active');
        $tab.addClass('nav-tab-active');
        
        // نمایش محتوا
        $('.tab-content').hide();
        $(targetId).show();
        
        // ذخیره در localStorage
        try {
            localStorage.setItem('{{PLUGIN_SLUG}}_active_tab', targetId);
        } catch (e) {
            // نادیده گرفتن خطا
        }
    });
    
    /**
     * بازیابی تب فعال
     */
    try {
        var activeTab = localStorage.getItem('{{PLUGIN_SLUG}}_active_tab');
        if (activeTab && $(activeTab).length) {
            $('.nav-tab[href="' + activeTab + '"]').click();
        }
    } catch (e) {
        // نادیده گرفتن خطا
    }
    
    /**
     * اعتبارسنجی real-time
     */
    $('#license-key').on('blur', function() {
        var $input = $(this);
        var value = $input.val().trim();
        
        if (value && !TechnolomiLicense.isValidKey(value)) {
            TechnolomiLicense.showInputError($input, 'فرمت کلید لایسنس صحیح نیست');
        } else {
            TechnolomiLicense.clearInputError($input);
        }
    });
    
    /**
     * مدیریت کلیدهای میانبر
     */
    $(document).on('keydown', function(e) {
        // Escape برای بستن اعلان‌ها
        if (e.keyCode === 27) {
            $('.technolomi-notification .notice-dismiss').click();
        }
        
        // Ctrl/Cmd + S برای ذخیره (جلوگیری از عمل پیش‌فرض)
        if ((e.ctrlKey || e.metaKey) && e.keyCode === 83) {
            if ($('#activate-license-form').length) {
                e.preventDefault();
                $('#activate-license-form').submit();
            }
        }
    });
    
    /**
     * tooltip ها
     */
    $('[data-tooltip]').each(function() {
        var $element = $(this);
        var text = $element.data('tooltip');
        $element.attr('title', text);
    });
    
    /**
     * نمایش/مخفی کردن کلید کامل
     */
    $('.show-full-key').on('click', function(e) {
        e.preventDefault();
        
        var $button = $(this);
        var $maskedKey = $button.siblings('.license-key');
        var $fullKey = $button.siblings('.full-key');
        
        if ($fullKey.is(':visible')) {
            $fullKey.hide();
            $maskedKey.show();
            $button.text('نمایش کامل');
        } else {
            $maskedKey.hide();
            $fullKey.show();
            $button.text('مخفی کردن');
        }
    });
    
    /**
     * رفرش دستی وضعیت
     */
    $('.refresh-status').on('click', function(e) {
        e.preventDefault();
        
        var $button = $(this);
        var originalText = $button.html();
        
        $button.html('<span class="dashicons dashicons-update"></span> در حال بررسی...')
               .prop('disabled', true);
        
        // درخواست AJAX برای رفرش
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_refresh_status',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            timeout: 15000,
            success: function(response) {
                if (response.success) {
                    TechnolomiLicense.showNotification('وضعیت به‌روزرسانی شد', 'success');
                    setTimeout(function() {
                        location.reload();
                    }, 1000);
                } else {
                    TechnolomiLicense.showNotification('خطا در به‌روزرسانی', 'error');
                }
            },
            error: function() {
                TechnolomiLicense.showNotification('خطا در ارتباط با سرور', 'error');
            },
            complete: function() {
                $button.html(originalText).prop('disabled', false);
            }
        });
    });
    
    /**
     * تست اتصال
     */
    $('.test-connection').on('click', function(e) {
        e.preventDefault();
        
        var $button = $(this);
        var originalText = $button.html();
        
        $button.html('<span class="dashicons dashicons-admin-site"></span> در حال تست...')
               .prop('disabled', true);
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_test_connection',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            timeout: 15000,
            success: function(response) {
                if (response.success) {
                    TechnolomiLicense.showNotification('اتصال برقرار است', 'success');
                } else {
                    TechnolomiLicense.showNotification('خطا در اتصال: ' + (response.data || 'نامشخص'), 'error');
                }
            },
            error: function() {
                TechnolomiLicense.showNotification('خطا در تست اتصال', 'error');
            },
            complete: function() {
                $button.html(originalText).prop('disabled', false);
            }
        });
    });
    
    /**
     * مدیریت modal ها (در صورت وجود)
     */
    $('.open-modal').on('click', function(e) {
        e.preventDefault();
        var targetModal = $(this).data('modal');
        $('#' + targetModal).fadeIn();
    });
    
    $('.close-modal, .modal-backdrop').on('click', function(e) {
        e.preventDefault();
        $('.modal').fadeOut();
    });
    
    /**
     * جستجو در لیست لایسنس‌ها
     */
    $('#license-search').on('input', function() {
        var searchTerm = $(this).val().toLowerCase();
        
        $('.license-card').each(function() {
            var $card = $(this);
            var productName = $card.find('h3').text().toLowerCase();
            
            if (productName.indexOf(searchTerm) !== -1 || searchTerm === '') {
                $card.show();
            } else {
                $card.hide();
            }
        });
    });
    
    /**
     * فیلتر بر اساس وضعیت
     */
    $('.status-filter').on('change', function() {
        var selectedStatus = $(this).val();
        
        $('.license-card').each(function() {
            var $card = $(this);
            
            if (selectedStatus === 'all' || $card.hasClass('status-' + selectedStatus)) {
                $card.show();
            } else {
                $card.hide();
            }
        });
    });
    
    /**
     * Progressive Enhancement
     */
    function enhanceUI() {
        // اضافه کردن loading states
        $('.button').on('click', function() {
            if (!$(this).hasClass('no-loading')) {
                $(this).addClass('processing');
            }
        });
        
        // smooth transitions
        $('.license-card, .button, .form-table input').addClass('smooth-transition');
        
        // accessible focus
        $('.button, input, select, textarea').on('focus', function() {
            $(this).addClass('focused');
        }).on('blur', function() {
            $(this).removeClass('focused');
        });
    }
    
    // اجرای تحسینات UI
    enhanceUI();
});