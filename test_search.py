#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试搜索功能 - 验证短词搜索是否改善
"""
import os
import sys
import django

# 设置 Django 环境
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blog.settings')
django.setup()

from haystack.query import SearchQuerySet

# 测试短词搜索
test_queries = ['做图', '发起', '开发', '部署', '教程', '指南']

print("=" * 60)
print("搜索功能测试结果")
print("=" * 60)

for query in test_queries:
    print(f"\n搜索词: '{query}'")
    print("-" * 40)

    # 执行搜索
    results = SearchQuerySet().auto_query(query)

    if results.count() > 0:
        print(f"找到 {results.count()} 条结果:")
        for i, result in enumerate(results[:5], 1):  # 只显示前5条
            title = getattr(result, 'title', 'N/A')
            score = result.score
            print(f"  {i}. {title} (相关度: {score:.2f})")
    else:
        print("  未找到结果")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)