#!/usr/bin/env python3
"""
文件格式标准化工具
主CLI入口
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import click
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from file_scanner import FileScanner
from deduplicator import Deduplicator
from file_copier import FileCopier
from reporter import Reporter
from converters.excel_converter import ExcelConverter
from converters.ppt_converter import PPTConverter
from converters.xmind_converter import XMindConverter

import config

console = Console()


@click.command()
@click.argument('source_dir', type=click.Path(exists=True, file_okay=False))
@click.option(
    '--output', '-o',
    type=click.Path(),
    help='输出目录名称（默认：源目录名-标准化）'
)
@click.option(
    '--report', '-r',
    type=click.Path(),
    help='报告文件路径（默认：输出目录/转换报告-日期.md）'
)
@click.option(
    '--dry-run',
    is_flag=True,
    help='预览模式，只显示会做什么，不实际执行'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='详细输出模式'
)
def main(source_dir, output, report, dry_run, verbose):
    """
    文件格式标准化工具

    将目录中的文件转换为标准格式，支持：
    - Excel (xlsx) → CSV（多sheet处理，内容去重）
    - PowerPoint (pptx) → PDF
    - XMind → Markdown
    - 其他标准格式文件直接复制

    \b
    示例:
        python main.py ./data
        python main.py ./data --output ./data-archived
        python main.py ./data --dry-run
    """
    console.print("[bold blue]文件格式标准化工具[/bold blue]\n")

    # 解析路径
    source_path = Path(source_dir).resolve()

    # 确定输出目录
    if output:
        output_path = Path(output).resolve()
    else:
        output_path = Path(str(source_path) + config.DEFAULT_OUTPUT_SUFFIX)

    console.print(f"源目录: {source_path}")
    console.print(f"输出目录: {output_path}")

    if dry_run:
        console.print("[yellow]⚠ 预览模式：不会实际修改文件[/yellow]")

    console.print("")

    # 步骤1: 扫描文件
    with console.status("[bold green]扫描文件中..."):
        scanner = FileScanner(str(source_path))
        files = scanner.scan()

    if verbose:
        console.print(f"[dim]扫描完成: {scanner.stats}[/dim]\n")

    # 步骤2: 初始化去重器和复制器
    deduplicator = Deduplicator()
    copier = FileCopier()

    # 初始化转换器
    excel_converter = ExcelConverter(deduplicator)
    ppt_converter = PPTConverter()
    xmind_converter = XMindConverter()

    # 初始化报告器
    reporter = Reporter(str(source_path), str(output_path))
    reporter.set_scan_stats(scanner.stats)

    if dry_run:
        _dry_run_mode(files, scanner, verbose)
        return

    # 步骤3: 处理文件
    console.print("[bold green]开始处理文件...[/bold green]\n")

    # 3.1: 复制标准格式文件
    if files['standard']:
        console.print("复制标准格式文件...")
        copied = copier.copy_files(
            files['standard'],
            str(source_path),
            str(output_path),
            deduplicator
        )
        console.print(f"[green]✓[/green] 复制了 {len(copied)} 个文件\n")

    reporter.set_dedup_stats(deduplicator.get_stats())
    reporter.set_copy_stats(copier.get_stats())

    # 3.2: 转换Excel文件
    if files['convert']:
        excel_files = [f for f in files['convert'] if f.extension == 'xlsx']
        if excel_files:
            console.print("转换Excel文件...")
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("处理中...", total=len(excel_files))

                for file_info in excel_files:
                    output_dir = str(
                        output_path / Path(file_info.relative_path).parent
                    )
                    excel_converter.convert(
                        file_info.path,
                        output_dir,
                        file_info
                    )
                    progress.update(task, advance=1)

            console.print(f"[green]✓[/green] Excel转换完成\n")

    reporter.set_conversion_stats('Excel', excel_converter.get_stats())

    # 3.3: 转换PPT文件
    ppt_files = [f for f in files['convert'] if f.extension == 'pptx']
    if ppt_files:
        console.print("转换PowerPoint文件...")
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("处理中...", total=len(ppt_files))

            for file_info in ppt_files:
                output_dir = str(
                    output_path / Path(file_info.relative_path).parent
                )
                ppt_converter.convert(
                    file_info.path,
                    output_dir,
                    file_info
                )
                progress.update(task, advance=1)

        console.print(f"[green]✓[/green] PowerPoint转换完成\n")

    reporter.set_conversion_stats('PowerPoint', ppt_converter.get_stats())

    # 3.4: 转换XMind文件
    xmind_files = [f for f in files['convert'] if f.extension == 'xmind']
    if xmind_files:
        console.print("转换XMind文件...")
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("处理中...", total=len(xmind_files))

            for file_info in xmind_files:
                output_dir = str(
                    output_path / Path(file_info.relative_path).parent
                )
                xmind_converter.convert(
                    file_info.path,
                    output_dir,
                    file_info
                )
                progress.update(task, advance=1)

        console.print(f"[green]✓[/green] XMind转换完成\n")

    reporter.set_conversion_stats('XMind', xmind_converter.get_stats())

    # 步骤4: 生成报告
    console.print("生成转换报告...")
    reporter.finish()
    report_path = reporter.generate(report)

    console.print(f"[green]✓[/green] 报告已生成: {report_path}\n")

    # 完成提示
    console.print("[bold green]✓ 处理完成！[/bold green]")
    console.print(f"标准化文件已保存到: {output_path}")


def _dry_run_mode(files, scanner, verbose):
    """预览模式"""
    console.print("\n[bold]预览模式 - 将执行以下操作:[/bold]\n")

    console.print(f"标准格式文件（直接复制）: {len(files['standard'])}")
    console.print(f"需要转换的文件: {len(files['convert'])}")
    console.print(f"跳过的文件: {len(files['skip'])}")
    console.print(f"系统文件（将清理）: {len(files['system'])}")

    if files['convert'] and verbose:
        console.print("\n将转换的文件:")
        for f in files['convert']:
            rule = config.CONVERSION_RULES.get(f.extension, {})
            target = rule.get('target_format', '?')
            console.print(f"  {f.relative_path} → {target}")

    console.print("\n[yellow]预览模式完成，未执行实际操作[/yellow]")


if __name__ == '__main__':
    main()
