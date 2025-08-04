"""
Utility functions for displaying and formatting data.
"""
import pandas as pd

def setup_pandas_display():
    """
    Configure pandas display options for better readability of results.
    """
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 1000)
