"""
AI client for natural language to SQL conversion and data analysis
"""

import json
import httpx
from typing import Dict, Any, Optional, List
from loguru import logger

from ..common.config import settings


class AIClient:
    """AI客户端，用于自然语言到SQL的转换和数据分析"""
    
    def __init__(self):
        self.api_key = settings.ai.api_key
        self.base_url = settings.ai.base_url
        self.model = settings.ai.model
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def generate_sql(self, question: str, schema_info: Optional[Dict] = None) -> Dict[str, Any]:
        """
        根据自然语言问题生成SQL查询
        
        Args:
            question: 用户的自然语言问题
            schema_info: 数据库schema信息
            
        Returns:
            Dict包含生成的SQL和相关信息
        """
        if not self.api_key:
            return {
                "success": False,
                "error": "OpenAI API key not configured"
            }
        
        try:
            # 构建系统提示
            system_prompt = self._build_sql_generation_prompt(schema_info)
            
            # 构建用户消息
            user_message = f"请根据以下问题生成SQL查询：\n{question}"
            
            # 调用OpenAI API
            response = await self._call_openai_api([
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ])
            
            if response["success"]:
                sql_content = response["content"]
                
                # 尝试提取SQL语句
                sql_query = self._extract_sql_from_response(sql_content)
                
                return {
                    "success": True,
                    "sql": sql_query,
                    "explanation": sql_content,
                    "question": question
                }
            else:
                return {
                    "success": False,
                    "error": response["error"],
                    "question": question
                }
        
        except Exception as e:
            logger.error(f"Error generating SQL: {e}")
            return {
                "success": False,
                "error": str(e),
                "question": question
            }
    
    async def analyze_data(self, query_result: Dict[str, Any], original_question: str) -> Dict[str, Any]:
        """
        分析查询结果并生成用户友好的回答
        
        Args:
            query_result: SQL查询结果
            original_question: 原始用户问题
            
        Returns:
            Dict包含分析结果和回答
        """
        if not self.api_key:
            return {
                "success": False,
                "error": "OpenAI API key not configured"
            }
        
        try:
            # 构建分析提示
            system_prompt = self._build_analysis_prompt()
            
            # 构建用户消息
            user_message = f"""
原始问题：{original_question}

查询结果：
{json.dumps(query_result, indent=2, ensure_ascii=False, default=str)}

请分析这个查询结果，并用中文回答用户的问题。
"""
            
            # 调用OpenAI API
            response = await self._call_openai_api([
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ])
            
            if response["success"]:
                return {
                    "success": True,
                    "analysis": response["content"],
                    "original_question": original_question,
                    "data_summary": self._summarize_data(query_result)
                }
            else:
                return {
                    "success": False,
                    "error": response["error"],
                    "original_question": original_question
                }
        
        except Exception as e:
            logger.error(f"Error analyzing data: {e}")
            return {
                "success": False,
                "error": str(e),
                "original_question": original_question
            }
    
    def _build_sql_generation_prompt(self, schema_info: Optional[Dict] = None) -> str:
        """构建SQL生成的系统提示"""
        base_prompt = """你是一个专业的SQL查询生成助手。你的任务是根据用户的自然语言问题生成准确的SQL Server查询语句。

请遵循以下规则：
1. 只生成SELECT查询语句，不要生成INSERT、UPDATE、DELETE等修改数据的语句
2. 使用标准的SQL Server语法
3. 确保查询语句的安全性，避免SQL注入
4. 如果问题不够明确，请生成最合理的查询
5. 在回答中包含SQL语句和简要说明

输出格式：
```sql
-- 查询说明
SELECT语句
```

然后提供查询的解释。"""
        
        if schema_info:
            schema_text = f"\n\n数据库结构信息：\n{json.dumps(schema_info, indent=2, ensure_ascii=False)}"
            base_prompt += schema_text
        
        return base_prompt
    
    def _build_analysis_prompt(self) -> str:
        """构建数据分析的系统提示"""
        return """你是一个专业的数据分析师。你的任务是分析SQL查询结果，并用清晰、易懂的中文回答用户的问题。

请遵循以下规则：
1. 用中文回答，语言要通俗易懂
2. 重点关注数据中的关键信息和趋势
3. 如果数据量大，提供摘要和重点
4. 如果没有找到数据，说明可能的原因
5. 提供有价值的洞察和建议

回答格式：
1. 直接回答用户的问题
2. 提供数据的关键发现
3. 如果适用，给出建议或下一步行动"""
    
    def _extract_sql_from_response(self, response: str) -> str:
        """从AI响应中提取SQL语句"""
        # 查找SQL代码块
        import re
        
        # 匹配```sql...```格式
        sql_match = re.search(r'```sql\s*(.*?)\s*```', response, re.DOTALL | re.IGNORECASE)
        if sql_match:
            return sql_match.group(1).strip()
        
        # 匹配```...```格式
        code_match = re.search(r'```\s*(.*?)\s*```', response, re.DOTALL)
        if code_match:
            return code_match.group(1).strip()
        
        # 如果没有代码块，查找SELECT语句
        select_match = re.search(r'(SELECT\s+.*?)(?:\n\n|\Z)', response, re.DOTALL | re.IGNORECASE)
        if select_match:
            return select_match.group(1).strip()
        
        # 如果都没找到，返回原始响应
        return response.strip()
    
    def _summarize_data(self, query_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成数据摘要"""
        if not query_result.get("success", False):
            return {"error": "Query failed"}
        
        rows = query_result.get("rows", [])
        columns = query_result.get("columns", [])
        
        return {
            "total_rows": len(rows),
            "total_columns": len(columns),
            "columns": columns,
            "sample_data": rows[:5] if rows else []  # 前5行作为样本
        }
    
    async def _call_openai_api(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """调用OpenAI API"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.1,
                "max_tokens": 2000
            }
            
            response = await self.client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data
            )
            
            if response.status_code == 200:
                result = await response.json()
                content = result["choices"][0]["message"]["content"]
                return {
                    "success": True,
                    "content": content
                }
            else:
                error_msg = f"API request failed with status {response.status_code}: {response.text}"
                logger.error(error_msg)
                return {
                    "success": False,
                    "error": error_msg
                }
        
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def close(self):
        """关闭HTTP客户端"""
        await self.client.aclose()


# 全局AI客户端实例
ai_client = AIClient()