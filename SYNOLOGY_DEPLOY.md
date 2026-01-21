# 群晖 Docker 部署指南

## 快速部署步骤

### 1. 准备文件

将以下文件和文件夹上传到群晖的共享文件夹（例如 `/volume1/docker/pyblog`）：

```
/volume1/docker/pyblog/
├── docker-compose.synology.yml    # 群晖专用的 compose 文件
├── Dockerfile
├── docker-entrypoint.sh
├── requirements-docker.txt
├── requirements.txt
├── .env.production               # 环境配置文件
├── apps/                         # 应用目录
├── blog/                         # Django 配置目录
├── templates/                    # 模板目录
├── static/                       # 静态文件目录
├── manage.py
└── ...
```

### 2. 配置环境变量

编辑 `.env.production` 文件，确保配置正确：

```bash
# 安全密钥
SECRET_KEY=your-secret-key-here

# 调试模式（生产环境必须设置为 False）
DEBUG=False

# 允许的主机（重要：设置为群晖的实际 IP 或域名）
ALLOWED_HOSTS=192.168.1.99,192.168.1.99:8000,www.picoyun.com,www.picoyun.com:8000

# 数据库配置
DB_HOST=db
DB_PORT=3306
DB_USER=blog_user
DB_PASSWORD=StrongPassword123!
DB_NAME=blog
DB_ROOT_PASSWORD=RootPassword123!
```

**重要提示**：
- 本配置使用群晖 IP：192.168.1.99
- 本配置使用域名：www.picoyun.com
- 如需修改，请更新 `ALLOWED_HOSTS` 中的 IP 地址和域名

### 3. 启用群晖 SSH（可选但推荐）

1. 登录群晖 DSM
2. 打开 **控制面板** → **终端机和 SNMP**
3. 勾选 **启用 SSH 服务**
4. 点击 **应用**

### 4. 通过 SSH 连接群晖

```bash
ssh your-username@192.168.1.99
# 例如: ssh admin@192.168.1.99
```

### 5. 进入项目目录

```bash
cd /volume1/docker/pyblog
```

### 6. 启动服务

```bash
# 使用群晖专用的 compose 文件启动
docker-compose -f docker-compose.synology.yml up -d

# 或者先构建镜像
docker-compose -f docker-compose.synology.yml build
docker-compose -f docker-compose.synology.yml up -d
```

### 7. 查看运行状态

```bash
# 查看容器状态
docker-compose -f docker-compose.synology.yml ps

# 查看日志
docker-compose -f docker-compose.synology.yml logs -f

# 查看 Web 服务日志
docker-compose -f docker-compose.synology.yml logs -f web

# 查看 MySQL 日志
docker-compose -f docker-compose.synology.yml logs -f db
```

### 8. 访问博客

在浏览器中访问：
- `http://192.168.1.99:8000`（通过群晖 IP 访问）
- `http://www.picoyun.com:8000`（通过域名访问，需要配置 DNS）

## 数据持久化说明

本配置使用本地目录挂载方式，数据直接存储在群晖的共享文件夹中：

- MySQL 数据：`./data/mysql`
- 静态文件：`./staticfiles`
- 媒体文件：`./media`
- 搜索索引：`./whoosh_index`

这些数据会持久化保存，即使容器删除也不会丢失。

## 常用管理命令

```bash
# 停止服务
docker-compose -f docker-compose.synology.yml down

# 重启服务
docker-compose -f docker-compose.synology.yml restart

# 停止并删除容器（保留数据）
docker-compose -f docker-compose.synology.yml down

# 停止并删除容器和数据（谨慎使用）
docker-compose -f docker-compose.synology.yml down -v

# 进入 Web 容器执行命令
docker-compose -f docker-compose.synology.yml exec web bash

# 执行数据库迁移
docker-compose -f docker-compose.synology.yml exec web python manage.py migrate

# 收集静态文件
docker-compose -f docker-compose.synology.yml exec web python manage.py collectstatic

# 创建超级用户
docker-compose -f docker-compose.synology.yml exec web python manage.py createsuperuser
```

## 使用群晖 Docker 套件（图形界面）部署

如果不使用 SSH，可以通过群晖的 Docker 套件进行部署：

### 方法 1：导入 docker-compose 文件

1. 打开 **Docker** 套件
2. 点击 **项目** → **新增**
3. 选择 **从 docker-compose 创建**
4. 上传 `docker-compose.synology.yml` 文件
5. 点击 **下一步** → **完成**

### 方法 2：手动创建容器

#### 创建 MySQL 容器

1. 点击 **注册表**
2. 搜索镜像：`swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/mysql:8.0`
3. 下载镜像后点击 **映像** → **启动**
4. 配置：
   - **容器名称**：`pyblog_db`
   - **端口映射**：本地端口 `3306` → 容器端口 `3306`
   - **卷**：添加 `/volume1/docker/pyblog/data/mysql` → `/var/lib/mysql`
   - **环境**：
     - `MYSQL_ROOT_PASSWORD` = `RootPassword123!`
     - `MYSQL_DATABASE` = `blog`
     - `MYSQL_USER` = `blog_user`
     - `MYSQL_PASSWORD` = `StrongPassword123!`
     - `TZ` = `Asia/Shanghai`

#### 创建 Web 容器

1. 需要先构建镜像或上传预构建的镜像
2. 如果在群晖上构建镜像：
   - 将所有项目文件上传到群晖
   - 进入项目目录执行：`docker build -t pyblog-web:latest .`
3. 配置：
   - **容器名称**：`pyblog_web`
   - **端口映射**：本地端口 `8000` → 容器端口 `8000`
   - **卷**：
     - `/volume1/docker/pyblog/staticfiles` → `/app/staticfiles`
     - `/volume1/docker/pyblog/media` → `/app/media`
     - `/volume1/docker/pyblog/whoosh_index` → `/app/whoosh_index`
   - **环境**：参考 `.env.production` 文件中的配置

## 访问配置

### 通过群晖 IP 访问

直接在浏览器中访问：
- `http://192.168.1.99:8000`

### 通过域名访问

如果配置了 DNS 解析，将 `www.picoyun.com` 指向 `192.168.1.99`，则可以通过以下方式访问：
- `http://www.picoyun.com:8000`

**注意**：本部署方案不包含 nginx 配置，直接通过 Gunicorn 服务访问。如需使用 80/443 端口，请配置路由器端口转发或使用群晖的反向代理功能。

## 备份建议

定期备份以下目录：

```bash
# 备份数据库
docker-compose -f docker-compose.synology.yml exec db mysqldump -u root -p blog > backup.sql

# 备份重要目录
tar -czf pyblog-backup-$(date +%Y%m%d).tar.gz \
  data/mysql \
  media \
  staticfiles \
  whoosh_index \
  .env.production
```

## 故障排查

### 容器无法启动

```bash
# 查看详细日志
docker-compose -f docker-compose.synology.yml logs web
docker-compose -f docker-compose.synology.yml logs db
```

### 数据库连接失败

1. 检查 MySQL 容器是否正常运行
2. 检查 `.env.production` 中的数据库配置
3. 确认 `DB_HOST=db`（服务名称）

### 静态文件 404

```bash
# 重新收集静态文件
docker-compose -f docker-compose.synology.yml exec web python manage.py collectstatic --noinput --clear
```

### 权限问题

```bash
# 修复文件权限
docker-compose -f docker-compose.synology.yml exec web chown -R nobody:nogroup /app/staticfiles
docker-compose -f docker-compose.synology.yml exec web chown -R nobody:nogroup /app/media
```

## 性能优化建议

1. **使用 SSD**：将 Docker 和数据目录放在 SSD 上
2. **增加内存**：Django 和 MySQL 都比较消耗内存，建议至少 4GB
3. **调整 MySQL 配置**：根据群晖硬件调整 `innodb_buffer_pool_size`
4. **启用缓存**：考虑添加 Redis 缓存层

## 更新部署

```bash
# 拉取最新代码
git pull

# 重新构建镜像
docker-compose -f docker-compose.synology.yml build

# 重启服务
docker-compose -f docker-compose.synology.yml up -d

# 执行数据库迁移
docker-compose -f docker-compose.synology.yml exec web python manage.py migrate

# 收集静态文件
docker-compose -f docker-compose.synology.yml exec web python manage.py collectstatic
```

## 安全建议

1. 修改默认密码
2. 使用强密码
3. 启用 HTTPS
4. 定期更新镜像
5. 限制容器权限
6. 定期备份数据

## 获取帮助

如果遇到问题：

1. 查看容器日志
2. 检查配置文件
3. 确认网络连接
4. 查看系统资源使用情况

---

祝部署顺利！🎉