"""
文件复制器
复制标准格式文件并保留元数据
"""

import os
import shutil
from pathlib import Path
from typing import Optional, List

from file_scanner import FileInfo


class FileCopier:
    """文件复制器"""

    def __init__(self):
        """初始化文件复制器"""
        self.stats = {
            'files_copied': 0,
            'files_dedup': 0,
            'total_size': 0,
            'errors': []
        }

    def copy_file(
        self,
        file_info: FileInfo,
        output_dir: str,
        new_name: Optional[str] = None
    ) -> Optional[str]:
        """
        复制文件到目标目录，保留元数据

        Args:
            file_info: 文件信息对象
            output_dir: 目标目录
            new_name: 新文件名（如果需要去重）

        Returns:
            目标文件路径，失败返回None
        """
        try:
            # 构建目标路径
            filename = new_name if new_name else file_info.name
            target_path = os.path.join(output_dir, filename)

            # 确保目标目录存在
            os.makedirs(output_dir, exist_ok=True)

            # 复制文件
            shutil.copy2(file_info.path, target_path)

            # 更新统计
            self.stats['files_copied'] += 1
            self.stats['total_size'] += file_info.size

            if new_name:
                self.stats['files_dedup'] += 1

            return target_path

        except Exception as e:
            error_msg = f"{file_info.path}: {str(e)}"
            self.stats['errors'].append(error_msg)
            print(f"错误: {error_msg}")
            return None

    def copy_files(
        self,
        files: List[FileInfo],
        source_root: str,
        output_root: str,
        deduplicator=None
    ) -> List[str]:
        """
        批量复制文件

        Args:
            files: 文件信息列表
            source_root: 源根目录
            output_root: 输出根目录
            deduplicator: 去重管理器

        Returns:
            成功复制的文件路径列表
        """
        copied_files = []

        for file_info in files:
            # 构建输出路径（保持目录结构）
            relative_dir = os.path.dirname(file_info.relative_path)
            output_dir = os.path.join(output_root, relative_dir)

            # 检查是否需要去重
            new_name = None
            if deduplicator:
                is_dup, dedup_name = deduplicator.check_duplicate(file_info)
                if is_dup:
                    new_name = dedup_name

            # 复制文件
            target_path = self.copy_file(file_info, output_dir, new_name)

            if target_path:
                copied_files.append(target_path)

        return copied_files

    def get_stats(self) -> dict:
        """获取统计信息"""
        return self.stats.copy()

    def print_summary(self):
        """打印统计摘要"""
        print(f"\n文件复制统计:")
        print(f"  复制文件数: {self.stats['files_copied']}")
        print(f"  去重文件数: {self.stats['files_dedup']}")
        if self.stats['total_size'] > 0:
            total_mb = self.stats['total_size'] / (1024 * 1024)
            print(f"  总大小: {total_mb:.2f} MB")
        if self.stats['errors']:
            print(f"  错误数: {len(self.stats['errors'])}")
        print()
