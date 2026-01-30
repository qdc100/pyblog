# 生产环境部署指南

## 环境说明

### 生产环境
- **用途**: 群晖 NAS 部署
- **数据库**: MySQL 8.0
- **调试模式**: 关闭
- **配置文件**: `.env.production`
- **Docker Compose**: `docker-compose.synology.yml`
- **特点**: 使用 Gunicorn，性能优化

## 生产环境部署

### 1. 启动生产环境

```bash
# 进入项目目录
cd /home/qdc/Documents/pyblog

# 停止旧容器
docker-compose -f docker-compose.synology.yml down

# 启动生产环境
docker-compose -f docker-compose.synology.yml up -d --build

# 查看日志
docker-compose -f docker-compose.synology.yml logs -f
```

### 2. 访问生产环境

- **地址**: http://192.168.1.99:8000
- **管理后台**: http://192.168.1.99:8000/admin/
- **管理员账号**: admin / Admin@123456

### 3. 生产环境特性

- ✅ 使用 MySQL 数据库
- ✅ DEBUG 模式关闭，安全性能更好
- ✅ 使用 Gunicorn + 多进程
- ✅ 适合正式部署

## 代码同步工作流

### Git 版本控制（推荐）

```bash
# 1. 完成功能开发
git add .
git commit -m "feat: 添加新功能"
git push origin master

# 2. 在生产环境拉取最新代码
cd /path/to/production
git pull origin master

# 3. 重新部署生产环境
docker-compose -f docker-compose.synology.yml down
docker-compose -f docker-compose.synology.yml up -d --build
```

### 文件同步

```bash
# 如果在不同机器，使用 rsync 同步
rsync -avz --exclude='.git' \
  --exclude='venv' \
  --exclude='data' \
  --exclude='staticfiles' \
  --exclude='media' \
  --exclude='whoosh_index' \
  --exclude='__pycache__' \
  /home/qdc/Documents/pyBlog/ user@192.168.1.99:/path/to/pyblog/
```

## 常用命令

### 生产环境

```bash
# 启动
docker-compose -f docker-compose.synology.yml up -d

# 停止
docker-compose -f docker-compose.synology.yml down

# 查看日志
docker-compose -f docker-compose.synology.yml logs -f

# 进入 web 容器
docker exec -it pyblog_web bash

# 进入数据库容器
docker exec -it pyblog_db mysql -uroot -pRootPassword123!

# 查看容器状态
docker-compose -f docker-compose.synology.yml ps
```

## 数据库迁移

### 导出数据

```bash
# 在生产环境导出数据
docker exec -it pyblog_web python manage.py dumpdata > backup.json
```

### 导入数据

```bash
# 在生产环境导入数据
docker exec -i pyblog_web python manage.py loaddata < backup.json
```

## 注意事项

1. **敏感信息**: `.env.production` 包含敏感信息，不要提交到 Git
2. **数据备份**: 定期备份生产环境数据库
3. **代码同步**: 使用 Git 进行版本控制，确保代码一致性
4. **测试**: 充分测试后再部署到生产环境

## 故障排查

### 容器无法启动

```bash
# 查看容器日志
docker logs pyblog_web

# 检查配置文件
cat .env.production
```

### 数据库连接失败

```bash
# 检查数据库容器状态
docker ps | grep pyblog_db

# 测试数据库连接
docker exec -it pyblog_web python manage.py dbshell
```

### 静态文件不显示

```bash
# 重新收集静态文件
docker exec -it pyblog_web python manage.py collectstatic --noinput
```