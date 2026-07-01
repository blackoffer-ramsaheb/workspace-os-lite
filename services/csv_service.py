"""CSV analytics service.

Provides summary statistics and querying capabilities for CSV files.
Never sends full CSV data to the LLM — only summaries and aggregations.
"""

import pandas as pd
from typing import Any
from config import settings
from utils.logger import get_logger
from utils.sanitizer import sanitize_path, truncate_text

logger = get_logger(__name__)


def read_csv_summary(file_path: str) -> dict[str, Any]:
    """Read a CSV file and return summary statistics.

    Memory-efficient: reads full file for stats but only
    sends summary data, never the full DataFrame.

    Args:
        file_path: Relative path to CSV within workspace.

    Returns:
        Dict with columns, row_count, dtypes, head, and describe.
    """
    target = sanitize_path(file_path, settings.WORKSPACE_DIR)

    if not target.exists():
        raise FileNotFoundError(f"Data file not found: {file_path}")

    logger.info("Reading data summary: %s", target)

    if target.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(target)
    else:
        df = pd.read_csv(target)

    # Build summary (never full data)
    head_records = df.head(5).to_dict(orient="records")
    describe = df.describe(include="all").to_dict()

    return {
        "file_path": str(file_path),
        "columns": list(df.columns),
        "row_count": len(df),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "head": head_records,
        "describe": {k: {sk: str(sv) for sk, sv in v.items()} for k, v in describe.items()},
    }


def query_csv(
    file_path: str,
    column: str,
    operation: str,
    value: str | None = None,
) -> dict[str, Any]:
    """Apply a pandas operation on a CSV column.

    Supported operations: sum, mean, max, min, count, unique, filter, sort.

    Args:
        file_path: Relative path to CSV within workspace.
        column: Column name to operate on.
        operation: One of the supported operations.
        value: Optional value for filter operations.

    Returns:
        Dict with operation, column, and result.
    """
    target = sanitize_path(file_path, settings.WORKSPACE_DIR)

    if not target.exists():
        raise FileNotFoundError(f"Data file not found: {file_path}")

    logger.info("Querying data: %s, column=%s, op=%s", target, column, operation)

    if target.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(target)
    else:
        df = pd.read_csv(target)

    if column not in df.columns:
        raise ValueError(
            f"Column '{column}' not found. Available: {list(df.columns)}"
        )

    operation = operation.lower().strip()
    result: Any

    if operation == "sum":
        result = str(df[column].sum())
    elif operation == "mean":
        result = str(df[column].mean())
    elif operation == "max":
        result = str(df[column].max())
    elif operation == "min":
        result = str(df[column].min())
    elif operation == "count":
        result = str(df[column].count())
    elif operation == "unique":
        unique_vals = df[column].unique().tolist()
        result = str(unique_vals[:50])  # Cap at 50 unique values
    elif operation == "filter":
        if value is None:
            raise ValueError("'value' is required for filter operation")
        filtered = df[df[column].astype(str) == str(value)]
        result = truncate_text(
            filtered.head(20).to_string(index=False)
        )
    elif operation == "sort":
        sorted_df = df.sort_values(by=column)
        result = truncate_text(
            sorted_df.head(20).to_string(index=False)
        )
    else:
        raise ValueError(
            f"Unsupported operation: '{operation}'. "
            f"Use: sum, mean, max, min, count, unique, filter, sort"
        )

    return {
        "file_path": str(file_path),
        "column": column,
        "operation": operation,
        "result": result,
    }
