"""
文件扫描器
递归扫描目录，分类文件，收集元数据
"""

import os
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime

import config


@dataclass
class FileInfo:
    """文件信息类"""
    path: str                    # 文件完整路径
    relative_path: str           # 相对于源目录的路径
    name: str                    # 文件名（含扩展名）
    stem: str                    # 文件名（不含扩展名）
    extension: str               # 扩展名（小写，不含点）
    size: int                    # 文件大小（字节）
    mtime: float                 # 修改时间（时间戳）
    ctime: float                 # 创建时间（时间戳）
    md5_hash: Optional[str] = None  # MD5哈希值（后续计算）
    category: str = 'unknown'    # 文件类别：standard/convert/skip/system

    def get_mtime_datetime(self) -> datetime:
        """获取格式化的修改时间"""
        return datetime.fromtimestamp(self.mtime)

    def get_ctime_datetime(self) -> datetime:
        """获取格式化的创建时间"""
        return datetime.fromtimestamp(self.ctime)


class FileScanner:
    """文件扫描器类"""

    def __init__(self, source_dir: str):
        """
        初始化文件扫描器

        Args:
            source_dir: 源目录路径
        """
        self.source_dir = Path(source_dir).resolve()
        if not self.source_dir.exists():
            raise ValueError(f"源目录不存在: {source_dir}")
        if not self.source_dir.is_dir():
            raise ValueError(f"路径不是目录: {source_dir}")

        # 文件分类存储
        self.standard_files: List[FileInfo] = []   # 标准格式文件（直接复制）
        self.convert_files: List[FileInfo] = []    # 需要转换的文件
        self.skip_files: List[FileInfo] = []       # 跳过的文件
        self.system_files: List[FileInfo] = []     # 系统文件

        # 统计信息
        self.stats = {
            'total': 0,
            'standard': 0,
            'convert': 0,
            'skip': 0,
            'system': 0
        }

    def scan(self) -> Dict[str, List[FileInfo]]:
        """
        执行扫描

        Returns:
            包含所有分类文件的字典
        """
        print(f"正在扫描目录: {self.source_dir}")

        # 遍历所有文件
        for root, dirs, files in os.walk(self.source_dir):
            # 过滤掉系统目录
            dirs[:] = [d for d in dirs if d not in config.SYSTEM_FILES]

            for filename in files:
                file_path = Path(root) / filename

                # 跳过符号链接
                if file_path.is_symlink():
                    continue

                # 创建文件信息对象
                file_info = self._create_file_info(file_path)

                # 分类文件
                self._categorize_file(file_info)

        # 更新统计
        self.stats['total'] = (
            self.stats['standard'] +
            self.stats['convert'] +
            self.stats['skip'] +
            self.stats['system']
        )

        self._print_summary()

        return {
            'standard': self.standard_files,
            'convert': self.convert_files,
            'skip': self.skip_files,
            'system': self.system_files
        }

    def _create_file_info(self, file_path: Path) -> FileInfo:
        """创建文件信息对象"""
        stat = file_path.stat()
        relative_path = str(file_path.relative_to(self.source_dir))

        return FileInfo(
            path=str(file_path),
            relative_path=relative_path,
            name=file_path.name,
            stem=file_path.stem,
            extension=file_path.suffix.lstrip('.').lower(),
            size=stat.st_size,
            mtime=stat.st_mtime,
            ctime=stat.st_ctime
        )

    def _categorize_file(self, file_info: FileInfo):
        """分类文件"""
        ext = file_info.extension

        # 检查是否为系统文件
        if file_info.name in config.SYSTEM_FILES:
            file_info.category = 'system'
            self.system_files.append(file_info)
            self.stats['system'] += 1
            return

        # 检查是否需要跳过
        if ext in config.SKIP_FORMATS:
            file_info.category = 'skip'
            self.skip_files.append(file_info)
            self.stats['skip'] += 1
            return

        # 检查是否需要转换
        if ext in config.CONVERSION_RULES:
            file_info.category = 'convert'
            self.convert_files.append(file_info)
            self.stats['convert'] += 1
            return

        # 检查是否为标准格式
        if ext in config.STANDARD_FORMATS:
            file_info.category = 'standard'
            self.standard_files.append(file_info)
            self.stats['standard'] += 1
            return

        # 未知格式，跳过
        file_info.category = 'skip'
        self.skip_files.append(file_info)
        self.stats['skip'] += 1

    def _print_summary(self):
        """打印扫描摘要"""
        print(f"\n扫描完成:")
        print(f"  总文件数: {self.stats['total']}")
        print(f"  标准格式: {self.stats['standard']} (直接复制)")
        print(f"  需要转换: {self.stats['convert']}")
        print(f"  跳过文件: {self.stats['skip']}")
        print(f"  系统文件: {self.stats['system']} (将清理)")
        print()
