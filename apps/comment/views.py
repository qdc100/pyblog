from apps.qdc100.models import Article
from .models import ArticleComment, CommentUser, AboutComment, MessageComment
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from django.utils.html import escape
import re

# 获取用户模型
user_model = settings.AUTH_USER_MODEL


# 确定评论是否重复
def is_duplicate_comment(new_content, comment_post_id, author_user):
    if comment_post_id == 'about':
        res = AboutComment.objects.filter(content=new_content, author=author_user)
    elif comment_post_id == 'message':
        res = MessageComment.objects.filter(content=new_content, author=author_user)
    else:
        res = ArticleComment.objects.filter(content=new_content, author=author_user, belong_id=comment_post_id)
    if res:
        return False
    else:
        return True


# @login_required
@csrf_protect
@require_POST
def add_comment_view(request):

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = request.POST
        # 评论内容哦你
        new_content = data.get('w', '').strip()
        # 评论对象，指的是页面留言、文章、等
        comment_post_id = data.get('comment_post_ID', '').strip()
        # 评论者
        author = data.get('author', '').strip()
        # 评论者邮箱
        email = data.get('email', '').strip()
        # 评论者网址
        url = data.get('url', '').strip()

        """
        验证信息格式
        """
        if not re.match(r'^[a-zA-Z0-9_.-]+@[a-zA-Z0-9-]+(\.[a-zA-Z0-9-]+)*\.[a-zA-Z0-9]{2,6}$', email):
            return JsonResponse({'error': '请输入有效的邮箱格式！'}, status=400)

        if not new_content:
            return JsonResponse({'error': '请写点什么吧！'}, status=400)

        if len(new_content) > 1000:
            return JsonResponse({'error': '评论内容不能超过1000字！'}, status=400)

        if not author or not email:
            return JsonResponse({'error': '请填写邮箱和昵称'}, status=400)

        if len(author) > 50:
            return JsonResponse({'error': '昵称不能超过50字！'}, status=400)

        # 存储评论者信息
        CommentUser.objects.get_or_create(nickname=author, email=email, address=url)
        # 评论对象，父级对象，就是评论的是谁
        comment_parent = data.get('comment_parent', '0').strip()
        # 获取用户信息
        author_user = CommentUser.objects.get(nickname=author, email=email, address=url)

        if not is_duplicate_comment(new_content, comment_post_id, author_user):
            return JsonResponse({'error': '请勿发表重复内容！'}, status=400)

        """
        存储评论信息
        """

        # 关于自己页面评论
        if comment_post_id == 'about':
            # 父级评论
            if comment_parent == '0':
                new_comment = AboutComment(author=author_user, content=new_content, parent=None, rep_to=None)
            # 评论他人评论
            else:
                parent = AboutComment.objects.get(id=comment_parent)
                new_comment = AboutComment(author=author_user, content=new_content, parent=parent, rep_to=None)
            new_comment.save()
        # 给我留言页面评论
        elif comment_post_id == 'message':
            if comment_parent == '0':
                new_comment = MessageComment(MessageComment, author_user, new_content)
            else:
                parent = MessageComment.objects.get(id=comment_parent)
                new_comment = MessageComment(author=author_user, content=new_content, parent=parent, rep_to=None)
            new_comment.save()
        # 文章评论
        else:
            article = Article.objects.get(id=comment_post_id)
            if comment_parent == '0':
                new_comment = ArticleComment(
                    author=author_user, content=new_content,
                    belong=article, parent=None, rep_to=None)
            else:
                parent = ArticleComment.objects.get(id=comment_parent)
                new_comment = ArticleComment(
                    author=author_user, content=new_content,
                    belong=article, parent=parent, rep_to=None)
            new_comment.save()

        # 获取用什么，分登陆身份和游民身份
        request.session['nick'] = new_comment.author.nickname
        request.session['tid'] = new_comment.author.id # type: ignore

        # 生成评论HTML
        # 获取用户头像
        if hasattr(new_comment.author, 'avatar') and new_comment.author.avatar:
            avatar_url = new_comment.author.avatar.url
        else:
            avatar_url = '/media/avatar/default.png'

        # 根据用户是否有网址决定是否显示链接
        if new_comment.author.address and new_comment.author.address.strip():
            author_display = f'<a href="{new_comment.author.address}" rel="external nofollow" class="url">{escape(new_comment.author.nickname)}</a>'
        else:
            author_display = f'<span class="c-author">{escape(new_comment.author.nickname)}</span>'

        # 构建评论HTML
        comment_html = f'''<li class="comment odd alt depth-1 comment-new" id="comment-{new_comment.id}">
<div class="c-avatar"><img alt='' src='{avatar_url}' class='avatar avatar-54 photo' height='54' width='54' />
<div class="c-main" id="div-comment-{new_comment.id}">{new_comment.content_to_markdown()}
<div class="c-meta">{author_display}{new_comment.create_date.strftime('%Y-%m-%d %H:%M:%S')}
<a rel='nofollow' class='comment-reply-link' href='#respond' onclick='return addComment.moveForm( "div-comment-{new_comment.id}", "{new_comment.id}", "respond", "{comment_post_id}" )' aria-label='回复给{escape(new_comment.author.nickname)}'>回复</a></div></div></div></li>'''
        
        # 返回JSON格式数据，包含完整的评论HTML
        return JsonResponse({
            'success': True,
            'content': escape(new_content),
            'author': escape(author),
            'comment_id': new_comment.id, # type: ignore
            'html': comment_html  # 添加完整的评论HTML
        })

    return JsonResponse({'error': '参数错误'}, status=400)
