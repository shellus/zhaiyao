#!/usr/bin/env python3
"""
摘要 (ZhaiYao) - 小说文本分析工具
主程序入口

使用方法:
    python main.py /path/to/novels/directory
    python main.py /path/to/single/novel.txt
"""

import sys
import argparse
from pathlib import Path
from loguru import logger

from src.analyzer import NovelAnalyzer


def setup_logging():
    """设置日志配置"""
    logger.remove()
    logger.add(
        sys.stdout,
        level="INFO",
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | {message}"
    )


def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="摘要 - 基于 LangExtract 的小说文本分析工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python main.py /path/to/novels/directory    # 分析目录下的所有 .txt 文件
  python main.py novel.txt                    # 分析单个文件
  python main.py --config custom.env novels/ # 使用自定义配置文件

输出:
  结果将保存到 output/ 目录，按源目录结构组织
  文件名基于提取的内容摘要生成
        """
    )
    
    parser.add_argument(
        "input_path",
        help="输入文件或目录路径"
    )
    
    parser.add_argument(
        "--config",
        "-c",
        help="配置文件路径 (默认: .env)"
    )
    
    parser.add_argument(
        "--output",
        "-o",
        help="输出目录 (覆盖配置文件中的设置)"
    )
    
    parser.add_argument(
        "--format",
        "-f",
        choices=["json", "txt", "html"],
        help="输出格式 (覆盖配置文件中的设置)"
    )
    
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="详细输出模式"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="试运行模式，只显示将要处理的文件"
    )
    
    return parser.parse_args()


def validate_input_path(input_path: str) -> Path:
    """验证输入路径"""
    path = Path(input_path)
    if not path.exists():
        logger.error(f"输入路径不存在: {input_path}")
        sys.exit(1)
    
    if path.is_file() and not path.suffix.lower() == '.txt':
        logger.error(f"输入文件必须是 .txt 格式: {input_path}")
        sys.exit(1)
    
    return path


def main():
    """主函数"""
    setup_logging()
    
    # 解析命令行参数
    args = parse_arguments()
    
    # 设置详细模式
    if args.verbose:
        logger.remove()
        logger.add(
            sys.stdout,
            level="DEBUG",
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - {message}"
        )
    
    # 验证输入路径
    input_path = validate_input_path(args.input_path)
    
    logger.info("=" * 60)
    logger.info("摘要 (ZhaiYao) - 小说文本分析工具")
    logger.info("=" * 60)
    logger.info(f"输入路径: {input_path}")
    
    try:
        # 初始化分析器
        analyzer = NovelAnalyzer(config_path=args.config)
        
        # 覆盖配置文件中的设置
        if args.output:
            analyzer.output_dir = args.output
            logger.info(f"输出目录已设置为: {args.output}")
        
        if args.format:
            analyzer.formatter.output_format = args.format
            logger.info(f"输出格式已设置为: {args.format}")
        
        # 试运行模式
        if args.dry_run:
            logger.info("试运行模式 - 只显示将要处理的文件")
            if input_path.is_file():
                logger.info(f"将处理文件: {input_path}")
            else:
                from src.utils import find_txt_files
                txt_files = find_txt_files(str(input_path))
                logger.info(f"将处理 {len(txt_files)} 个文件:")
                for file_path in txt_files:
                    logger.info(f"  - {file_path}")
            return
        
        # 执行分析
        if input_path.is_file():
            # 分析单个文件
            logger.info("开始分析单个文件...")
            result = analyzer.analyze_file(input_path)
            if result:
                logger.success(f"分析完成！")
                logger.info(f"输出文件: {result['output_path']}")
                logger.info(f"提取项目: {result['extraction_count']} 个")
                logger.info(f"内容摘要: {result['summary']}")
            else:
                logger.error("文件分析失败")
                sys.exit(1)
        else:
            # 分析目录
            logger.info("开始分析目录...")
            results = analyzer.analyze_directory(str(input_path))
            
            # 显示结果统计
            logger.success("分析完成！")
            logger.info(f"处理文件: {results['processed']} 个成功, {results['failed']} 个失败")
            logger.info(f"总提取项目: {results['total_extractions']} 个")
            
            # 显示详细结果
            if args.verbose:
                logger.info("\n详细结果:")
                for file_info in results['files']:
                    status_icon = "✓" if file_info['status'] == 'success' else "✗"
                    logger.info(f"  {status_icon} {file_info['file']}")
                    if file_info['status'] == 'success':
                        logger.info(f"    输出: {file_info['output']}")
                        logger.info(f"    提取: {file_info['extractions']} 项")
                    else:
                        logger.info(f"    错误: {file_info.get('error', '未知错误')}")
            
            if results['failed'] > 0:
                logger.warning(f"有 {results['failed']} 个文件处理失败")
                sys.exit(1)
    
    except KeyboardInterrupt:
        logger.warning("用户中断操作")
        sys.exit(1)
    except Exception as e:
        logger.error(f"程序执行出错: {e}")
        if args.verbose:
            import traceback
            logger.error(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
