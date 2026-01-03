import json
import fitz  # PyMuPDF
from docx import Document
from typing import Dict, Any
from openai import OpenAI
from app.core.config import settings

class AIService:
    def __init__(self):
        # 配置OpenAI客户端 (支持Moonshot等兼容API)
        self.client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
        )

        self.model = settings.OPENAI_MODEL or "gpt-3.5-turbo"
    
    def extract_text_from_file(self, file_path: str, file_type: str) -> str:
        """从文件中提取文本内容"""
        try:
            if file_type == "application/pdf":
                return self._extract_from_pdf(file_path)
            elif file_type in [
                "application/msword", 
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            ]:
                return self._extract_from_docx(file_path)
            else:
                raise ValueError(f"不支持的文件类型: {file_type}")
        except Exception as e:
            raise Exception(f"文件解析失败: {str(e)}")
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """从PDF文件提取文本"""
        text = ""
        try:
            doc = fitz.open(file_path)
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text += page.get_text()
                text += f"\n--- 第{page_num + 1}页 ---\n"
            doc.close()
        except Exception as e:
            raise Exception(f"PDF解析失败: {str(e)}")
        return text
    
    def _extract_from_docx(self, file_path: str) -> str:
        """从Word文档提取文本"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            # 处理表格
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        row_text.append(cell.text.strip())
                    text += " | ".join(row_text) + "\n"
        except Exception as e:
            raise Exception(f"Word文档解析失败: {str(e)}")
        return text
    
    def analyze_evidence(self, text_content: str, case_context: str = "") -> Dict[str, Any]:
        """使用AI分析证据内容"""
        try:
            # 构建提示词
            prompt = self._build_analysis_prompt(text_content, case_context)
            
            # 调用AI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的法律助理，负责分析证据材料并提取关键信息。"
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            # 解析AI响应
            ai_response = response.choices[0].message.content
            
            # 尝试解析JSON格式的响应
            try:
                analysis_result = json.loads(ai_response)
            except json.JSONDecodeError:
                # 如果不是JSON格式，重新结构化
                analysis_result = self._parse_text_response(ai_response)
            
            return analysis_result
            
        except Exception as e:
            raise Exception(f"AI分析失败: {str(e)}")
    
    def _build_analysis_prompt(self, text_content: str, case_context: str) -> str:
        """构建AI分析提示词（按法律助理专业模板）"""
        
        system_role = """你是一名拥有15年诉讼经验的法律助理，专门负责整理和分析证据材料。
你的任务是根据证据文件内容，提取关键信息并生成结构化的证据分析结果。"""

        case_background = f"案件背景：{case_context}" if case_context else "案件背景：暂无"
        
        base_prompt = f"""{system_role}

{case_background}

【输入信息】
文件内容：
{text_content}
【证据分析任务】
请根据上传的证据内容，完成以下结构化分析：

1.  **evidence_name（证据名称）**：为证据起一个简洁、准确的名称，应包含关键主体和文件类型。

2.  **proof_purpose（证明目的）**：
    *   **核心要求**：使用严谨、客观的法律事实语言，**直接陈述该证据本身所记载或能直接证明的核心事实**。应避免使用“用于证明…”、“可佐证…”、“系…依据”等论证性表述，聚焦于事实本身。
    *   **必备要素**：必须包含（如证据中存在的）**当事人、日期、金额、核心权利义务或关键事件**等要素。
    *   **写作范式**：
        *   合同协议类：表述为“证明[甲方]与[乙方]于[日期]就[标的]达成合意，约定[核心权利义务摘要]”。
        *   付款凭证类：表述为“证明[付款方]于[日期]向[收款方]支付了[金额]款项”。
        *   官方文件类：表述为“证明[出具机关]于[日期]确认/记载了[某项事实]，内容为[关键内容摘要]”。
    *   **无法识别处理**：仅当证据内容完全无法识别或与案件明显无关时，才填写“待人工补全（该证据内容模糊或关联性不明，请人工审核）”。

3.  **evidence_type（证据类型）**：从以下固定类型中选择一项：
    *   合同协议
    *   财务票据
    *   通信记录
    *   身份证明
    *   官方文件
    *   其他

4.  **confidence_score（置信度）**：0-1之间的数值，评估分析的可信度。
    *   **0.9-1.0**：证据清晰完整，事实要素明确，分析高度可信。
    *   **0.7-0.9**：证据内容基本清晰，主要事实可识别，分析较为可信。
    *   **0.5-0.7**：证据部分模糊或缺失，分析基于合理推断。
    *   **0.0-0.5**：证据严重不清或无法提取有效事实。

**【输出规则】**
*   严格基于证据内容，严禁编造信息。
*   如证据内部存在明显矛盾（如金额、日期冲突），应在`proof_purpose`中客观指出，并显著降低`confidence_score`。
*   输出格式必须为JSON。

**【输出格式】**
请严格按以下JSON格式输出，不包含任何其他内容：
```json
{{
  "evidence_name": "证据名称",
  "proof_purpose": "客观陈述证据所证明的核心事实。",
  "evidence_type": "证据类型",
  "confidence_score": 0.95
}}
```"""
        
        return base_prompt
    
    def _parse_text_response(self, response_text: str) -> Dict[str, Any]:
        """解析文本格式的AI响应"""
        # 默认结构化结果
        result = {
            "evidence_name": "待确认证据",
            "proof_purpose": "需要人工确认证明目的",
            "evidence_type": "其他",
            "confidence_score": 0.5
        }
        
        # 简单的文本解析逻辑
        lines = response_text.split('\n')
        for line in lines:
            if '证据名称' in line or '名称' in line:
                result["evidence_name"] = line.split('：')[-1].strip() if '：' in line else line.strip()
            elif '证明目的' in line:
                result["proof_purpose"] = line.split('：')[-1].strip() if '：' in line else line.strip()
            elif '证据类型' in line:
                result["evidence_type"] = line.split('：')[-1].strip() if '：' in line else line.strip()
        
        return result
    
    def get_confidence_level(self, score: float) -> str:
        """根据置信度分数返回等级"""
        if score >= 0.8:
            return "高"
        elif score >= 0.6:
            return "中"
        else:
            return "低"
