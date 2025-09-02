#!/usr/bin/env python
"""
Benchmark to measure performance of Django functions using asgiref.Local.
"""

import os
import sys
import time
import asyncio
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tests.test_sqlite')

import django; django.setup()

from django.utils import translation, timezone
from django.urls import reverse, set_urlconf, get_urlconf
from django.urls.base import set_script_prefix, get_script_prefix
from django.db import connections
from django.core.cache import caches


class BenchmarkSuite:
    def __init__(self, iterations=10000):
        self.iterations = iterations
        self.results = {}

    def benchmark_translation_activate(self):
        start = time.perf_counter()
        for _ in range(self.iterations):
            translation.activate('en')
        elapsed = time.perf_counter() - start
        self.results['translation_activate'] = elapsed

    def benchmark_translation_override(self):
        start = time.perf_counter()
        for _ in range(self.iterations):
            with translation.override('fr'):
                pass
        elapsed = time.perf_counter() - start
        self.results['translation_override'] = elapsed

    def benchmark_get_language(self):
        translation.activate('en')
        start = time.perf_counter()
        for _ in range(self.iterations):
            lang = translation.get_language()
        elapsed = time.perf_counter() - start
        self.results['get_language'] = elapsed

    def benchmark_timezone_get(self):
        start = time.perf_counter()
        for _ in range(self.iterations):
            tz = timezone.get_current_timezone()
        elapsed = time.perf_counter() - start
        self.results['timezone_get'] = elapsed

    def benchmark_timezone_override(self):
        start = time.perf_counter()
        for _ in range(self.iterations):
            with timezone.override('Asia/Tokyo'):
                pass
        elapsed = time.perf_counter() - start
        self.results['timezone_override'] = elapsed

    def benchmark_url_script_prefix(self):
        start = time.perf_counter()
        for _ in range(self.iterations):
            set_script_prefix('/app/')
            prefix = get_script_prefix()
        elapsed = time.perf_counter() - start
        self.results['url_script_prefix'] = elapsed

    def benchmark_urlconf_operations(self):
        start = time.perf_counter()
        for _ in range(self.iterations):
            set_urlconf('tests.urls')
            conf = get_urlconf()
        elapsed = time.perf_counter() - start
        self.results['urlconf_operations'] = elapsed

    def benchmark_db_connections(self):
        start = time.perf_counter()
        for _ in range(self.iterations):
            conn = connections['default']
        elapsed = time.perf_counter() - start
        self.results['db_connections'] = elapsed

    def run_all(self):
        print(f"Iterations: {self.iterations}")
        print()

        self.benchmark_translation_activate()
        self.benchmark_translation_override()
        self.benchmark_get_language()
        self.benchmark_timezone_get()
        self.benchmark_timezone_override()
        self.benchmark_url_script_prefix()
        self.benchmark_urlconf_operations()
        self.benchmark_db_connections()

        total = sum(self.results.values())
        for name, elapsed in sorted(self.results.items()):
            ops_per_sec = self.iterations / elapsed
            nsecs_per_op = (elapsed / self.iterations) * 1e9
            print(f"{name:31s}: {elapsed:8.4f}s ({ops_per_sec:12.0f} ops/sec) ({nsecs_per_op:12.0f} nsecs/op)")
        print("-" * 60)
        print(f"{'Total':31s}: {total:8.4f}s")

        return self.results


def main():
    parser = argparse.ArgumentParser(description='Benchmark Django Local/ContextVars performance')
    parser.add_argument('--iterations', type=int, default=10000,
                        help='Number of iterations per benchmark (default: 10000)')
    args = parser.parse_args()

    suite = BenchmarkSuite(iterations=args.iterations)
    results = suite.run_all()


if __name__ == '__main__':
    main()
