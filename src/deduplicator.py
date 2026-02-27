"""
去重管理器
通过MD5哈希值检测重复内容，避免重复存储
"""

import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from file_scanner import FileInfo
import config


class Deduplicator:
    """去重管理器"""

    def __init__(self):
        """初始化去重管理器"""
        # 哈希值 -> 第一次出现的文件路径
        self.hash_map: Dict[str, str] = {}

        # 哈希值 -> 出现次数
        self.hash_count: Dict[str, int] = {}

        # 去重统计
        self.stats = {
            'total_checked': 0,
            'unique_files': 0,
            'duplicate_files': 0,
            'saved_space': 0  # 节省的字节数
        }

    def calculate_md5(self, file_path: str) -> Optional[str]:
        """
        计算文件的MD5哈希值

        Args:
            file_path: 文件路径

        Returns:
            MD5哈希值，失败返回None
        """
        try:
            md5_hash = hashlib.md5()
            with open(file_path, 'rb') as f:
                # 分块读取大文件
                for chunk in iter(lambda: f.read(8192), b''):
                    md5_hash.update(chunk)
            return md5_hash.hexdigest()
        except Exception as e:
            print(f"警告: 无法计算文件MD5: {file_path} - {e}")
            return None

    def check_duplicate(self, file_info: FileInfo) -> Tuple[bool, Optional[str]]:
        """
        检查文件是否重复

        Args:
            file_info: 文件信息对象

        Returns:
            (是否重复, 去重后的文件名)
        """
        # 计算MD5
        md5_hash = self.calculate_md5(file_info.path)
        if md5_hash is None:
            return False, None

        # 更新文件信息
        file_info.md5_hash = md5_hash
        self.stats['total_checked'] += 1

        # 检查是否已存在
        if md5_hash in self.hash_map:
            # 文件重复
            self.stats['duplicate_files'] += 1
            self.stats['saved_space'] += file_info.size

            # 增加计数
            self.hash_count[md5_hash] += 1
            dedup_count = self.hash_count[md5_hash]

            # 生成去重文件名
            new_name = self._generate_dedup_name(file_info, dedup_count)
            return True, new_name
        else:
            # 新文件
            self.hash_map[md5_hash] = file_info.path
            self.hash_count[md5_hash] = 1
            self.stats['unique_files'] += 1
            return False, None

    def check_content_duplicate(self, content: str, base_name: str, occurrence: int = 1) -> bool:
        """
        检查内容是否重复（用于Excel sheet去重）

        Args:
            content: 文本内容
            base_name: 基础文件名
            occurrence: 出现次数

        Returns:
            是否重复
        """
        content_hash = hashlib.md5(content.encode('utf-8')).hexdigest()
        hash_key = f"{base_name}:{content_hash}"

        if hash_key in self.hash_map:
            self.hash_count[hash_key] += 1
            return True
        else:
            self.hash_map[hash_key] = base_name
            self.hash_count[hash_key] = 1
            return False

    def _generate_dedup_name(self, file_info: FileInfo, count: int) -> str:
        """
        生成去重文件名

        Args:
            file_info: 文件信息
            count: 重复次数

        Returns:
            去重后的文件名
        """
        name_parts = file_info.name.rsplit('.', 1)
        if len(name_parts) == 2:
            # 有扩展名
            stem, ext = name_parts
            return f"{stem}{config.DEDUP_SUFFIX}_{count}.{ext}"
        else:
            # 无扩展名
            return f"{file_info.name}{config.DEDUP_SUFFIX}_{count}"

    def get_stats(self) -> Dict:
        """获取统计信息"""
        return self.stats.copy()

    def print_summary(self):
        """打印统计摘要"""
        print(f"\n去重统计:")
        print(f"  检查文件数: {self.stats['total_checked']}")
        print(f"  唯一文件数: {self.stats['unique_files']}")
        print(f"  重复文件数: {self.stats['duplicate_files']}")
        if self.stats['saved_space'] > 0:
            saved_mb = self.stats['saved_space'] / (1024 * 1024)
            print(f"  节省空间: {saved_mb:.2f} MB")
        print()
