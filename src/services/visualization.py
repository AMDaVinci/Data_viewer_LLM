import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

matplotlib.use("Agg")  # Для работы без GUI
import base64
import os
from io import BytesIO
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from src.config import settings


class VisualizationService:
    def __init__(self):
        os.makedirs(settings.directories.plot_dir, exist_ok=True)

        sns.set_theme(style="whitegrid")
        self.available_plot_types = [
            "scatter",
            "line",
            "bar",
            "histogram",
            "box",
            "violin",
            "heatmap",
            "pairplot",
            "correlation",
        ]

    def generate_plot_filename(self, user_id: int, plot_type: str) -> str:
        import time

        timestamp = int(time.time())
        return f"user_{user_id}_{plot_type}_{timestamp}.png"

    def plot_to_base64(self, fig: plt.Figure) -> str:
        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=100, bbox_inches="tight")
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode("utf-8")
        plt.close(fig)
        return f"data:image/png;base64,{img_str}"

    def save_plot(self, fig: plt.Figure, filename: str) -> str:
        filepath = os.path.join(settings.directories.plot_dir, filename)
        fig.savefig(filepath, dpi=100, bbox_inches="tight")
        plt.close(fig)
        return filepath

    def create_box_plot(
        self,
        df: pd.DataFrame,
        y_col: str,
        x_col: Optional[str] = None,
        hue_col: Optional[str] = None,
        title: str = "Box Plot",
        palette: str = "viridis",
    ) -> plt.Figure:
        fig, ax = plt.subplots(figsize=(10, 6))

        if x_col and hue_col:
            sns.boxplot(data=df, x=x_col, y=y_col, hue=hue_col, palette=palette, ax=ax)
        elif x_col:
            sns.boxplot(data=df, x=x_col, y=y_col, palette=palette, ax=ax)
        else:
            sns.boxplot(data=df[y_col], palette=palette, ax=ax)
            ax.set_ylabel(y_col)

        ax.set_title(title, fontsize=16, fontweight="bold")
        if x_col:
            ax.set_xlabel(x_col, fontsize=12)
        ax.set_ylabel(y_col if x_col else "", fontsize=12)
        ax.tick_params(axis="x", rotation=45)

        return fig

    def create_scatter_plot(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_col: str,
        hue_col: Optional[str] = None,
        title: str = "Scatter Plot",
        palette: str = "viridis",
    ) -> plt.Figure:
        fig, ax = plt.subplots(figsize=(10, 6))

        if hue_col and hue_col in df.columns:
            sns.scatterplot(
                data=df, x=x_col, y=y_col, hue=hue_col, palette=palette, ax=ax, s=100
            )
        else:
            sns.scatterplot(data=df, x=x_col, y=y_col, palette=palette, ax=ax, s=100)

        ax.set_title(title, fontsize=16, fontweight="bold")
        ax.set_xlabel(x_col, fontsize=12)
        ax.set_ylabel(y_col, fontsize=12)
        ax.legend(title=hue_col if hue_col else None)

        return fig

    def create_line_plot(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_col: str,
        hue_col: Optional[str] = None,
        title: str = "Line Plot",
        palette: str = "viridis",
    ) -> plt.Figure:
        """Создание line plot"""
        fig, ax = plt.subplots(figsize=(10, 6))

        if hue_col and hue_col in df.columns:
            sns.lineplot(
                data=df,
                x=x_col,
                y=y_col,
                hue=hue_col,
                palette=palette,
                ax=ax,
                marker="o",
            )
        else:
            sns.lineplot(data=df, x=x_col, y=y_col, palette=palette, ax=ax, marker="o")

        ax.set_title(title, fontsize=16, fontweight="bold")
        ax.set_xlabel(x_col, fontsize=12)
        ax.set_ylabel(y_col, fontsize=12)
        ax.legend(title=hue_col if hue_col else None)
        ax.grid(True, alpha=0.3)

        return fig

    def create_bar_plot(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_col: str,
        hue_col: Optional[str] = None,
        title: str = "Bar Plot",
        palette: str = "viridis",
    ) -> plt.Figure:
        """Создание bar plot"""
        fig, ax = plt.subplots(figsize=(10, 6))

        if hue_col and hue_col in df.columns:
            sns.barplot(data=df, x=x_col, y=y_col, hue=hue_col, palette=palette, ax=ax)
        else:
            sns.barplot(data=df, x=x_col, y=y_col, palette=palette, ax=ax)

        ax.set_title(title, fontsize=16, fontweight="bold")
        ax.set_xlabel(x_col, fontsize=12)
        ax.set_ylabel(y_col, fontsize=12)
        ax.tick_params(axis="x", rotation=45)

        return fig

    def create_histogram(
        self,
        df: pd.DataFrame,
        column: str,
        hue_col: Optional[str] = None,
        bins: int = 20,
        title: str = "Histogram",
        palette: str = "viridis",
    ) -> plt.Figure:
        fig, ax = plt.subplots(figsize=(10, 6))

        if hue_col and hue_col in df.columns:
            for value in df[hue_col].unique():
                subset = df[df[hue_col] == value]
                sns.histplot(subset[column], label=value, bins=bins, alpha=0.5, ax=ax)
            ax.legend(title=hue_col)
        else:
            sns.histplot(df[column], bins=bins, ax=ax)

        ax.set_title(title, fontsize=16, fontweight="bold")
        ax.set_xlabel(column, fontsize=12)
        ax.set_ylabel("Frequency", fontsize=12)

        return fig

    def create_heatmap(
        self,
        df: pd.DataFrame,
        title: str = "Correlation Heatmap",
        cmap: str = "coolwarm",
    ) -> plt.Figure:
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) < 2:
            raise ValueError("Need at least 2 numeric columns for heatmap")

        corr_matrix = df[numeric_cols].corr()

        fig, ax = plt.subplots(figsize=(12, 8))
        sns.heatmap(
            corr_matrix,
            annot=True,
            fmt=".2f",
            cmap=cmap,
            center=0,
            ax=ax,
            square=True,
            linewidths=0.5,
        )

        ax.set_title(title, fontsize=16, fontweight="bold")

        return fig

    def create_pairplot(
        self, df: pd.DataFrame, hue_col: Optional[str] = None, title: str = "Pair Plot"
    ) -> plt.Figure:
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) < 2:
            raise ValueError("Need at least 2 numeric columns for pairplot")

        if len(numeric_cols) > 5:
            numeric_cols = numeric_cols[:5]

        pairplot_df = df[numeric_cols.tolist() + ([hue_col] if hue_col else [])]

        g = sns.pairplot(
            pairplot_df, hue=hue_col if hue_col else None, diag_kind="kde", corner=False
        )
        g.fig.suptitle(title, y=1.02, fontsize=16, fontweight="bold")

        return g.fig

    def create_plot(
        self, df: pd.DataFrame, plot_type: str, config: Dict[str, Any]
    ) -> Tuple[plt.Figure, Dict[str, Any]]:
        """Основной метод создания графиков"""

        if plot_type not in self.available_plot_types:
            raise ValueError(
                f"Unsupported plot type. Available: {self.available_plot_types}"
            )

        # Валидация данных
        numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_columns = df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()

        plot_info = {
            "plot_type": plot_type,
            "available_numeric_columns": numeric_columns,
            "available_categorical_columns": categorical_columns,
            "data_shape": df.shape,
        }

        # Создание графика в зависимости от типа
        if plot_type == "scatter":
            if not all(
                col in df.columns
                for col in [config.get("x_column"), config.get("y_column")]
            ):
                raise ValueError("Need x_column and y_column for scatter plot")
            fig = self.create_scatter_plot(
                df,
                config["x_column"],
                config["y_column"],
                config.get("hue_column"),
                config.get("title", "Scatter Plot"),
                config.get("palette", "viridis"),
            )

        elif plot_type == "line":
            if not all(
                col in df.columns
                for col in [config.get("x_column"), config.get("y_column")]
            ):
                raise ValueError("Need x_column and y_column for line plot")
            fig = self.create_line_plot(
                df,
                config["x_column"],
                config["y_column"],
                config.get("hue_column"),
                config.get("title", "Line Plot"),
                config.get("palette", "viridis"),
            )

        elif plot_type == "bar":
            if not all(
                col in df.columns
                for col in [config.get("x_column"), config.get("y_column")]
            ):
                raise ValueError("Need x_column and y_column for bar plot")
            fig = self.create_bar_plot(
                df,
                config["x_column"],
                config["y_column"],
                config.get("hue_column"),
                config.get("title", "Bar Plot"),
                config.get("palette", "viridis"),
            )

        elif plot_type == "histogram":
            if config.get("x_column") not in df.columns:
                raise ValueError("Need x_column for histogram")
            fig = self.create_histogram(
                df,
                config["x_column"],
                config.get("hue_column"),
                config.get("bins", 20),
                config.get("title", "Histogram"),
                config.get("palette", "viridis"),
            )

        elif plot_type == "box":
            if config.get("y_column") not in df.columns:
                raise ValueError("Need y_column for box plot")
            fig = self.create_box_plot(
                df,
                config.get("x_column"),
                config["y_column"],
                config.get("hue_column"),
                config.get("title", "Box Plot"),
                config.get("palette", "viridis"),
            )

        elif plot_type == "heatmap":
            fig = self.create_heatmap(
                df,
                config.get("title", "Correlation Heatmap"),
                config.get("cmap", "coolwarm"),
            )

        elif plot_type == "pairplot":
            fig = self.create_pairplot(
                df, config.get("hue_column"), config.get("title", "Pair Plot")
            )

        elif plot_type == "correlation":
            fig = self.create_heatmap(
                df,
                config.get("title", "Correlation Matrix"),
                config.get("cmap", "coolwarm"),
            )

        return fig, plot_info

    def generate_multiple_plots(
        self, df: pd.DataFrame, plots_config: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Генерация нескольких графиков"""
        results = []

        for i, config in enumerate(plots_config):
            try:
                plot_type = config.get("plot_type", "scatter")
                fig, plot_info = self.create_plot(df, plot_type, config)

                # Конвертируем в base64
                plot_base64 = self.plot_to_base64(fig)

                results.append(
                    {
                        "plot_index": i,
                        "plot_type": plot_type,
                        "plot_base64": plot_base64,
                        "config": config,
                        "success": True,
                    }
                )

            except Exception as e:
                results.append(
                    {
                        "plot_index": i,
                        "plot_type": config.get("plot_type"),
                        "error": str(e),
                        "config": config,
                        "success": False,
                    }
                )

        return {
            "total_plots": len(plots_config),
            "successful_plots": sum(1 for r in results if r["success"]),
            "plots": results,
        }

    def get_data_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Получение сводки по данным для рекомендаций графиков"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

        recommendations = []

        # Рекомендации на основе данных
        if len(numeric_cols) >= 2:
            recommendations.append(
                {
                    "plot_type": "scatter",
                    "reason": "Имеются числовые колонки для сравнения",
                    "suggested_columns": numeric_cols[:2],
                }
            )

            recommendations.append(
                {
                    "plot_type": "correlation",
                    "reason": "Можно проанализировать корреляции между числовыми колонками",
                    "suggested_columns": numeric_cols,
                }
            )

        if len(numeric_cols) >= 1 and len(cat_cols) >= 1:
            recommendations.append(
                {
                    "plot_type": "box",
                    "reason": "Можно сравнить распределение числовых данных по категориям",
                    "suggested_x": cat_cols[0],
                    "suggested_y": numeric_cols[0],
                }
            )

        if len(numeric_cols) >= 1:
            recommendations.append(
                {
                    "plot_type": "histogram",
                    "reason": "Можно увидеть распределение числовых данных",
                    "suggested_column": numeric_cols[0],
                }
            )

        return {
            "numeric_columns": numeric_cols,
            "categorical_columns": cat_cols,
            "row_count": len(df),
            "column_count": len(df.columns),
            "recommendations": recommendations,
        }
