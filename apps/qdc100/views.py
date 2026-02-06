# ---------------------------
__author__ = 'zxnas'
__date__ = '2026/1/10 08:20'
# ---------------------------
import json
import markdown
import os
import time
from django.views import generic

# 导入自定义 Markdown 扩展
from .markdown_extensions import ImageWidthExtension
from django.conf import settings
from django.utils.text import slugify
from django.shortcuts import render
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404, get_list_or_404
from .models import Article, BigCategory, Category, Tag, ImageUpload
from markdown.extensions.toc import TocExtension  # 锚点的拓展
from haystack.generic_views import SearchView  # 导入搜索视图
from haystack.query import SearchQuerySet


# Create your views here.
class IndexView(generic.ListView):
    """
        首页视图,继承自ListVIew，用于展示从数据库中获取的文章列表
    """
    # 获取数据库中的文章列表
    model = Article
    # template_name属性用于指定使用哪个模板进行渲染

    # context_object_name属性用于给上下文变量取名（在模板中使用该名字）
    context_object_name = 'articles'

    paginate_by = getattr(settings, 'BASE_PAGE_BY', 10)
    paginate_orphans = getattr(settings, 'BASE_ORPHANS', 0)

    def get_queryset(self):
        # 重写通用视图的 get_queryset 函数，获取定制数据
        queryset = super(IndexView, self).get_queryset()

        # 日期归档
        year = self.kwargs.get('year', 0)
        month = self.kwargs.get('month', 0)

        # 标签
        tag = self.kwargs.get('tag', 0)

        # 导航条
        self.big_slug = self.kwargs.get('bigslug', '')

        # 文章分类
        slug = self.kwargs.get('slug', None)

        if slug is not None and slug != '':
            # 如果指定了分类 slug，优先使用分类的筛选
            slu = get_object_or_404(Category, slug=slug)
            # 更新 big_slug 为分类所属的大分类，确保一致性
            self.big_slug = slu.bigcategory.slug
            queryset = queryset.filter(category=slu)
        elif self.big_slug:
            # 如果只有大分类，按大分类筛选
            big = get_object_or_404(BigCategory, slug=self.big_slug)
            queryset = queryset.filter(category__bigcategory=big)

        if year and month:
            queryset = get_list_or_404(queryset, create_date__year=year, create_date__month=month)

        if tag:
            tags = get_object_or_404(Tag, slug=tag)
            big_category = BigCategory.objects.filter(category__article__tags=tags)
            self.big_slug = big_category.first().slug  # type: ignore[assignment]
            queryset = queryset.filter(tags=tags) # type: ignore

        # 置顶文章优先显示，按is_pinned降序、update_date降序排序
        queryset = queryset.order_by('-is_pinned', '-update_date')

        return queryset

    def get_context_data(self, **kwargs):
        """
        在视图函数中将模板变量传递给模板是通过给 render 函数的 context 参数传递一个字典实现的，
        例如 render(request, 'blog/index.html', context={'post_list': post_list})，
        这里传递了一个 {'post_list': post_list} 字典给模板。
        在类视图中，这个需要传递的模板变量字典是通过 get_context_data 获得的，
        所以我们复写该方法，以便我们能够自己再插入一些我们自定义的模板变量进去。
        """

        # 首先获得父类生成的传递给模板的字典。
        context = super(IndexView, self).get_context_data(**kwargs)

        # 父类生成的字典中已有 paginator、page_obj、is_paginated 这三个模板变量，
        # paginator 是 Paginator 的一个实例，
        # page_obj 是 Page 的一个实例，
        # is_paginated 是一个布尔变量，用于指示是否已分页。
        # 例如如果规定每页 10 个数据，而本身只有 5 个数据，其实就用不着分页，此时 is_paginated=False。
        # 关于什么是 Paginator，Page 类在 Django Pagination 简单分页。
        # 由于 context 是一个字典，所以调用 get 方法从中取出某个键对应的值。

        paginator = context.get('paginator')
        page = context.get('page_obj')
        is_paginated = context.get('is_paginated')

        # 调用自己写的 pagination_data 方法获得显示分页导航条需要的数据，见下方。
        pagination_data = self.pagination_data(paginator, page, is_paginated)

        # 将分页导航条的模板变量更新到 context 中，注意 pagination_data 方法返回的也是一个字典。
        context.update(pagination_data)

        # 修复：确保 articles 指向当前页的 Page 对象，而不是 QuerySet
        # 这样 articles|length 才能正确显示当前页的文章数量
        if is_paginated:
            context['articles'] = page

        context['category'] = self.big_slug
        return context

    def pagination_data(self, paginator, page, is_paginated):
        if not is_paginated:
            # 如果没有分页，则无需显示分页导航条，不用任何分页导航条的数据，因此返回一个空的字典
            return {}

        # 当前页左边连续的页码号，初始值为空
        left = []

        # 当前页右边连续的页码号，初始值为空
        right = []

        # 标示第 1 页页码后是否需要显示省略号
        left_has_more = False

        # 标示最后一页页码前是否需要显示省略号
        right_has_more = False

        # 标示是否需要显示第 1 页的页码号。
        # 因为如果当前页左边的连续页码号中已经含有第 1 页的页码号，此时就无需再显示第 1 页的页码号，
        # 其它情况下第一页的页码是始终需要显示的。
        # 初始值为 False
        first = False

        # 标示是否需要显示最后一页的页码号。
        # 需要此指示变量的理由和上面相同。
        last = False

        # 获得用户当前请求的页码号
        page_number = page.number

        # 获得分页后的总页数
        total_pages = paginator.num_pages

        # 获得整个分页页码列表，比如分了四页，那么就是 [1, 2, 3, 4]
        page_range = paginator.page_range

        if page_number == 1:
            # 如果用户请求的是第一页的数据，那么当前页左边的不需要数据，因此 left=[]（已默认为空）。
            # 此时只要获取当前页右边的连续页码号，
            # 比如分页页码列表是 [1, 2, 3, 4]，那么获取的就是 right = [2, 3]。
            # 注意这里只获取了当前页码后连续两个页码，你可以更改这个数字以获取更多页码。
            right = page_range[page_number:page_number + 2]

            # 如果最右边的页码号比最后一页的页码号减去 1 还要小，
            # 说明最右边的页码号和最后一页的页码号之间还有其它页码，因此需要显示省略号，通过 right_has_more 来指示。
            if right and right[-1] < total_pages - 1:
                right_has_more = True

            # 如果最右边的页码号比最后一页的页码号小，说明当前页右边的连续页码号中不包含最后一页的页码
            # 所以需要显示最后一页的页码号，通过 last 来指示
            if not right or right[-1] < total_pages:
                last = True

        elif page_number == total_pages:
            # 如果用户请求的是最后一页的数据，那么当前页右边就不需要数据，因此 right=[]（已默认为空），
            # 此时只要获取当前页左边的连续页码号。
            # 比如分页页码列表是 [1, 2, 3, 4]，那么获取的就是 left = [2, 3]
            # 这里只获取了当前页码后连续两个页码，你可以更改这个数字以获取更多页码。
            left = page_range[(page_number - 3) if (page_number - 3) > 0 else 0:page_number - 1]

            # 如果最左边的页码号比第 2 页页码号还大，
            # 说明最左边的页码号和第 1 页的页码号之间还有其它页码，因此需要显示省略号，通过 left_has_more 来指示。
            if left[0] > 2:
                left_has_more = True

            # 如果最左边的页码号比第 1 页的页码号大，说明当前页左边的连续页码号中不包含第一页的页码，
            # 所以需要显示第一页的页码号，通过 first 来指示
            if left[0] > 1:
                first = True
        else:
                    # 用户请求的既不是最后一页，也不是第 1 页，则需要获取当前页左右两边的连续页码号，
                    # 这里只获取了当前页码前后连续两个页码，你可以更改这个数字以获取更多页码。
                    left = page_range[(page_number - 3) if (page_number - 3) > 0 else 0:page_number - 1]
        
                    right = page_range[page_number:page_number + 2]
        
                    # 是否需要显示最后一页和最后一页前的省略号
                    if right and right[-1] < total_pages - 1:
                        right_has_more = True
                    if not right or right[-1] < total_pages:
                        last = True
        
                    # 是否需要显示第 1 页和第 1 页后的省略号
                    if left and left[0] > 2:
                        left_has_more = True
                    if left and left[0] > 1:
                        first = True

        data = {
            'left': left,
            'right': right,
            'left_has_more': left_has_more,
            'right_has_more': right_has_more,
            'first': first,
            'last': last,
        }

        return data


class AuthorView(generic.ListView):
    """
        作者视图,用于显示某个作者的所有文章
    """
    model = Article
    template_name = 'content.html'
    context_object_name = 'articles'
    paginate_by = getattr(settings, 'BASE_PAGE_BY', 10)
    paginate_orphans = getattr(settings, 'BASE_ORPHANS', 0)

    def get_queryset(self):
        author_name = self.kwargs.get('author')
        return Article.objects.filter(author__username=author_name)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        author_name = self.kwargs.get('author')
        context['author_name'] = author_name
        return context


class DetailView(generic.DetailView):
    """
        Django有基于类的视图DetailView,用于显示一个对象的详情页，我们继承它
    """
    # 获取数据库中的文章列表
    model = Article
    # template_name属性用于指定使用哪个模板进行渲染
    template_name = 'article.html'
    # context_object_name属性用于给上下文变量取名（在模板中使用该名字）
    context_object_name = 'article'

    def get_object(self):
        obj: Article = super(DetailView, self).get_object()  # type: ignore[assignment]
        # 设置浏览量增加时间判断,同一篇文章两次浏览超过半小时才重新统计阅览量,作者浏览忽略
        u = self.request.user
        ses = self.request.session
        the_key = 'is_read_{}'.format(obj.id)  # type: ignore[attr-defined]
        is_read_time = ses.get(the_key)
        if u != obj.author:  # type: ignore[attr-defined]
            if not is_read_time:
                obj.update_views()  # type: ignore[attr-defined]
                ses[the_key] = time.time()
            else:
                now_time = time.time()
                t = now_time - is_read_time
                if t > 60 * 30:
                    obj.update_views()  # type: ignore[attr-defined]
                    ses[the_key] = time.time()
        md = markdown.Markdown(extensions=[
            'markdown.extensions.extra',
            'markdown.extensions.codehilite',
            'markdown.extensions.attr_list',
            ImageWidthExtension(),
            TocExtension(slugify=slugify),
        ])
        obj.body = md.convert(obj.body)  # type: ignore[attr-defined]
        obj.toc = md.toc  # type: ignore[attr-defined]
        return obj

    def get_context_data(self, **kwargs):
        context = super(DetailView, self).get_context_data(**kwargs)
        context['category'] = self.object.id  # 文章 ID，用于评论功能
        return context


def MessageView(request):
    return render(request, 'message.html', {'category': 'message'})


def DonateView(request):
    return render(request, 'donate.html', {'category': 'donate'})


def ExchangeView(request):
    return render(request, 'exchange.html', {'category': 'exchange'})


def ProjectView(request):
    return render(request, 'project.html', {'category': 'project'})


def QuestionView(request):
    return render(request, 'question.html', {'category': 'question'})


def AboutView(request):
    return render(request, 'about.html', {'category': 'about'})


def NaswebView(request):
    return render(request, 'nasweb.html', {'category': 'nasweb'})


def HubView(request):
    return render(request, 'hub.html', {'category': 'hub'})


@csrf_exempt
def LoveView(request):
    data_id = request.POST.get('um_id', '')
    if data_id:
        article = Article.objects.get(id=data_id)
        article.loves += 1  # type: ignore[attr-defined]
        article.save()
        return HttpResponse(article.loves)  # type: ignore[attr-defined]
    else:
        return HttpResponse('error', status=405)


# 重写搜索视图，可以增加一些额外的参数，且可以重新定义名称
class MySearchView(SearchView):
    # 返回搜索结果集
    context_object_name = 'search_list'
    # 设置分页
    paginate_by = getattr(settings, 'BASE_PAGE_BY', None)
    paginate_orphans = getattr(settings, 'BASE_ORPHANS', 0)
    # 搜索结果以浏览量排序
    queryset = SearchQuerySet().order_by('-views')


def page_not_found(request):
    return render(request, '404.html', status=404)


# 图片上传视图
def ImageUploadView(request):
    if not request.user.is_authenticated:
        return render(request, 'image_upload.html', {
            'error': '请先登录后再上传图片'
        })

    if request.method == 'POST':
        if request.FILES.get('image'):
            image = request.FILES['image']
            # 将文件名转换为小写，避免大小写问题
            original_name = image.name
            name_part, ext = os.path.splitext(original_name)
            image.name = f"{name_part.lower()}{ext.lower()}"

            name = request.POST.get('name', image.name)
            ImageUpload.objects.create(
                image=image,
                name=name,
                uploader=request.user
            )
            return render(request, 'image_upload.html', {
                'success': True,
                'image_url': ImageUpload.objects.last().image.url  # type: ignore[attr-defined]
            })
    return render(request, 'image_upload.html')


# AJAX 图片上传视图
def AjaxImageUploadView(request):
    if not request.user.is_authenticated:
        return HttpResponse(
            json.dumps({'success': False, 'error': '请先登录'}),
            content_type='application/json',
            status=401
        )

    if request.method == 'POST' and request.FILES.get('image'):
        image = request.FILES['image']

        # 验证文件类型
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
        name, ext = os.path.splitext(image.name.lower())
        if ext.lower() not in allowed_extensions:
            return HttpResponse(
                json.dumps({'success': False, 'error': f'不支持的文件格式：{ext}，仅支持 {", ".join(allowed_extensions)}'}),
                content_type='application/json',
                status=400
            )

        # 验证文件大小 (限制为 10MB)
        max_size = 10 * 1024 * 1024
        if image.size > max_size:
            return HttpResponse(
                json.dumps({'success': False, 'error': f'文件大小不能超过 10MB，当前大小：{image.size / (1024 * 1024):.2f}MB'}),
                content_type='application/json',
                status=400
            )

        # 将文件名转换为小写，避免大小写问题
        original_name = image.name
        image.name = f"{name}{ext}"

        name = request.POST.get('name', original_name)

        try:
            # 验证图片是否有效
            from PIL import Image
            from io import BytesIO

            # 读取并验证图片
            img = Image.open(image)
            img.verify()  # 验证图片文件是否有效

            # 重置文件指针，因为 verify() 会消耗文件内容
            image.seek(0)

            # 重新打开图片以获取更多信息
            img = Image.open(image)
            img_format = img.format
            img_mode = img.mode
            img_size = img.size

            # 如果是 CMYK 模式的 JPEG，转换为 RGB
            if img_format == 'JPEG' and img_mode == 'CMYK':
                image.seek(0)
                img = Image.open(image)
                img = img.convert('RGB')

                # 保存到 BytesIO
                buffer = BytesIO()
                img.save(buffer, format='JPEG', quality=95, icc_profile=None)
                buffer.seek(0)

                # 创建新的 SimpleUploadedFile
                from django.core.files.uploadedfile import SimpleUploadedFile
                image = SimpleUploadedFile(
                    name=image.name,
                    content=buffer.read(),
                    content_type='image/jpeg'
                )

            # 创建 ImageUpload 对象
            image_upload = ImageUpload.objects.create(
                image=image,
                name=name,
                uploader=request.user
            )

            return HttpResponse(
                json.dumps({
                    'success': True,
                    'image_url': image_upload.image.url,  # type: ignore[attr-defined]
                    'format': img_format,
                    'mode': img_mode,
                    'size': img_size
                }),
                content_type='application/json'
            )

        except Exception as e:
            return HttpResponse(
                json.dumps({
                    'success': False,
                    'error': f'图片处理失败：{str(e)}'
                }),
                content_type='application/json',
                status=400
            )

    return HttpResponse(
        json.dumps({'success': False, 'error': '上传失败：未找到图片文件'}),
        content_type='application/json',
        status=400
    )
