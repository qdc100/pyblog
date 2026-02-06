# 博客名称更改说明

本文档说明如何将博客名称从 "zxnas的博客" 改为自定义名称（例如"张三的博客"）。

## 需要改动的文件清单

### 1. 配置文件（1个）

#### `blog/settings.py`
- **第 212 行**：`SITE_DESCRIPTION = "zxnas的个人网站，记录生活的瞬间，分享学习的心得，感悟生活。"`
  - 改为：`SITE_DESCRIPTION = "你的描述"`
- **第 214 行**：`SITE_KEYWORDS = "zxnas,网络,IT,技术,博客"`
  - 改为：`SITE_KEYWORDS = "你的名字,网络,IT,技术,博客"`

### 2. Python 代码文件（4个）

#### `apps/qdc100/views.py`
- **第 2 行**：`__author__ = 'zxnas'`
  - 改为：`__author__ = '你的名字'`

#### `apps/qdc100/templatetags/blog_tags.py`
- **第 2 行**：`__author__ = 'zxnas'`
  - 改为：`__author__ = '你的名字'`

#### `apps/qdc100/templatetags/__init__.py`
- **第 2 行**：`__author__ = 'zxnas'`
  - 改为：`__author__ = '你的名字'`

#### `apps/qdc100/urls.py`
- **第 2 行**：`__author__ = 'zxnas'`
  - 改为：`__author__ = '你的名字'`

### 3. 模板文件（8个）

#### `templates/index.html`
- **第 4 行**：`{% block title %}品味 | zxnas的个人博客{% endblock title %}`
  - 改为：`{% block title %}品味 | 你的名字的个人博客{% endblock title %}`
- **第 10 行**：`<meta name="description" content="zxnas的个人博客，记录生活的瞬间，分享学习的心得，感悟生活，留住感动，静静寻觅生活的美好"/>`
  - 改为：`<meta name="description" content="你的名字的个人博客，记录生活的瞬间，分享学习的心得，感悟生活，留住感动，静静寻觅生活的美好"/>`
- **第 16 行**：`<meta name="keywords" content="zxnas,Python,Django,静觅,网络,IT,技术,博客,个人博客"/>`
  - 改为：`<meta name="keywords" content="你的名字,Python,Django,静觅,网络,IT,技术,博客,个人博客"/>`

#### `templates/base.html`
- **第 84 行**：`<meta name="keywords" content="zxnas,品味,Python,Django,HTML,JS,教程">`
  - 改为：`<meta name="keywords" content="你的名字,品味,Python,Django,HTML,JS,教程">`
- **第 85 行**：`<meta name="description" content="zxnas的个人主页">`
  - 改为：`<meta name="description" content="你的名字的个人主页">`
- **第 105 行**：`<span class="yusi-bloger">zxnas的个人博客</span>`
  - 改为：`<span class="yusi-bloger">你的名字的个人博客</span>`
- **第 214 行**：`<a href="/" title="品味">zxnas</a> 版权所有 © 2018丨2026改版，使用iFlow完成丨`
  - 改为：`<a href="/" title="品味">你的名字</a> 版权所有 © 2018丨2026改版，使用iFlow完成丨`

#### `templates/article.html`
- **第 49 行**：`<a href="/" class="muted">zxnas</a> &raquo;`
  - 改为：`<a href="/" class="muted">你的名字</a> &raquo;`

#### `templates/search/search.html`
- **第 19 行**：`<meta name="keywords" content="zxnas,{{ query }},全文搜索,django-haystack"/>`
  - 改为：`<meta name="keywords" content="你的名字,{{ query }},全文搜索,django-haystack"/>`

#### `templates/account/base.html`
- **第 34 行**：`zxnas.&nbsp;Powered&nbsp;by&nbsp;Django.`
  - 改为：`你的名字.&nbsp;Powered&nbsp;by&nbsp;Django.`

#### `templates/nasweb.html`
- **第 22-27 行**：包含多个 `www.zxnas.com` 的链接
  - 如果你的域名不是 `www.zxnas.com`，需要改为你的域名
  - 或者如果你不需要 NAS 相关功能，可以删除或修改这些链接
- **第 41 行**：`请获得帐号，登录<a href="https://www.zxnas.com:9011/video" target="_blank">DS video</a>观赏。`
  - 如果不需要，可以删除或修改

#### `templates/hub.html`
- **第 42 行和第 56 行**：包含 `www.zxnas.com` 的链接
  - 如果你的域名不是 `www.zxnas.com`，需要改为你的域名
  - 或者如果不需要，可以删除或修改

### 4. 部署文档（1个，可选）

#### `SYNOLOGY_DEPLOY.md`
- **第 37 行**：`ALLOWED_HOSTS=192.168.1.99,192.168.1.99:8000,www.zxnas.com,www.zxnas.com:8000`
  - 如果部署到其他域名，需要改为你的域名
- **第 50、104、199-200 行**：多处提到 `www.zxnas.com`
  - 如果部署到其他域名，需要改为你的域名

### 5. 数据库迁移文件（可选，不推荐修改）

以下文件包含默认值，但**不建议直接修改**：
- `apps/qdc100/migrations/0001_initial.py`
- `apps/qdc100/migrations/0005_rename_storm_artic_create__9afd33_idx_qdc_article_create__871330_idx_and_more.py`
- `apps/qdc100/migrations/0006_imageupload_and_more.py`
- `apps/qdc100/migrations/0007_alter_bigcategory_options_bigcategory_order_and_more.py`

**为什么不建议修改迁移文件：**
- 迁移文件是数据库历史记录，修改可能导致数据库不一致
- 如果数据库已经创建，这些默认值已经写入数据库

**如果需要修改数据库中的默认值，请执行：**
```bash
# 进入 Django shell
python manage.py shell

# 执行以下 Python 代码来更新数据库
from apps.qdc100.models import BigCategory, Category, Tag, Keyword

# 更新 BigCategory
for big_cat in BigCategory.objects.all():
    big_cat.description = "你的描述"
    big_cat.save()

# 更新 Category
for cat in Category.objects.all():
    cat.description = "你的描述"
    cat.save()

# 更新 Tag
for tag in Tag.objects.all():
    tag.description = "你的描述"
    tag.save()

# 更新 Keyword
for kw in Keyword.objects.all():
    kw.description = "你的描述"
    kw.save()
```

## 快速替换脚本

如果你想批量替换文件中的 "zxnas"，可以使用以下命令（Linux/Mac）：

```bash
# 备份项目
cp -r /home/qdc/Documents/pyblog /home/qdc/Documents/pyblog_backup

# 批量替换（不包括数据库迁移文件）
find /home/qdc/Documents/pyblog -type f \( -name "*.py" -o -name "*.html" -o -name "*.md" \) \
  ! -path "*/migrations/*" \
  ! -path "*/__pycache__/*" \
  ! -path "*/venv/*" \
  ! -path "*/.git/*" \
  -exec sed -i 's/zxnas/你的名字/g' {} \;

# 只替换域名相关的（如果需要）
find /home/qdc/Documents/pyblog -type f \( -name "*.py" -o -name "*.html" -o -name "*.md" \) \
  ! -path "*/migrations/*" \
  ! -path "*/__pycache__/*" \
  ! -path "*/venv/*" \
  ! -path "*/.git/*" \
  -exec sed -i 's/www\.zxnas\.com/你的域名/g' {} \;
```

## 注意事项

1. **备份重要**：在修改之前，请务必备份整个项目
2. **数据库迁移文件**：不要直接修改迁移文件，这可能导致数据库问题
3. **域名相关**：如果你的部署域名不同，需要同时修改域名相关的配置
4. **测试**：修改完成后，请测试所有页面是否正常显示
5. **SEO**：修改网站名称后，建议更新搜索引擎的站点信息

## 修改后的检查清单

- [ ] 配置文件中的描述和关键词已更新
- [ ] 所有 Python 文件中的 `__author__` 已更新
- [ ] 所有模板文件中的博客名称已更新
- [ ] 版权信息已更新
- [ ] 如果需要，域名相关配置已更新
- [ ] 数据库中的默认值已更新（可选）
- [ ] 测试首页、文章页、搜索页等主要页面
- [ ] 检查页面源代码中的 meta 标签是否正确

## 完成后

修改完成后，建议：
1. 重启 Django 服务器
2. 清除浏览器缓存
3. 检查所有页面的显示是否正确
4. 检查页面源代码中的 meta 标签
5. 如果部署到生产环境，记得更新部署配置