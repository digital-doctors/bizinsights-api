import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Any

class DataAnalyzer:
    """Performs comprehensive business data analysis"""
    
    @staticmethod
    def analyze_file(file_path: str) -> Dict[str, Any]:
        """Analyze a business data file"""
        
        # Read file
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file_path.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file_path)
        else:
            raise ValueError("Unsupported file format")
        
        return DataAnalyzer.analyze_dataframe(df)
    
    @staticmethod
    def analyze_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze business data from a DataFrame"""
        
        analysis = {
            "metadata": {
                "total_records": len(df),
                "columns": list(df.columns),
                "date_range": None,
                "analyzed_at": datetime.now().isoformat()
            },
            "summary_statistics": {},
            "insights": {},
            "anomalies": [],
            "trends": {}
        }
        
        # Detect date column
        date_col = None
        for col in df.columns:
            if 'date' in col.lower() or 'time' in col.lower():
                try:
                    df[col] = pd.to_datetime(df[col])
                    date_col = col
                    break
                except:
                    continue
        
        if date_col:
            analysis["metadata"]["date_range"] = {
                "start": df[date_col].min().isoformat(),
                "end": df[date_col].max().isoformat()
            }
        
        # Detect amount/revenue column
        amount_col = None
        for col in df.columns:
            if any(term in col.lower() for term in ['amount', 'revenue', 'sales', 'price', 'total']):
                if pd.api.types.is_numeric_dtype(df[col]):
                    amount_col = col
                    break
        
        # Summary statistics
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            analysis["summary_statistics"][col] = {
                "mean": float(df[col].mean()),
                "median": float(df[col].median()),
                "std": float(df[col].std()),
                "min": float(df[col].min()),
                "max": float(df[col].max()),
                "total": float(df[col].sum())
            }
        
        # Revenue insights
        if amount_col:
            analysis["insights"]["revenue"] = {
                "total_revenue": float(df[amount_col].sum()),
                "average_transaction": float(df[amount_col].mean()),
                "highest_transaction": float(df[amount_col].max()),
                "lowest_transaction": float(df[amount_col].min())
            }
            
            # Anomaly detection
            mean = df[amount_col].mean()
            std = df[amount_col].std()
            anomalies = df[df[amount_col] > mean + 2*std]
            
            if len(anomalies) > 0:
                analysis["anomalies"] = [
                    {
                        "index": int(idx),
                        "value": float(row[amount_col]),
                        "deviation": float((row[amount_col] - mean) / std)
                    }
                    for idx, row in anomalies.head(5).iterrows()
                ]
        
        # Time-based trends
        if date_col and amount_col:
            df_sorted = df.sort_values(date_col)
            df_sorted['month'] = df_sorted[date_col].dt.to_period('M')
            monthly = df_sorted.groupby('month')[amount_col].agg(['sum', 'count', 'mean'])
            
            analysis["trends"]["monthly"] = {
                str(period): {
                    "total": float(row['sum']),
                    "count": int(row['count']),
                    "average": float(row['mean'])
                }
                for period, row in monthly.iterrows()
            }
            
            # Growth rate
            if len(monthly) > 1:
                first_month = monthly.iloc[0]['sum']
                last_month = monthly.iloc[-1]['sum']
                growth_rate = ((last_month - first_month) / first_month) * 100
                analysis["trends"]["growth_rate_percent"] = float(growth_rate)
        
        return analysis