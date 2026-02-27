"""
报告生成器
生成详细的Markdown格式转换报告
"""

import os
from datetime import datetime
from typing import Dict, List, Any


class Reporter:
    """报告生成器"""

    def __init__(self, source_dir: str, output_dir: str):
        """
        初始化报告生成器

        Args:
            source_dir: 源目录
            output_dir: 输出目录
        """
        self.source_dir = source_dir
        self.output_dir = output_dir
        self.start_time = datetime.now()
        self.end_time = None
        self.errors: List[str] = []

        # 收集各类统计信息
        self.scan_stats = {}
        self.dedup_stats = {}
        self.conversion_stats = {}
        self.copy_stats = {}

    def set_scan_stats(self, stats: dict):
        """设置扫描统计"""
        self.scan_stats = stats

    def set_dedup_stats(self, stats: dict):
        """设置去重统计"""
        self.dedup_stats = stats

    def set_conversion_stats(self, converter_name: str, stats: dict):
        """设置转换统计"""
        self.conversion_stats[converter_name] = stats

    def set_copy_stats(self, stats: dict):
        """设置复制统计"""
        self.copy_stats = stats

    def add_error(self, error: str):
        """添加错误信息"""
        self.errors.append(error)

    def finish(self):
        """标记结束时间"""
        self.end_time = datetime.now()

    def generate(self, report_path: str = None) -> str:
        """
        生成Markdown报告

        Args:
            report_path: 报告文件路径，默认在输出目录下生成

        Returns:
            报告文件路径
        """
        if report_path is None:
            # 默认报告文件名
            report_filename = f"转换报告-{self.start_time.strftime('%Y%m%d-%H%M%S')}.md"
            report_path = os.path.join(self.output_dir, report_filename)

        # 生成报告内容
        content = self._generate_content()

        # 写入文件
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return report_path

    def _generate_content(self) -> str:
        """生成报告内容"""
        lines = []

        # 标题
        lines.append("# 文件格式标准化转换报告\n")

        # 基本信息
        lines.append("## 基本信息\n")
        lines.append(f"- **源目录**: `{self.source_dir}`")
        lines.append(f"- **输出目录**: `{self.output_dir}`")
        lines.append(f"- **开始时间**: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        if self.end_time:
            duration = (self.end_time - self.start_time).total_seconds()
            lines.append(f"- **结束时间**: {self.end_time.strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append(f"- **总耗时**: {duration:.2f} 秒\n")

        # 扫描统计
        if self.scan_stats:
            lines.append("## 文件扫描统计\n")
            lines.append(f"| 类别 | 数量 |")
            lines.append(f"|------|------|")
            lines.append(f"| 总文件数 | {self.scan_stats.get('total', 0)} |")
            lines.append(f"| 标准格式 | {self.scan_stats.get('standard', 0)} |")
            lines.append(f"| 需要转换 | {self.scan_stats.get('convert', 0)} |")
            lines.append(f"| 跳过文件 | {self.scan_stats.get('skip', 0)} |")
            lines.append(f"| 系统文件 | {self.scan_stats.get('system', 0)} |\n")

        # 去重统计
        if self.dedup_stats:
            lines.append("## 去重统计\n")
            lines.append(f"| 指标 | 数值 |")
            lines.append(f"|------|------|")
            lines.append(f"| 检查文件数 | {self.dedup_stats.get('total_checked', 0)} |")
            lines.append(f"| 唯一文件数 | {self.dedup_stats.get('unique_files', 0)} |")
            lines.append(f"| 重复文件数 | {self.dedup_stats.get('duplicate_files', 0)} |")
            saved_space = self.dedup_stats.get('saved_space', 0)
            if saved_space > 0:
                saved_mb = saved_space / (1024 * 1024)
                lines.append(f"| 节省空间 | {saved_mb:.2f} MB |\n")

        # 转换统计
        if self.conversion_stats:
            lines.append("## 格式转换统计\n")

            for converter_name, stats in self.conversion_stats.items():
                lines.append(f"### {converter_name}\n")

                if 'files_processed' in stats:
                    lines.append(f"- 处理文件数: {stats['files_processed']}")

                if 'csv_created' in stats:
                    lines.append(f"- 生成CSV数: {stats['csv_created']}")

                if 'sheets_processed' in stats:
                    lines.append(f"- 处理Sheet数: {stats['sheets_processed']}")

                if 'sheets_dedup' in stats:
                    lines.append(f"- 去重Sheet数: {stats['sheets_dedup']}")

                if 'pdf_created' in stats:
                    lines.append(f"- 生成PDF数: {stats['pdf_created']}")

                if 'md_created' in stats:
                    lines.append(f"- 生成Markdown数: {stats['md_created']}")

                if stats.get('errors'):
                    lines.append(f"- 错误数: {len(stats['errors'])}")

                lines.append("")

        # 复制统计
        if self.copy_stats:
            lines.append("## 文件复制统计\n")
            lines.append(f"- 复制文件数: {self.copy_stats.get('files_copied', 0)}")
            lines.append(f"- 去重文件数: {self.copy_stats.get('files_dedup', 0)}")
            total_size = self.copy_stats.get('total_size', 0)
            if total_size > 0:
                total_mb = total_size / (1024 * 1024)
                lines.append(f"- 总大小: {total_mb:.2f} MB")
            if self.copy_stats.get('errors'):
                lines.append(f"- 错误数: {len(self.copy_stats['errors'])}\n")

        # 错误列表
        all_errors = []
        for converter_stats in self.conversion_stats.values():
            all_errors.extend(converter_stats.get('errors', []))

        all_errors.extend(self.copy_stats.get('errors', []))
        all_errors.extend(self.errors)

        if all_errors:
            lines.append("## 错误列表\n")
            for i, error in enumerate(all_errors, 1):
                lines.append(f"{i}. {error}")
            lines.append("")

        # 总结
        lines.append("## 总结\n")

        total_errors = len(all_errors)
        if total_errors == 0:
            lines.append("✓ 所有文件处理成功，无错误！")
        else:
            lines.append(f"⚠ 处理完成，但有 {total_errors} 个错误，请查看错误列表。")

        return '\n'.join(lines)
