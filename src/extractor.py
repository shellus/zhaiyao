"""
信息提取器模块
基于 LangExtract 实现小说文本的结构化信息提取
"""

import os
import textwrap
from typing import List, Dict, Any, Optional
from loguru import logger
import langextract as lx


class NovelExtractor:
    """小说文本信息提取器"""
    
    def __init__(self, api_key: str, model_id: str = "gemini-2.5-flash"):
        """
        初始化提取器
        
        Args:
            api_key: Gemini API 密钥
            model_id: 使用的模型 ID
        """
        self.api_key = api_key
        self.model_id = model_id
        self.prompt = self._create_prompt()
        self.examples = self._create_examples()
        
        logger.info(f"初始化小说提取器，使用模型: {model_id}")
    
    def _create_prompt(self) -> str:
        """创建提取任务的提示词"""
        return textwrap.dedent("""\
            从小说文本中提取以下关键信息，按出现顺序进行提取：
            1. 人物角色 - 主要人物的姓名和基本信息
            2. 形象描写 - 人物的外貌、性格、特征描述
            3. 主要剧情 - 重要的故事情节和事件
            4. 写作手法 - 修辞手法、叙述技巧、文学技法
            5. 关键词 - 重要的概念、主题词汇、情感词汇
            
            提取规则：
            - 使用原文中的确切文本，不要改写或概括
            - 为每个提取项提供有意义的属性以增加上下文
            - 不要重复或重叠提取相同的文本片段
            - 优先提取具有文学价值和分析意义的内容
            """)
    
    def _create_examples(self) -> List[lx.data.ExampleData]:
        """创建提取示例"""
        return [
            lx.data.ExampleData(
                text="林黛玉年方十三四岁，身量苗条，举止言谈不俗。两弯似蹙非蹙罥烟眉，一双似喜非喜含情目。态生两靥之愁，娇袭一身之病。泪光点点，娇喘微微。闲静时如姣花照水，行动处似弱柳扶风。心较比干多一窍，病如西子胜三分。",
                extractions=[
                    lx.data.Extraction(
                        extraction_class="人物角色",
                        extraction_text="林黛玉",
                        attributes={"年龄": "十三四岁", "身份": "主要人物", "特征": "体弱多病"}
                    ),
                    lx.data.Extraction(
                        extraction_class="形象描写",
                        extraction_text="身量苗条，举止言谈不俗",
                        attributes={"描写类型": "整体形象", "人物": "林黛玉"}
                    ),
                    lx.data.Extraction(
                        extraction_class="形象描写",
                        extraction_text="两弯似蹙非蹙罥烟眉，一双似喜非喜含情目",
                        attributes={"描写类型": "面部特征", "人物": "林黛玉"}
                    ),
                    lx.data.Extraction(
                        extraction_class="写作手法",
                        extraction_text="闲静时如姣花照水，行动处似弱柳扶风",
                        attributes={"手法类型": "比喻", "效果": "形象生动"}
                    ),
                    lx.data.Extraction(
                        extraction_class="写作手法",
                        extraction_text="心较比干多一窍，病如西子胜三分",
                        attributes={"手法类型": "典故引用", "效果": "增强文学性"}
                    ),
                    lx.data.Extraction(
                        extraction_class="关键词",
                        extraction_text="娇袭一身之病",
                        attributes={"类型": "特征词汇", "情感色彩": "怜惜"}
                    ),
                ]
            )
        ]
    
    def extract_from_text(self, text: str, **kwargs) -> Optional[lx.data.AnnotatedDocument]:
        """
        从文本中提取信息
        
        Args:
            text: 要分析的文本
            **kwargs: 传递给 langextract 的额外参数
            
        Returns:
            提取结果，失败返回 None
        """
        try:
            # 设置默认参数
            default_params = {
                'extraction_passes': kwargs.get('extraction_passes', 2),
                'max_workers': kwargs.get('max_workers', 5),
                'max_char_buffer': kwargs.get('max_char_buffer', 2000),
            }
            
            logger.info(f"开始提取文本信息，长度: {len(text)} 字符")
            
            result = lx.extract(
                text_or_documents=text,
                prompt_description=self.prompt,
                examples=self.examples,
                model_id=self.model_id,
                api_key=self.api_key,
                **default_params
            )
            
            logger.info(f"提取完成，共提取 {len(result.extractions)} 个项目")
            return result
            
        except Exception as e:
            logger.error(f"文本提取失败: {e}")
            return None
    
    def extract_summary(self, extractions: List[lx.data.Extraction]) -> str:
        """
        从提取结果中生成简要摘要
        
        Args:
            extractions: 提取结果列表
            
        Returns:
            文本摘要
        """
        if not extractions:
            return "无法生成摘要"
        
        # 查找主要剧情相关的提取
        plot_extractions = [
            ext for ext in extractions 
            if ext.extraction_class in ["主要剧情", "剧情", "情节"]
        ]
        
        if plot_extractions:
            # 使用第一个剧情提取作为摘要基础
            summary_text = plot_extractions[0].extraction_text
        else:
            # 如果没有剧情，使用第一个提取
            summary_text = extractions[0].extraction_text
        
        # 清理和截断摘要
        summary = summary_text.strip()
        if len(summary) > 30:
            summary = summary[:30] + "..."
        
        return summary
