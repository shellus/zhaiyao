"""
工具函数模块
提供文件处理、文本清理等通用功能
"""

import os
import re
from pathlib import Path
from typing import List, Optional
from loguru import logger


def find_txt_files(directory: str) -> List[Path]:
    """
    递归查找目录下的所有 .txt 文件
    
    Args:
        directory: 要搜索的目录路径
        
    Returns:
        找到的 .txt 文件路径列表
    """
    directory_path = Path(directory)
    if not directory_path.exists():
        logger.error(f"目录不存在: {directory}")
        return []
    
    txt_files = []
    for file_path in directory_path.rglob("*.txt"):
        if file_path.is_file():
            txt_files.append(file_path)
            logger.debug(f"找到文件: {file_path}")
    
    logger.info(f"在 {directory} 中找到 {len(txt_files)} 个 .txt 文件")
    return txt_files


def read_text_file(file_path: Path, encoding: str = 'utf-8') -> Optional[str]:
    """
    读取文本文件内容
    
    Args:
        file_path: 文件路径
        encoding: 文件编码，默认 utf-8
        
    Returns:
        文件内容字符串，读取失败返回 None
    """
    try:
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        logger.debug(f"成功读取文件: {file_path}, 长度: {len(content)} 字符")
        return content
    except UnicodeDecodeError:
        # 尝试其他编码
        for alt_encoding in ['gbk', 'gb2312', 'latin-1']:
            try:
                with open(file_path, 'r', encoding=alt_encoding) as f:
                    content = f.read()
                logger.warning(f"使用 {alt_encoding} 编码读取文件: {file_path}")
                return content
            except UnicodeDecodeError:
                continue
        logger.error(f"无法读取文件 {file_path}，尝试了多种编码")
        return None
    except Exception as e:
        logger.error(f"读取文件 {file_path} 时出错: {e}")
        return None


def clean_text(text: str) -> str:
    """
    清理文本内容，去除多余的空白字符
    
    Args:
        text: 原始文本
        
    Returns:
        清理后的文本
    """
    if not text:
        return ""
    
    # 去除多余的空白字符
    text = re.sub(r'\s+', ' ', text.strip())
    
    # 去除特殊字符（保留中文、英文、数字、基本标点）
    text = re.sub(r'[^\u4e00-\u9fff\w\s.,;:!?()""''—…\-]', '', text)
    
    return text


def create_safe_filename(text: str, max_length: int = 50) -> str:
    """
    从文本创建安全的文件名
    
    Args:
        text: 原始文本
        max_length: 最大长度
        
    Returns:
        安全的文件名
    """
    if not text:
        return "未命名"
    
    # 去除不安全的字符
    safe_text = re.sub(r'[<>:"/\\|?*]', '', text)
    safe_text = re.sub(r'\s+', '_', safe_text.strip())
    
    # 限制长度
    if len(safe_text) > max_length:
        safe_text = safe_text[:max_length]
    
    return safe_text or "未命名"


def ensure_output_dir(base_dir: str, source_path: Path, input_root: Path) -> Path:
    """
    确保输出目录存在，保持源目录结构
    
    Args:
        base_dir: 输出基础目录
        source_path: 源文件路径
        input_root: 输入根目录
        
    Returns:
        输出目录路径
    """
    # 计算相对路径
    try:
        relative_path = source_path.parent.relative_to(input_root)
        output_dir = Path(base_dir) / relative_path
    except ValueError:
        # 如果无法计算相对路径，使用源文件的父目录名
        output_dir = Path(base_dir) / source_path.parent.name
    
    # 创建目录
    output_dir.mkdir(parents=True, exist_ok=True)
    logger.debug(f"确保输出目录存在: {output_dir}")
    
    return output_dir
