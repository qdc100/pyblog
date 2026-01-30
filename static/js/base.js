//bootstrap4 tooltips
$(function () {
    $('[data-toggle="tooltip"]').tooltip()
});
//回到顶部
$(window).scroll(function(){
    $('#to-top').hide();
    if ($(window).scrollTop()>=600){
        $('#to-top').show();
    };
});
$("#to-top").click(function () {
        var speed=400;//滑动的速度
        $('body,html').animate({ scrollTop: 0 }, speed);
        return false;
 });
//标题栏鼠标滑过显示下拉
$(function() {
	var $dropdownLi = $('ul.navbar-nav > li.dropdown');
	$dropdownLi.mouseover(function() {
		$(this).addClass('show');
		$(this).children('a.dropdown-toggle').attr('aria-expanded', 'true');
		$(this).children('div.dropdown-menu').addClass('show')
	}).mouseout(function() {
		$(this).removeClass('show');
		$(this).children('a.dropdown-toggle').attr('aria-expanded', 'false');
		$(this).children('div.dropdown-menu').removeClass('show')
	})
});
//锚点平滑移动到指定位置
function TOC_FUN(A) {
	$(A).click(function() {
		$(A).css("color", "#0099ff");
		$(this).css("color", "red");
		$('html, body').animate({
			scrollTop: $($.attr(this, 'href')).offset().top - 55
		}, 500);
		return false
	})
}
$(TOC_FUN('.toc a,.to-com'));

// 文章喜欢功能
$(document).on('click', '[data-action="ding"]', function() {
    var $this = $(this);
    var articleId = $this.data('id');
    var $loveCount = $this.find('.love-count');
    
    $.ajax({
        type: 'POST',
        url: '/qdc100/love/',
        data: {
            'um_id': articleId,
            'csrfmiddlewaretoken': getCookie('csrftoken')
        },
        dataType: 'text',
        success: function(response) {
            if (response !== 'error') {
                $loveCount.text(response);
                $this.find('i').removeClass('fa-heart-o').addClass('fa-heart');
            }
        },
        error: function() {
            console.error('点赞失败');
        }
    });
});

// 获取CSRF token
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
