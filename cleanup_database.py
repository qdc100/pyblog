"""
Database cleanup script for removing unused data including orphaned records,
duplicates, and test data.

Usage:
    python manage.py shell < cleanup_database.py
or
    python manage.py shell
    >>> exec(open('cleanup_database.py').read())
"""

import os
from datetime import datetime, timedelta
from django.db import models as django_models


def print_section(title):
    """打印分隔线和标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_result(action, count):
    """打印操作结果"""
    status = "✓" if count > 0 else "-"
    print(f"{status} {action}: {count} 条")


def cleanup_orphan_comments():
    """清理孤立的评论(没有关联文章的评论)"""
    print_section("1. 清理孤立的评论")

    from apps.comment.models import ArticleComment

    orphan_comments = ArticleComment.objects.filter(belong__isnull=True)
    count = orphan_comments.count()

    if count > 0:
        orphan_comments.delete()

    print_result("删除孤立评论", count)
    return count


def cleanup_orphan_comment_users():
    """清理没有关联评论的评论用户"""
    print_section("2. 清理孤立的评论用户")

    from apps.comment.models import CommentUser, ArticleComment, AboutComment, MessageComment

    # 找出所有没有被任何评论使用的用户ID
    used_user_ids = set()
    used_user_ids.update(ArticleComment.objects.values_list('author_id', flat=True))
    used_user_ids.update(AboutComment.objects.values_list('author_id', flat=True))
    used_user_ids.update(MessageComment.objects.values_list('author_id', flat=True))

    orphan_users = CommentUser.objects.exclude(id__in=used_user_ids)
    count = orphan_users.count()

    if count > 0:
        orphan_users.delete()

    print_result("删除未使用的评论用户", count)
    return count


def cleanup_duplicate_keywords():
    """清理重复的关键词"""
    print_section("3. 清理重复的关键词")

    from apps.qdc100.models import Keyword

    keywords = Keyword.objects.values('name').annotate(
        count=django_models.Count('id')
    ).filter(count__gt=1)

    total_deleted = 0

    for kw in keywords:
        duplicates = Keyword.objects.filter(name=kw['name']).order_by('id')[1:]
        count = duplicates.count()
        duplicates.delete()
        total_deleted += count
        print(f"  - 删除重复关键词 '{kw['name']}': {count} 条")

    print_result("删除重复关键词", total_deleted)
    return total_deleted


def cleanup_duplicate_tags():
    """清理重复的标签"""
    print_section("4. 清理重复的标签")

    from apps.qdc100.models import Tag

    tags = Tag.objects.values('name').annotate(
        count=django_models.Count('id')
    ).filter(count__gt=1)

    total_deleted = 0

    for tag in tags:
        duplicates = Tag.objects.filter(name=tag['name']).order_by('id')[1:]
        count = duplicates.count()
        # 删除前先解除文章与这些重复标签的关联
        for dup in duplicates:
            dup.article_set.clear()  # type: ignore[attr-defined]
        duplicates.delete()
        total_deleted += count
        print(f"  - 删除重复标签 '{tag['name']}': {count} 条")

    print_result("删除重复标签", total_deleted)
    return total_deleted


def cleanup_old_test_articles(days=30, min_views=0):
    """清理旧的测试文章

    Args:
        days: 天数,删除N天前的文章
        min_views: 最小浏览量,删除浏览量小于此值的文章
    """
    print_section(f"5. 清理旧的测试文章({days}天前且浏览量<{min_views})")

    from apps.qdc100.models import Article

    cutoff_date = datetime.now() - timedelta(days=days)
    test_articles = Article.objects.filter(
        create_date__lt=cutoff_date,
        views__lte=min_views
    )

    count = test_articles.count()

    if count > 0:
        print(f"\n将要删除的文章:")
        for article in test_articles[:5]:  # 只显示前5个
            print(f"  - {article.title} (创建于: {article.create_date.strftime('%Y-%m-%d')}, 浏览量: {article.views})")
        if count > 5:
            print(f"  ... 还有 {count - 5} 篇")

        test_articles.delete()

    print_result("删除测试文章", count)
    return count


def cleanup_old_images(days=365):
    """清理旧的上传图片

    Args:
        days: 天数,删除N天前的图片
    """
    print_section(f"6. 清理旧的上传图片({days}天前)")

    from apps.qdc100.models import ImageUpload

    cutoff_date = datetime.now() - timedelta(days=days)
    old_images = ImageUpload.objects.filter(create_date__lt=cutoff_date)

    count = old_images.count()
    files_deleted = 0

    for img in old_images:
        # 检查文件是否存在并删除
        if img.image and hasattr(img.image, 'path') and os.path.exists(img.image.path):
            try:
                os.remove(img.image.path)
                files_deleted += 1
            except Exception as e:
                print(f"  ! 删除文件失败 {img.image.path}: {e}")

    if count > 0:
        old_images.delete()

    print_result(f"删除图片记录", count)
    print_result(f"删除图片文件", files_deleted)
    return count


def cleanup_old_friend_links(days=365, inactive=True):
    """清理旧的友链

    Args:
        days: 天数,删除N天前的友链
        inactive: 是否只删除无效的友链
    """
    print_section(f"7. 清理旧的友链({days}天前)")

    from apps.qdc100.models import FriendLink

    cutoff_date = datetime.now() - timedelta(days=days)

    if inactive:
        # 只删除无效的旧友链
        old_links = FriendLink.objects.filter(
            create_date__lt=cutoff_date,
            is_active=False
        )
        desc = "无效的旧友链"
    else:
        # 删除所有旧友链
        old_links = FriendLink.objects.filter(create_date__lt=cutoff_date)
        desc = "旧友链"

    count = old_links.count()

    if count > 0:
        old_links.delete()

    print_result(f"删除{desc}", count)
    return count


def cleanup_old_dead_links(days=365):
    """清理旧的死链记录"""
    print_section(f"8. 清理旧的死链记录({days}天前)")

    from apps.qdc100.models import Silian

    cutoff_date = datetime.now() - timedelta(days=days)
    old_links = Silian.objects.filter(add_date__lt=cutoff_date)

    count = old_links.count()

    if count > 0:
        old_links.delete()

    print_result("删除旧死链记录", count)
    return count


def cleanup_expired_sessions():
    """清理过期的会话数据"""
    print_section("9. 清理过期的会话数据")

    from django.core.management import call_command

    try:
        call_command('clearsessions')
        print_result("清理过期会话", 1)
        return 1
    except Exception as e:
        print(f"! 清理会话失败: {e}")
        return 0


def vacuum_database():
    """优化数据库(仅SQLite)"""
    print_section("10. 优化数据库")

    from django.db import connection

    try:
        # SQLite VACUUM命令
        with connection.cursor() as cursor:
            cursor.execute("VACUUM")
        print_result("执行VACUUM优化", 1)
        return 1
    except Exception as e:
        print(f"! 数据库优化失败(可能是MySQL): {e}")
        return 0


def generate_report(results):
    """生成清理报告"""
    print_section("清理报告")

    total_deleted = sum(results.values())

    print(f"\n清理统计:")
    print(f"  孤立评论: {results.get('orphan_comments', 0)} 条")
    print(f"  未使用评论用户: {results.get('orphan_users', 0)} 个")
    print(f"  重复关键词: {results.get('duplicate_keywords', 0)} 条")
    print(f"  重复标签: {results.get('duplicate_tags', 0)} 条")
    print(f"  测试文章: {results.get('test_articles', 0)} 篇")
    print(f"  旧图片: {results.get('old_images', 0)} 张")
    print(f"  旧友链: {results.get('old_friend_links', 0)} 个")
    print(f"  旧死链: {results.get('old_dead_links', 0)} 条")
    print(f"  会话清理: {results.get('sessions', 0)} 次")
    print(f"  数据库优化: {results.get('vacuum', 0)} 次")

    print(f"\n总计删除: {total_deleted} 条记录")

    if total_deleted > 0:
        print("\n✓ 清理完成!")
    else:
        print("\n- 没有发现需要清理的数据")


def main():
    """主函数 - 执行所有清理任务"""
    print("\n" + "=" * 60)
    print("  数据库清理脚本")
    print("  开始时间:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print("=" * 60)

    results = {}

    # 1. 清理孤立评论
    results['orphan_comments'] = cleanup_orphan_comments()

    # 2. 清理孤立评论用户
    results['orphan_users'] = cleanup_orphan_comment_users()

    # 3. 清理重复关键词
    results['duplicate_keywords'] = cleanup_duplicate_keywords()

    # 4. 清理重复标签
    results['duplicate_tags'] = cleanup_duplicate_tags()

    # 5. 清理测试文章(30天前且浏览量为0)
    # 可以根据需要调整参数
    results['test_articles'] = cleanup_old_test_articles(days=30, min_views=0)

    # 6. 清理旧图片(1年前)
    # 可以根据需要调整参数
    results['old_images'] = cleanup_old_images(days=365)

    # 7. 清理旧友链(1年前且无效)
    # 可以根据需要调整参数
    results['old_friend_links'] = cleanup_old_friend_links(days=365, inactive=True)

    # 8. 清理旧死链记录(1年前)
    # 可以根据需要调整参数
    results['old_dead_links'] = cleanup_old_dead_links(days=365)

    # 9. 清理过期会话
    results['sessions'] = cleanup_expired_sessions()

    # 10. 优化数据库
    results['vacuum'] = vacuum_database()

    # 生成报告
    generate_report(results)

    print("\n结束时间:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print("=" * 60 + "\n")


# 执行主函数
if __name__ == '__main__':
    main()
