"""
Excel转CSV转换器
处理xlsx文件，支持多sheet和内容去重
"""

import csv
import os
from pathlib import Path
from typing import List, Tuple, Optional

from openpyxl import load_workbook

import config


class ExcelConverter:
    """Excel转CSV转换器"""

    def __init__(self, deduplicator=None):
        """
        初始化转换器

        Args:
            deduplicator: 去重管理器实例
        """
        self.deduplicator = deduplicator
        self.stats = {
            'files_processed': 0,
            'sheets_processed': 0,
            'csv_created': 0,
            'sheets_dedup': 0,
            'errors': []
        }

    def convert(self, source_path: str, output_dir: str, file_info) -> List[str]:
        """
        转换Excel文件为CSV

        Args:
            source_path: 源文件路径
            output_dir: 输出目录
            file_info: 文件信息对象

        Returns:
            生成的CSV文件路径列表
        """
        try:
            # 加载工作簿
            wb = load_workbook(source_path, read_only=True, data_only=True)

            if not wb.sheetnames:
                self.stats['errors'].append(f"{source_path}: 空工作簿")
                return []

            # 确保输出目录存在
            os.makedirs(output_dir, exist_ok=True)

            generated_files = []
            base_name = file_info.stem

            # 处理每个sheet
            for sheet_name in wb.sheetnames:
                self.stats['sheets_processed'] += 1

                # 读取sheet内容
                sheet = wb[sheet_name]
                content = self._extract_sheet_content(sheet)

                # 检查内容是否为空
                if not content or not content[0]:
                    continue

                # 检查内容是否重复
                if self.deduplicator:
                    content_text = '\n'.join(['\t'.join(row) for row in content])
                    if self.deduplicator.check_content_duplicate(
                        content_text, base_name, len(generated_files) + 1
                    ):
                        self.stats['sheets_dedup'] += 1
                        continue

                # 生成CSV文件名
                csv_filename = self._generate_csv_filename(
                    base_name, sheet_name, len(generated_files)
                )
                csv_path = os.path.join(output_dir, csv_filename)

                # 写入CSV
                self._write_csv(csv_path, content)

                generated_files.append(csv_path)
                self.stats['csv_created'] += 1

            self.stats['files_processed'] += 1
            wb.close()

            return generated_files

        except Exception as e:
            error_msg = f"{source_path}: {str(e)}"
            self.stats['errors'].append(error_msg)
            print(f"错误: {error_msg}")
            return []

    def _extract_sheet_content(self, sheet) -> List[List[str]]:
        """
        提取sheet内容

        Args:
            sheet: openpyxl worksheet对象

        Returns:
            二维列表，每个元素是单元格的文本值
        """
        content = []

        for row in sheet.iter_rows(values_only=True):
            # 将所有值转为字符串
            row_data = [str(cell) if cell is not None else '' for cell in row]
            content.append(row_data)

        return content

    def _generate_csv_filename(
        self, base_name: str, sheet_name: str, index: int
    ) -> str:
        """
        生成CSV文件名

        Args:
            base_name: 原文件基础名
            sheet_name: 工作表名
            index: 当前第几个sheet

        Returns:
            CSV文件名
        """
        # 清理sheet名中的非法字符
        safe_sheet_name = self._sanitize_filename(sheet_name)

        if len(safe_sheet_name) == 0:
            # sheet名为空或全是非法字符
            if index == 0:
                return f"{base_name}.csv"
            else:
                return f"{base_name}_sheet{index + 1}.csv"

        # 只有一个sheet时，简化命名
        if index == 0:
            return f"{base_name}-{safe_sheet_name}.csv"
        else:
            return f"{base_name}-{safe_sheet_name}.csv"

    def _sanitize_filename(self, filename: str) -> str:
        """
        清理文件名中的非法字符

        Args:
            filename: 原文件名

        Returns:
            安全的文件名
        """
        # 替换非法字符为下划线
        invalid_chars = '<>:"/\\|?*'
        safe_name = filename

        for char in invalid_chars:
            safe_name = safe_name.replace(char, '_')

        # 去除首尾空格
        safe_name = safe_name.strip()

        return safe_name

    def _write_csv(self, csv_path: str, content: List[List[str]]):
        """
        写入CSV文件

        Args:
            csv_path: CSV文件路径
            content: 二维内容数组
        """
        with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerows(content)

    def get_stats(self) -> dict:
        """获取统计信息"""
        return self.stats.copy()

    def print_summary(self):
        """打印统计摘要"""
        print(f"\nExcel转换统计:")
        print(f"  处理文件数: {self.stats['files_processed']}")
        print(f"  处理sheet数: {self.stats['sheets_processed']}")
        print(f"  生成CSV数: {self.stats['csv_created']}")
        print(f"  去重sheet数: {self.stats['sheets_dedup']}")
        if self.stats['errors']:
            print(f"  错误数: {len(self.stats['errors'])}")
        print()
