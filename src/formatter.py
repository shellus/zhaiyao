"""
输出格式化模块
处理提取结果的格式化和文件输出
"""

import json
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime
from loguru import logger
import langextract as lx


class ResultFormatter:
    """结果格式化器"""
    
    def __init__(self, output_format: str = "json"):
        """
        初始化格式化器
        
        Args:
            output_format: 输出格式 (json, txt, html)
        """
        self.output_format = output_format.lower()
        logger.info(f"初始化结果格式化器，输出格式: {output_format}")
    
    def format_extractions(self, result: lx.data.AnnotatedDocument, source_file: Path) -> Dict[str, Any]:
        """
        格式化提取结果
        
        Args:
            result: LangExtract 提取结果
            source_file: 源文件路径
            
        Returns:
            格式化后的结果字典
        """
        # 按类别组织提取结果
        categorized = self._categorize_extractions(result.extractions)
        
        formatted_result = {
            "metadata": {
                "source_file": str(source_file),
                "extraction_time": datetime.now().isoformat(),
                "total_extractions": len(result.extractions),
                "text_length": len(result.text),
                "categories": list(categorized.keys())
            },
            "summary": self._generate_summary(categorized),
            "extractions": categorized,
            "statistics": self._generate_statistics(categorized)
        }
        
        return formatted_result
    
    def _categorize_extractions(self, extractions: List[lx.data.Extraction]) -> Dict[str, List[Dict[str, Any]]]:
        """按类别组织提取结果"""
        categories = {}
        
        for extraction in extractions:
            category = extraction.extraction_class
            if category not in categories:
                categories[category] = []
            
            item = {
                "text": extraction.extraction_text,
                "attributes": extraction.attributes or {},
                "start_char": getattr(extraction, 'start_char', None),
                "end_char": getattr(extraction, 'end_char', None)
            }
            categories[category].append(item)
        
        return categories
    
    def _generate_summary(self, categorized: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """生成内容摘要"""
        summary = {}
        
        # 统计各类别数量
        for category, items in categorized.items():
            summary[f"{category}_count"] = len(items)
        
        # 提取关键信息
        if "人物角色" in categorized and categorized["人物角色"]:
            main_characters = [item["text"] for item in categorized["人物角色"][:3]]
            summary["main_characters"] = main_characters
        
        if "主要剧情" in categorized and categorized["主要剧情"]:
            main_plot = categorized["主要剧情"][0]["text"][:100]
            summary["main_plot_preview"] = main_plot
        
        if "关键词" in categorized and categorized["关键词"]:
            keywords = [item["text"] for item in categorized["关键词"][:10]]
            summary["top_keywords"] = keywords
        
        return summary
    
    def _generate_statistics(self, categorized: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """生成统计信息"""
        stats = {
            "total_categories": len(categorized),
            "category_distribution": {}
        }
        
        total_items = sum(len(items) for items in categorized.values())
        
        for category, items in categorized.items():
            count = len(items)
            percentage = (count / total_items * 100) if total_items > 0 else 0
            stats["category_distribution"][category] = {
                "count": count,
                "percentage": round(percentage, 2)
            }
        
        return stats
    
    def save_result(self, formatted_result: Dict[str, Any], output_path: Path, json_output_dir: str = "json_output") -> bool:
        """
        保存格式化结果到文件

        Args:
            formatted_result: 格式化后的结果
            output_path: 输出文件路径
            json_output_dir: JSON文件输出目录

        Returns:
            保存是否成功
        """
        try:
            success = True

            if self.output_format == "json":
                success = self._save_json(formatted_result, output_path, json_output_dir)
            elif self.output_format == "txt":
                success = self._save_txt(formatted_result, output_path)
            elif self.output_format == "md":
                success = self._save_markdown(formatted_result, output_path)
            elif self.output_format == "all":
                # 保存JSON和Markdown格式
                success = (
                    self._save_json(formatted_result, output_path, json_output_dir) and
                    self._save_markdown(formatted_result, output_path)
                )
            else:
                logger.error(f"不支持的输出格式: {self.output_format}")
                return False

            return success
        except Exception as e:
            logger.error(f"保存结果失败: {e}")
            return False
    
    def _save_json(self, result: Dict[str, Any], output_path: Path, json_output_dir: str = "json_output") -> bool:
        """保存为 JSON 格式到单独目录"""
        # 创建JSON输出目录
        json_dir = output_path.parent / json_output_dir
        json_dir.mkdir(parents=True, exist_ok=True)

        # 保存JSON文件到单独目录
        json_path = json_dir / f"{output_path.name}.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        logger.info(f"结果已保存为 JSON: {json_path}")
        return True
    
    def _save_txt(self, result: Dict[str, Any], output_path: Path) -> bool:
        """保存为文本格式"""
        txt_path = output_path.with_suffix('.txt')
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(f"小说文本分析结果\n")
            f.write(f"=" * 50 + "\n\n")
            
            # 元数据
            metadata = result["metadata"]
            f.write(f"源文件: {metadata['source_file']}\n")
            f.write(f"分析时间: {metadata['extraction_time']}\n")
            f.write(f"提取项目总数: {metadata['total_extractions']}\n")
            f.write(f"文本长度: {metadata['text_length']} 字符\n\n")
            
            # 摘要
            f.write("内容摘要\n")
            f.write("-" * 20 + "\n")
            summary = result["summary"]
            for key, value in summary.items():
                f.write(f"{key}: {value}\n")
            f.write("\n")
            
            # 提取结果
            f.write("详细提取结果\n")
            f.write("-" * 20 + "\n")
            for category, items in result["extractions"].items():
                f.write(f"\n【{category}】\n")
                for i, item in enumerate(items, 1):
                    f.write(f"{i}. {item['text']}\n")
                    if item['attributes']:
                        f.write(f"   属性: {item['attributes']}\n")
        
        logger.info(f"结果已保存为文本: {txt_path}")
        return True

    def _save_markdown(self, result: Dict[str, Any], output_path: Path) -> bool:
        """保存为 Markdown 格式"""
        md_path = output_path.with_suffix('.md')
        with open(md_path, 'w', encoding='utf-8') as f:
            # 标题
            f.write("# 小说文本分析结果\n\n")

            # 元数据
            metadata = result["metadata"]
            f.write("## 📋 基本信息\n\n")
            f.write(f"- **源文件**: `{metadata['source_file']}`\n")
            f.write(f"- **分析时间**: {metadata['extraction_time']}\n")
            f.write(f"- **提取项目总数**: {metadata['total_extractions']}\n")
            f.write(f"- **文本长度**: {metadata['text_length']} 字符\n\n")

            # 内容摘要
            f.write("## 📊 内容摘要\n\n")
            summary = result["summary"]

            # 统计信息表格
            f.write("### 统计信息\n\n")
            f.write("| 类别 | 数量 |\n")
            f.write("|------|------|\n")
            for key, value in summary.items():
                if key.endswith('_count'):
                    category = key.replace('_count', '')
                    f.write(f"| {category} | {value} |\n")
            f.write("\n")

            # 主要信息
            if "main_characters" in summary:
                f.write("### 主要人物\n\n")
                for char in summary["main_characters"]:
                    f.write(f"- {char}\n")
                f.write("\n")

            if "main_plot_preview" in summary:
                f.write("### 主要剧情预览\n\n")
                f.write(f"> {summary['main_plot_preview']}\n\n")

            if "top_keywords" in summary:
                f.write("### 关键词\n\n")
                keywords = list(set(summary["top_keywords"]))  # 去重
                f.write(" | ".join([f"`{kw}`" for kw in keywords[:10]]))
                f.write("\n\n")

            # 详细提取结果
            f.write("## 📝 详细提取结果\n\n")
            extractions = result["extractions"]

            for category, items in extractions.items():
                f.write(f"### {self._get_category_emoji(category)} {category}\n\n")

                for i, item in enumerate(items, 1):
                    f.write(f"**{i}.** {item['text']}\n")
                    if item['attributes']:
                        f.write("   - 属性: ")
                        attrs = []
                        for k, v in item['attributes'].items():
                            attrs.append(f"{k}: {v}")
                        f.write(" | ".join(attrs))
                        f.write("\n")
                    f.write("\n")

        logger.info(f"结果已保存为 Markdown: {md_path}")
        return True

    def _get_category_emoji(self, category: str) -> str:
        """根据类别返回对应的emoji"""
        emoji_map = {
            "人物角色": "👤",
            "形象描写": "🎨",
            "主要剧情": "📖",
            "写作手法": "✍️",
            "关键词": "🔑"
        }
        return emoji_map.get(category, "📌")
    

