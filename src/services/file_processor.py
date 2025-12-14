import json
from typing import Any, Dict

import pandas as pd


class FileProcessor:
    @staticmethod
    def read_file(file_path: str, file_type: str) -> pd.DataFrame:
        """Read file based on type"""
        try:
            if file_type == "csv":
                df = pd.read_csv(file_path)
            elif file_type == "xlsx":
                df = pd.read_excel(file_path)
            elif file_type == "json":
                df = pd.read_json(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")

            return df
        except Exception as e:
            raise Exception(f"Error reading file: {str(e)}")

    @staticmethod
    def get_file_info(df: pd.DataFrame) -> Dict[str, Any]:
        """Get basic information about the dataframe"""
        return {
            "shape": df.shape,
            "columns": df.columns.tolist(),
            "dtypes": df.dtypes.astype(str).to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "sample_data": df.head(5).to_dict(orient="records"),
        }

    @staticmethod
    def generate_prompt_from_data(df: pd.DataFrame, user_prompt: str) -> str:
        """Generate a prompt for LLM based on data and user question"""
        data_info = FileProcessor.get_file_info(df)

        prompt = f"""
        You are a data analyst. Analyze the following data and answer the user's question.

        DATA INFORMATION:
        - Shape: {data_info["shape"]}
        - Columns: {data_info["columns"]}
        - Data types: {data_info["dtypes"]}
        - Missing values: {data_info["missing_values"]}

        SAMPLE DATA (first 5 rows):
        {json.dumps(data_info["sample_data"], indent=2)}

        USER QUESTION: {user_prompt}

        Please provide:
        1. A clear answer to the question
        2. Relevant insights from the data
        3. Any patterns or anomalies you notice
        4. Recommendations if applicable

        Answer:
        """

        return prompt
