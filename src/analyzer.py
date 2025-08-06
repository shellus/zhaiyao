"""
文本分析器模块
整合提取器和格式化器，提供完整的小说文本分析功能
"""

import os
from pathlib import Path
from typing import List, Optional, Dict, Any
from loguru import logger
from dotenv import load_dotenv

from .extractor import NovelExtractor
from .formatter import ResultFormatter
from .utils import find_txt_files, read_text_file, clean_text, create_safe_filename, ensure_output_dir


class NovelAnalyzer:
    """小说文本分析器主类"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化分析器
        
        Args:
            config_path: 配置文件路径，默认使用 .env
        """
        # 加载环境配置
        if config_path:
            load_dotenv(config_path)
        else:
            load_dotenv()
        
        # 获取配置
        self.api_key = os.getenv('GEMINI_API_KEY')
        self.model_id = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
        self.max_workers = int(os.getenv('MAX_WORKERS', '5'))
        self.max_char_buffer = int(os.getenv('MAX_CHAR_BUFFER', '2000'))
        self.extraction_passes = int(os.getenv('EXTRACTION_PASSES', '2'))
        self.output_dir = os.getenv('OUTPUT_DIR', 'output')
        self.output_format = os.getenv('OUTPUT_FORMAT', 'json')
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        
        # 配置日志
        logger.remove()
        logger.add(
            lambda msg: print(msg, end=""),
            level=self.log_level,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | {message}"
        )
        
        # 验证配置
        if not self.api_key:
            raise ValueError("未找到 GEMINI_API_KEY，请检查 .env 配置文件")
        
        # 初始化组件
        self.extractor = NovelExtractor(self.api_key, self.model_id)
        self.formatter = ResultFormatter(self.output_format)
        
        logger.info("小说分析器初始化完成")
        logger.info(f"使用模型: {self.model_id}")
        logger.info(f"输出目录: {self.output_dir}")
        logger.info(f"输出格式: {self.output_format}")
    
    def analyze_directory(self, input_directory: str) -> Dict[str, Any]:
        """
        分析目录下的所有小说文件
        
        Args:
            input_directory: 输入目录路径
            
        Returns:
            分析结果统计
        """
        input_path = Path(input_directory)
        if not input_path.exists():
            raise FileNotFoundError(f"输入目录不存在: {input_directory}")
        
        # 查找所有 txt 文件
        txt_files = find_txt_files(input_directory)
        if not txt_files:
            logger.warning(f"在 {input_directory} 中未找到任何 .txt 文件")
            return {"processed": 0, "failed": 0, "files": []}
        
        logger.info(f"开始分析 {len(txt_files)} 个文件")
        
        results = {
            "processed": 0,
            "failed": 0,
            "files": [],
            "total_extractions": 0
        }
        
        for file_path in txt_files:
            try:
                result = self.analyze_file(file_path, input_path)
                if result:
                    results["processed"] += 1
                    results["total_extractions"] += result.get("extraction_count", 0)
                    results["files"].append({
                        "file": str(file_path),
                        "status": "success",
                        "output": result.get("output_path"),
                        "extractions": result.get("extraction_count", 0)
                    })
                else:
                    results["failed"] += 1
                    results["files"].append({
                        "file": str(file_path),
                        "status": "failed",
                        "error": "分析失败"
                    })
            except Exception as e:
                logger.error(f"处理文件 {file_path} 时出错: {e}")
                results["failed"] += 1
                results["files"].append({
                    "file": str(file_path),
                    "status": "failed",
                    "error": str(e)
                })
        
        logger.info(f"分析完成: 成功 {results['processed']} 个，失败 {results['failed']} 个")
        logger.info(f"总共提取 {results['total_extractions']} 个项目")

        return results

    def analyze_file(self, file_path: Path, input_root: Optional[Path] = None) -> Optional[Dict[str, Any]]:
        """
        分析单个文件

        Args:
            file_path: 文件路径
            input_root: 输入根目录，用于保持目录结构

        Returns:
            分析结果信息
        """
        logger.info(f"开始分析文件: {file_path}")

        # 读取文件内容
        content = read_text_file(file_path)
        if not content:
            logger.error(f"无法读取文件内容: {file_path}")
            return None

        # 清理文本
        cleaned_content = clean_text(content)
        if not cleaned_content:
            logger.error(f"文件内容为空或无效: {file_path}")
            return None

        # 提取信息
        extraction_result = self.extractor.extract_from_text(
            cleaned_content,
            extraction_passes=self.extraction_passes,
            max_workers=self.max_workers,
            max_char_buffer=self.max_char_buffer
        )

        if not extraction_result:
            logger.error(f"信息提取失败: {file_path}")
            return None

        # 格式化结果
        formatted_result = self.formatter.format_extractions(extraction_result, file_path)

        # 生成输出文件名
        summary = self.extractor.extract_summary(extraction_result.extractions)
        safe_filename = create_safe_filename(summary)

        # 确保输出目录
        if input_root:
            output_dir = ensure_output_dir(self.output_dir, file_path, input_root)
        else:
            output_dir = Path(self.output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)

        # 保存结果
        output_path = output_dir / safe_filename
        success = self.formatter.save_result(formatted_result, output_path, "json_output")

        if success:
            logger.info(f"分析完成: {file_path} -> {output_path}")
            return {
                "output_path": str(output_path),
                "extraction_count": len(extraction_result.extractions),
                "summary": summary
            }
        else:
            logger.error(f"保存结果失败: {file_path}")
            return None
