"""
PowerPoint转换器
优先使用LibreOffice转换为PDF，失败时提取文本内容转为Markdown
"""

import os
import subprocess
import shutil
from pathlib import Path
from typing import Optional, List
from pptx import Presentation

import config


class PPTConverter:
    """PowerPoint转换器"""

    def __init__(self):
        """初始化转换器"""
        self.libreoffice_path = self._find_libreoffice()
        self.use_fallback = not self.libreoffice_path
        self.stats = {
            'files_processed': 0,
            'pdf_created': 0,
            'md_created': 0,
            'errors': []
        }

    def _find_libreoffice(self) -> Optional[str]:
        """
        查找LibreOffice可执行文件

        Returns:
            LibreOffice路径，未找到返回None
        """
        # 常见的LibreOffice命令名
        commands = ['libreoffice', 'soffice']

        for cmd in commands:
            path = shutil.which(cmd)
            if path:
                return path

        return None

    def convert(
        self, source_path: str, output_dir: str, file_info
    ) -> Optional[str]:
        """
        转换PowerPoint文件
        优先使用LibreOffice转PDF，失败时提取文本转Markdown

        Args:
            source_path: 源文件路径
            output_dir: 输出目录
            file_info: 文件信息对象

        Returns:
            生成的文件路径，失败返回None
        """
        if not self.use_fallback:
            # 尝试使用LibreOffice转PDF
            result = self._convert_to_pdf(source_path, output_dir, file_info)
            if result:
                return result

        # 降级方案：提取文本转Markdown
        return self._convert_to_markdown(source_path, output_dir, file_info)

    def _convert_to_pdf(
        self, source_path: str, output_dir: str, file_info
    ) -> Optional[str]:
        """
        使用LibreOffice转换为PDF

        Args:
            source_path: 源文件路径
            output_dir: 输出目录
            file_info: 文件信息对象

        Returns:
            PDF文件路径，失败返回None
        """
        try:
            # 确保输出目录存在
            os.makedirs(output_dir, exist_ok=True)

            # 使用LibreOffice转换
            source_dir = os.path.dirname(source_path)
            filename = os.path.basename(source_path)

            # 执行转换命令
            cmd = [
                self.libreoffice_path,
                '--headless',
                '--convert-to', 'pdf',
                '--outdir', source_dir,
                source_path
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60  # 60秒超时
            )

            if result.returncode != 0:
                return None

            # 查找生成的PDF文件
            pdf_filename = Path(filename).stem + '.pdf'
            pdf_source_path = os.path.join(source_dir, pdf_filename)

            if not os.path.exists(pdf_source_path):
                return None

            # 移动PDF到目标目录
            pdf_target_path = os.path.join(output_dir, pdf_filename)

            # 如果目标文件已存在，先删除
            if os.path.exists(pdf_target_path):
                os.remove(pdf_target_path)

            shutil.move(pdf_source_path, pdf_target_path)

            self.stats['files_processed'] += 1
            self.stats['pdf_created'] += 1

            return pdf_target_path

        except Exception as e:
            return None

    def _convert_to_markdown(
        self, source_path: str, output_dir: str, file_info
    ) -> Optional[str]:
        """
        提取PowerPoint文本内容并转为Markdown

        Args:
            source_path: 源文件路径
            output_dir: 输出目录
            file_info: 文件信息对象

        Returns:
            Markdown文件路径，失败返回None
        """
        try:
            # 确保输出目录存在
            os.makedirs(output_dir, exist_ok=True)

            # 读取PPT文件
            prs = Presentation(source_path)

            # 提取内容
            markdown_lines = []

            # 添加标题
            markdown_lines.append(f"# {file_info.stem}\n")

            # 遍历每一页
            for slide_num, slide in enumerate(prs.slides, 1):
                markdown_lines.append(f"\n## 幻灯片 {slide_num}\n")

                # 提取文本框
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        text = shape.text.strip()

                        # 根据形状类型判断格式
                        if shape.shape_type == 14:  # Title
                            markdown_lines.append(f"### {text}\n")
                        elif shape.shape_type == 1:  # Text box
                            markdown_lines.append(f"{text}\n")
                        else:
                            markdown_lines.append(f"{text}\n")

            # 生成Markdown文件路径
            md_filename = file_info.stem + '.md'
            md_path = os.path.join(output_dir, md_filename)

            # 写入Markdown文件
            with open(md_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(markdown_lines))

            self.stats['files_processed'] += 1
            self.stats['md_created'] += 1

            return md_path

        except Exception as e:
            error_msg = f"{source_path}: {str(e)}"
            self.stats['errors'].append(error_msg)
            print(f"错误: {error_msg}")
            return None

    def get_stats(self) -> dict:
        """获取统计信息"""
        return self.stats.copy()

    def print_summary(self):
        """打印统计摘要"""
        print(f"\nPPT转换统计:")
        print(f"  处理文件数: {self.stats['files_processed']}")
        print(f"  生成PDF数: {self.stats['pdf_created']}")
        print(f"  生成Markdown数: {self.stats['md_created']}")
        if self.stats['errors']:
            print(f"  错误数: {len(self.stats['errors'])}")
        print()
