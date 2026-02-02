from django.contrib import admin
from django.utils.safestring import mark_safe
from django import forms
from .models import Article, Tag, Category, Carousel, Keyword, FriendLink, BigCategory, Activate, ImageUpload


# 自定义管理站点的名称和URL标题
admin.site.site_header = '网站管理'
admin.site.site_title = '博客后台管理'


# 按照顺序注册模型：公告-图片轮播-友情链接-图片上传-大分类-分类-文章-关键词-标签

# 1. 公告
@admin.register(Activate)
class ActivateAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'is_active', 'add_date')
    list_filter = ('is_active',)
    date_hierarchy = 'add_date'


# 2. 图片轮播
@admin.register(Carousel)
class CarouselAdmin(admin.ModelAdmin):
    list_display = ('number', 'title', 'content', 'img_url', 'url')


# 3. 友情链接
@admin.register(FriendLink)
class FriendLinkAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'link', 'create_date', 'is_active', 'is_show')
    date_hierarchy = 'create_date'
    list_filter = ('is_active', 'is_show')


# 4. 图片上传
@admin.register(ImageUpload)
class ImageUploadAdmin(admin.ModelAdmin):
    list_display = ('name', 'image', 'uploader', 'create_date')
    list_filter = ('create_date',)
    date_hierarchy = 'create_date'
    readonly_fields = ('create_date',)


# 5. 大分类
@admin.register(BigCategory)
class BigCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'id', 'slug')
    list_editable = ('order',)


# 6. 分类
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'id', 'slug')


# 自定义 Article 表单，用于层级分类显示
class ArticleAdminForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 获取所有大分类和分类
        big_categories = BigCategory.objects.all().order_by('order', 'id')
        categories = Category.objects.all().select_related('bigcategory').order_by('bigcategory__order', 'bigcategory__id', 'name')

        # 构建层级选择选项
        category_choices = [('', '---------')]

        # 按大分类组织子分类
        for big_cat in big_categories:
            # 获取该大分类下的所有子分类
            sub_categories = [cat for cat in categories if cat.bigcategory_id == big_cat.id]

            if sub_categories:
                # 添加大分类标签（不可选，仅作为分组标题）
                category_choices.append((f'group_{big_cat.id}', f'【{big_cat.name}】'))

                # 添加该大分类下的所有子分类
                for cat in sub_categories:
                    category_choices.append((str(cat.id), f'  └ {cat.name}'))
            else:
                # 如果大分类下没有子分类，不显示该大分类
                continue

        # 将 category 字段替换为 ChoiceField，避免 ForeignKey 的自动验证
        category_field = self.fields['category']
        self.fields['category'] = forms.ChoiceField(
            choices=category_choices,
            required=True,
            label=category_field.label,
            help_text='请选择具体的分类（必须选择子分类，不能选择分组标题）',
            widget=category_field.widget
        )

    class Meta:
        model = Article
        fields = '__all__'

    def clean_category(self):
        """处理分类选择，只允许选择具体的子分类"""
        category_value = self.cleaned_data.get('category')
        if not category_value:
            return None

        # 检查是否选择了分组标题（格式为 group_<id>）
        if isinstance(category_value, str) and category_value.startswith('group_'):
            raise forms.ValidationError('请选择具体的分类，不能选择分组标题')

        # 返回具体的 Category 对象
        try:
            return Category.objects.get(id=int(category_value))
        except (ValueError, Category.DoesNotExist):
            raise forms.ValidationError('请选择一个有效的分类')


# 7. 文章
@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    form = ArticleAdminForm  # 使用自定义表单

    # 这个的作用是给出一个筛选机制，一般按照时间比较好
    date_hierarchy = 'create_date'

    exclude = ('views',)

    # 在查看修改的时候显示的属性，第一个字段带有<a>标签，所以最好放标题
    list_display = ('id', 'title', 'slug', 'author', 'create_date', 'update_date')

    # 设置需要添加<a>标签的字段
    list_display_links = ('title',)

    # 激活过滤器，这个很有用
    list_filter = ('create_date', 'category')

    # 搜索字段 - 使用精确搜索和不区分大小写
    search_fields = ('=title', '^title', 'title', '=summary', '^summary', 'summary', '=body', '^body', 'body')

    list_per_page = 50  # 控制每页显示的对象数量，默认是100

    filter_horizontal = ('tags', 'keywords')  # 给多选增加一个左右添加的框

    # 限制用户权限，只能看到自己编辑的文章
    def get_queryset(self, request):
        qs = super(ArticleAdmin, self).get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(author=request.user)

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        return form

    # 使用 fieldsets 重新组织字段布局
    fieldsets = (
        ('基本信息', {
            'fields': ('title', 'slug', 'category', 'author', 'img_link', 'summary'),
            'classes': ('wide',),
        }),
        ('文章内容', {
            'fields': ('image_upload_section', 'body'),
            'classes': ('wide',),
        }),
        ('分类和标签', {
            'fields': ('tags', 'keywords'),
            'classes': ('collapse',),
        }),
    )

    # 添加自定义的图片上传部分
    def image_upload_section(self, obj):
        from django.utils.safestring import mark_safe
        return mark_safe('''
            <div id="image-upload-wrapper" style="display: flex; align-items: center; gap: 8px;">
                <button type="button" id="image-upload-btn" class="button" style="padding: 6px 15px;">图片上传</button>
                <input type="file" id="image-upload-input" accept="image/*" style="display: none;">
                <div id="upload-status" style="display: none;"></div>
            </div>
        ''')
    image_upload_section.short_description = mark_safe('图片上传<br>(编辑内容时)')

    # 设置只读字段
    readonly_fields = ('image_upload_section',)

    class Media:
        js = ('js/admin-image-upload.js',)
        css = {
            'all': ('css/admin-custom.css',)
        }


# 8. 关键词
@admin.register(Keyword)
class KeywordAdmin(admin.ModelAdmin):
    list_display = ('name', 'id')


# 9. 标签
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'id', 'slug')
