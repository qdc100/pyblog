# Django 博客部署步骤

## 已修复的问题

### 1. 数据库连接问题
- 修复了 `.env` 文件配置，确保 MySQL 环境变量正确加载

### 2. 文章详情页 500 错误
- 修复了文章导航模板，添加了条件判断避免访问 None 对象
- 修复了评论功能的 category 变量

### 3. URL 链接缺少末尾斜杠
- 修复了所有模板中的硬编码链接，使用 `get_absolute_url` 或 `url` 标签
- 修复的文件：index.html, content.html, archive.html, article.html, base_right.html, search/search.html

### 4. 评论模块头像显示问题
- 修复了游客评论框中的头像路径
- 修复了评论列表中的头像显示，使用用户的真实头像
- 修复的文件：comment_list.html, comment/templatetags/comment_tags.py

### 5. 搜索索引重建问题
- 修改了启动脚本，避免启动时重建索引导致文件锁定
- 创建了索引重建脚本：rebuild_search_index.sh, quick_rebuild_index.sh

### 6. 图片显示问题
- 修改了图片上传功能，自动将文件名转换为小写
- 修复的文件：apps/qdc100/views.py

## 需要在群晖 NAS 上执行的步骤

### 步骤 1：同步修改后的文件

将以下文件复制到群晖 NAS 的 `/volume3/docker/pyblog/` 目录：

#### 核心配置文件
- `.env`（环境变量配置）
- `docker-compose.synology.yml`（Docker Compose 配置）
- `docker-entrypoint.sh`（容器启动脚本）

#### 模板文件
- `templates/index.html`
- `templates/content.html`
- `templates/archive.html`
- `templates/article.html`
- `templates/base_right.html`
- `templates/search/search.html`
- `templates/comment_list.html`

#### Python 代码
- `apps/qdc100/views.py`
- `apps/qdc100/whoosh_cn_backend.py`
- `apps/comment/templatetags/comment_tags.py`

#### 辅助脚本
- `rebuild_search_index.sh`
- `quick_rebuild_index.sh`
- `convert_images_to_lowercase.sh`
- `diagnose_image_issue.sh`

### 步骤 2：转换现有图片文件名为小写

```bash
cd /volume3/docker/pyblog
bash convert_images_to_lowercase.sh
```

### 步骤 3：重新构建并启动容器

```bash
cd /volume3/docker/pyblog
docker-compose -f docker-compose.synology.yml down
docker-compose -f docker-compose.synology.yml up -d --build
```

### 步骤 4：等待容器启动完成

```bash
# 查看容器状态
docker-compose -f docker-compose.synology.yml ps

# 查看日志确认启动成功
docker-compose -f docker-compose.synology.yml logs --tail=50 web
```

### 步骤 5：重建搜索索引

```bash
cd /volume3/docker/pyblog
bash quick_rebuild_index.sh
```

### 步骤 6：验证功能

```bash
# 测试首页
curl http://192.168.1.99:8000/

# 测试文章详情页
curl http://192.168.1.99:8000/article/math0/

# 测试搜索功能
curl 'http://192.168.1.99:8000/search/?q=数学'

# 测试图片访问
curl -I http://192.168.1.99:8000/media/uploads/2026/01/27/math02.png
```

## 更新文章中的图片路径

由于文件名已转换为小写，需要更新文章内容中的图片路径：

### 方法 1：通过 Django Admin 更新

1. 访问 http://192.168.1.99:8000/admin/
2. 登录后进入 "文章" 管理
3. 编辑包含图片的文章
4. 将图片路径中的 `.PNG` 改为 `.png`

例如：
```markdown
# 修改前
![图片](/media/uploads/2026/01/27/math02.PNG "概念2")

# 修改后
![图片](/media/uploads/2026/01/27/math02.png "概念2")
```

### 方法 2：批量更新（通过数据库）

```bash
docker-compose -f docker-compose.synology.yml exec web python manage.py shell << 'EOF'
from apps.qdc100.models import Article
import re

articles = Article.objects.all()
for article in articles:
    # 替换 .PNG 为 .png
    article.body = re.sub(r'\.PNG"', '.png"', article.body)
    article.body = re.sub(r'\.PNG\)', '.png)', article.body)
    article.save(update_fields=['body'])
    print(f"已更新文章: {article.title}")

print("所有文章已更新")
EOF
```

## 常见问题处理

### 问题 1：容器无法启动

```bash
# 查看日志
docker-compose -f docker-compose.synology.yml logs web

# 检查数据库连接
docker-compose -f docker-compose.synology.yml exec web python manage.py check
```

### 问题 2：图片无法显示

```bash
# 运行诊断脚本
bash diagnose_image_issue.sh

# 检查文件权限
ls -lh media/uploads/2026/01/27/

# 测试直接访问
curl -I http://192.168.1.99:8000/media/uploads/2026/01/27/math02.png
```

### 问题 3：搜索功能不工作

```bash
# 重建搜索索引
bash quick_rebuild_index.sh

# 查看索引目录
ls -lh whoosh_index/
```

### 问题 4：静态文件未加载

```bash
# 重新收集静态文件
docker-compose -f docker-compose.synology.yml exec web python manage.py collectstatic --noinput

# 重启容器
docker-compose -f docker-compose.synology.yml restart web
```

## 日常维护

### 更新代码后重启

```bash
# 如果已配置源代码挂载
docker-compose -f docker-compose.synology.yml restart web

# 如果需要重新构建
docker-compose -f docker-compose.synology.yml up -d --build
```

### 备份数据

```bash
# 备份数据库
docker-compose -f docker-compose.synology.yml exec db mysqldump -u root -p'Q1@picoyun' blog > backup_$(date +%Y%m%d).sql

# 备份媒体文件
tar -czf media_backup_$(date +%Y%m%d).tar.gz media/
```

### 查看日志

```bash
# 查看最近的日志
docker-compose -f docker-compose.synology.yml logs --tail=100 web

# 实时查看日志
docker-compose -f docker-compose.synology.yml logs -f web
```

## 访问地址

- 首页: http://192.168.1.99:8000/
- 管理后台: http://192.168.1.99:8000/admin/
- 文章详情: http://192.168.1.99:8000/article/math0/
- 搜索页面: http://192.168.1.99:8000/search/

## 默认账号

- 用户名: admin
- 密码: AdminPasswd123!