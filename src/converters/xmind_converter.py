"""
XMind转Markdown转换器
解析XMind思维导图文件并转换为Markdown格式
支持XML格式（旧版）和JSON格式（新版）
"""

import os
import zipfile
import xml.etree.ElementTree as ET
import json
from typing import Optional
from pathlib import Path


class XMindConverter:
    """XMind转Markdown转换器"""

    def __init__(self):
        """初始化转换器"""
        self.stats = {
            'files_processed': 0,
            'md_created': 0,
            'errors': []
        }

    def convert(
        self, source_path: str, output_dir: str, file_info
    ) -> Optional[str]:
        """
        转换XMind文件为Markdown

        Args:
            source_path: 源文件路径
            output_dir: 输出目录
            file_info: 文件信息对象

        Returns:
            生成的Markdown文件路径，失败返回None
        """
        try:
            # 确保输出目录存在
            os.makedirs(output_dir, exist_ok=True)

            # XMind文件是ZIP格式，尝试解析
            markdown_content = self._parse_xmind(source_path)

            if not markdown_content:
                error_msg = f"{source_path}: 无法提取内容"
                self.stats['errors'].append(error_msg)
                return None

            # 生成Markdown文件路径
            md_filename = file_info.stem + '.md'
            md_path = os.path.join(output_dir, md_filename)

            # 写入Markdown文件
            with open(md_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)

            self.stats['files_processed'] += 1
            self.stats['md_created'] += 1

            return md_path

        except Exception as e:
            error_msg = f"{source_path}: {str(e)}"
            self.stats['errors'].append(error_msg)
            print(f"错误: {error_msg}")
            return None

    def _parse_xmind(self, xmind_path: str) -> Optional[str]:
        """
        解析XMind文件

        Args:
            xmind_path: XMind文件路径

        Returns:
            Markdown内容，失败返回None
        """
        try:
            with zipfile.ZipFile(xmind_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()

                # 优先尝试JSON格式（新版XMind）
                if 'content.json' in file_list:
                    return self._parse_json_xmind(zip_ref)

                # 其次尝试XML格式（旧版XMind）
                if 'content.xml' in file_list:
                    return self._parse_xml_xmind(zip_ref)

                return None

        except Exception as e:
            print(f"解析XMind文件失败: {e}")
            return None

    def _parse_json_xmind(self, zip_ref: zipfile.ZipFile) -> Optional[str]:
        """
        解析JSON格式的XMind文件

        Args:
            zip_ref: ZIP文件对象

        Returns:
            Markdown内容
        """
        try:
            # 读取content.json
            with zip_ref.open('content.json') as json_file:
                json_content = json_file.read().decode('utf-8')
                data = json.loads(json_content)

            # 提取并转换为Markdown
            return self._convert_json_to_markdown(data)

        except Exception as e:
            print(f"解析JSON XMind失败: {e}")
            return None

    def _parse_xml_xmind(self, zip_ref: zipfile.ZipFile) -> Optional[str]:
        """
        解析XML格式的XMind文件

        Args:
            zip_ref: ZIP文件对象

        Returns:
            Markdown内容
        """
        try:
            # 读取content.xml
            with zip_ref.open('content.xml') as xml_file:
                xml_content = xml_file.read().decode('utf-8')

            # 解析XML
            root = ET.fromstring(xml_content)

            # 提取主题并转换为Markdown
            return self._convert_xml_to_markdown(root)

        except Exception as e:
            print(f"解析XML XMind失败: {e}")
            return None

    def _convert_json_to_markdown(self, data: list) -> str:
        """
        将JSON格式的XMind转换为Markdown

        Args:
            data: JSON数据

        Returns:
            Markdown字符串
        """
        lines = []

        # data是一个列表，每个元素是一个sheet
        for sheet in data:
            if sheet.get('class') != 'sheet':
                continue

            # 获取根主题
            root_topic = sheet.get('rootTopic')
            if not root_topic:
                continue

            # 递归处理主题
            self._process_json_topic(root_topic, lines, level=1)

        return '\n'.join(lines)

    def _process_json_topic(
        self, topic: dict, lines: list, level: int
    ):
        """
        递归处理JSON格式的主题

        Args:
            topic: 主题字典
            lines: 输出行列表
            level: 当前层级
        """
        # 获取标题
        title = topic.get('title', '')
        if title:
            # 生成Markdown标题
            prefix = '#' * min(level, 6)  # 最多6级
            lines.append(f"{prefix} {title}")

        # 获取子主题
        children = topic.get('children', {})
        attached = children.get('attached', [])

        for sub_topic in attached:
            self._process_json_topic(sub_topic, lines, level + 1)

    def _convert_xml_to_markdown(self, root: ET.Element) -> str:
        """
        将XML格式的XMind转换为Markdown

        Args:
            root: XML根元素

        Returns:
            Markdown字符串
        """
        lines = []

        # XMind的命名空间
        ns = {
            'xmap': 'http://www.xmind.cn/ns/xmap'
        }

        # 查找根主题
        root_topics = root.findall('.//xmap:topic', ns)

        if not root_topics:
            return ""

        # 处理每个根主题
        for topic in root_topics:
            self._process_xml_topic(topic, lines, level=1, ns=ns)

        return '\n'.join(lines)

    def _process_xml_topic(
        self, topic: ET.Element, lines: list, level: int, ns: dict
    ):
        """
        递归处理XML格式的主题

        Args:
            topic: 主题元素
            lines: 输出行列表
            level: 当前层级
            ns: 命名空间
        """
        # 获取标题
        title_elem = topic.find('xmap:title', ns)
        if title_elem is not None and title_elem.text:
            title = title_elem.text.strip()

            # 生成Markdown标题
            prefix = '#' * min(level, 6)  # 最多6级
            lines.append(f"{prefix} {title}")

        # 获取子主题
        children = topic.find('xmap:children', ns)
        if children is not None:
            sub_topics = children.findall('xmap:topics/xmap:topic', ns)
            for sub_topic in sub_topics:
                self._process_xml_topic(sub_topic, lines, level + 1, ns)

    def get_stats(self) -> dict:
        """获取统计信息"""
        return self.stats.copy()

    def print_summary(self):
        """打印统计摘要"""
        print(f"\nXMind转换统计:")
        print(f"  处理文件数: {self.stats['files_processed']}")
        print(f"  生成Markdown数: {self.stats['md_created']}")
        if self.stats['errors']:
            print(f"  错误数: {len(self.stats['errors'])}")
        print()
