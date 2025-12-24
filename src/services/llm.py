import json
from typing import Any, Dict
from ollama import AsyncClient

from src.config import settings


class OllamaService:
    def __init__(self):
        self.host = settings.llm.host
        self.model = settings.llm.model
        self.headers = {"Authorization": "Bearer " + settings.llm.api_key}

    async def generate_response(self, prompt: str) -> str:
        """Send prompt to Ollama and get response"""
        try:
            client = AsyncClient(host=self.host, headers=self.headers)
            message = {"role": "user", "content": prompt}

            response = await client.chat(model=self.model, messages=[message])
            result = response["message"]["content"]
            return result
        except Exception as e:
            return f"Error connecting to Ollama: {str(e)}"

    async def analyze_data(self, df_info: Dict[str, Any], user_prompt: str) -> str:
        """Analyze data using LLM"""
        prompt = f"""
        Analyze this dataset based on the user's question.

        Dataset info:
        - Shape: {df_info.get("shape")}
        - Columns: {df_info.get("columns")}
        - Data types: {json.dumps(df_info.get("dtypes"), indent=2)}
        - Sample data: {json.dumps(df_info.get("sample_data"), indent=2)}

        User question: {user_prompt}

        Provide a detailed analysis including:
        1. Key findings
        2. Patterns and trends
        3. Anomalies or issues
        4. Recommendations
        """

        return await self.generate_response(prompt)
