#!/bin/bash

echo "Starting Django application..."

# 等待数据库就绪
echo "Waiting for database to be ready..."
python << END
import pymysql
import time
import os

host = os.environ.get('DB_HOST', 'db')
port = int(os.environ.get('DB_PORT', '3306'))
user = 'root'
password = os.environ.get('MYSQL_ROOT_PASSWORD', '')

max_retries = 30
retry_interval = 2

for i in range(max_retries):
    try:
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            connect_timeout=5
        )
        connection.close()
        print("Database is ready!")
        exit(0)
    except Exception as e:
        print(f"Database is unavailable - sleeping (attempt {i+1}/{max_retries})")
        time.sleep(retry_interval)

print("Failed to connect to database after maximum retries")
exit(1)
END

if [ $? -ne 0 ]; then
    echo "Database connection failed!"
    exit 1
fi

# 运行数据库迁移
echo "Running database migrations..."
python manage.py migrate --noinput

# 收集静态文件
echo "Collecting static files..."
python manage.py collectstatic --noinput

# 自动创建超级用户（如果环境变量已设置）
if [ -n "$ADMIN_USERNAME" ] && [ -n "$ADMIN_PASSWORD" ]; then
    echo "Creating superuser..."
    python << END
import os
import django

# 设置 Django settings 模块
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blog.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()
username = os.environ.get('ADMIN_USERNAME')
password = os.environ.get('ADMIN_PASSWORD')
email = os.environ.get('ADMIN_EMAIL', 'admin@example.com')

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username=username, email=email, password=password)
    print(f"Superuser '{username}' created successfully!")
else:
    print(f"Superuser '{username}' already exists, skipping creation.")
END
fi

# 不在启动时重建索引（避免文件锁定问题）
# 索引将在容器启动后延迟重建
echo "Search index will be rebuilt in the background after startup..."

# 启动索引重建的后台进程
python manage.py rebuild_index --noinput > /tmp/index_rebuild.log 2>&1 &

echo "Starting Gunicorn server..."
exec gunicorn blog.wsgi:application --bind 0.0.0.0:8000 --workers 3 --timeout 120 --access-logfile - --error-logfile -