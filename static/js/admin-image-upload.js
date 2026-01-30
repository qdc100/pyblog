(function($) {
    'use strict';

    console.log('admin-image-upload.js 已加载');

    // 在页面加载完成后执行
    $(document).ready(function() {
        console.log('DOM 已准备好，初始化图片上传功能');
        // 等待表单加载完成
        setTimeout(function() {
            initImageUpload();
        }, 500);
    });

    function initImageUpload() {
        console.log('初始化图片上传功能...');

        // 找到按钮和文件输入框
        var uploadButton = $('#image-upload-btn');
        var fileInput = $('#image-upload-input');
        var uploadStatus = $('#upload-status');
        var bodyTextarea = $('#id_body');

        if (uploadButton.length === 0 || fileInput.length === 0) {
            console.log('未找到上传按钮或文件输入框');
            return;
        }

        console.log('找到上传按钮和文件输入框');

        // 点击按钮时触发文件选择
        uploadButton.on('click', function() {
            fileInput.click();
        });

        // 文件选择后上传
        fileInput.on('change', function() {
            var file = this.files[0];
            if (!file) return;

            // 验证文件类型
            if (!file.type.match('image.*')) {
                alert('请选择图片文件！');
                return;
            }

            // 验证文件大小 (限制为 5MB)
            if (file.size > 5 * 1024 * 1024) {
                alert('图片大小不能超过 5MB！');
                return;
            }

            // 创建 FormData
            var formData = new FormData();
            formData.append('image', file);
            formData.append('name', file.name);
            formData.append('csrfmiddlewaretoken', getCsrfToken());

            // 显示上传状态
            uploadStatus.html('<span style="color: #666;">⏳ 正在上传...</span>').show();

            // 发送 AJAX 请求
            $.ajax({
                url: '/api/upload/image/',
                type: 'POST',
                data: formData,
                processData: false,
                contentType: false,
                success: function(response) {
                    if (response.success) {
                        var imageUrl = response.image_url;
                        var markdownSyntax = '![图片](' + imageUrl + ' "图片描述")';
                        
                        // 在光标位置插入 Markdown 语法
                        insertAtCursor(bodyTextarea, markdownSyntax);
                        
                        // 显示成功消息，只显示图片路径（已包含文件名）
                        var html = `
                            <div style="font-weight: bold; font-size: 14px;">上传成功</div>
                            <div style="font-size: 12px; color: #666; margin-top: 4px; word-break: break-all;">${imageUrl}</div>
                        `;
                        
                        uploadStatus.html(html).css({
                            'display': 'inline-block',
                            'vertical-align': 'middle',
                            'white-space': 'nowrap',
                            'padding': '8px',
                            'border': '1px solid #ccc'
                        }).show();
                    } else {
                        uploadStatus.html('<span style="color: #dc3545;">❌ 上传失败：' + (response.error || '未知错误') + '</span>').show();
                    }
                },
                error: function(xhr) {
                    var errorMsg = '上传失败';
                    try {
                        var response = JSON.parse(xhr.responseText);
                        if (response.error) {
                            errorMsg = response.error;
                        }
                    } catch (e) {}
                    uploadStatus.html('<span style="color: #dc3545;">❌ ' + errorMsg + '</span>').show();
                }
            });

            // 清空文件输入框
            fileInput.val('');
        });

        console.log('图片上传功能初始化完成');
    }

    // 在光标位置插入文本
    function insertAtCursor(textarea, text) {
        var startPos = textarea[0].selectionStart;
        var endPos = textarea[0].selectionEnd;
        var scrollTop = textarea[0].scrollTop;

        textarea.val(
            textarea.val().substring(0, startPos) +
            text +
            textarea.val().substring(endPos, textarea.val().length)
        );

        textarea[0].selectionStart = startPos + text.length;
        textarea[0].selectionEnd = startPos + text.length;
        textarea[0].scrollTop = scrollTop;
        
        // 触发 change 事件
        textarea.trigger('change');
    }

    // 获取 CSRF token
    function getCsrfToken() {
        return $('[name=csrfmiddlewaretoken]').val() || getCookie('csrftoken');
    }

    // 获取 cookie
    function getCookie(name) {
        var cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            var cookies = document.cookie.split(';');
            for (var i = 0; i < cookies.length; i++) {
                var cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // 复制图片 URL (全局函数，以便在 HTML 中调用)
    window.copyImageUrl = function() {
        var urlInput = document.getElementById('image-url-input');
        urlInput.select();
        urlInput.setSelectionRange(0, 99999); // 兼容移动设备
        
        try {
            document.execCommand('copy');
            alert('URL 已复制到剪贴板！');
        } catch (err) {
            // 如果 execCommand 不支持，使用现代 API
            navigator.clipboard.writeText(urlInput.value).then(function() {
                alert('URL 已复制到剪贴板！');
            }).catch(function() {
                alert('复制失败，请手动复制');
            });
        }
    };

})(jQuery || django.jQuery);