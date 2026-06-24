import boto3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

class DataLakePipeline:
    def __init__(self):
        self.s3_client = boto3.client('s3')
        self.bucket_name = 'data-lake-demo'
        print("Data Lake Pipeline Initialized")
    
    def create_sample_data(self):
        print("\nSTEP 1: Creating sample data...")
        
        dates = pd.date_range(start='2026-01-01', end='2026-06-24', freq='D')
        
        data = {
            'date': dates,
            'user_id': np.random.randint(1, 1000, len(dates)),
            'product': np.random.choice(['Product_A', 'Product_B', 'Product_C'], len(dates)),
            'quantity': np.random.randint(1, 20, len(dates)),
            'price': np.random.uniform(10, 500, len(dates))
        }
        
        df = pd.DataFrame(data)
        df['revenue'] = df['quantity'] * df['price']
        
        print(f"Created {len(df)} records")
        print(df.head())
        
        return df
    
    def validate_data(self, df):
        print("\nSTEP 2: Validating data...")
        
        null_count = df.isnull().sum().sum()
        print(f"Null values: {null_count}")
        
        df = df.dropna()
        df['price'] = df['price'].clip(lower=0, upper=10000)
        df['quantity'] = df['quantity'].clip(lower=1, upper=1000)
        
        print(f"Validation complete. Valid records: {len(df)}")
        
        return df
    
    def organize_data_lake(self, df):
        print("\nSTEP 3: Organizing data lake structure...")
        
        raw_layer = {
            'layer': 'raw',
            'description': 'Original unprocessed data',
            'records': len(df)
        }
        
        processed_layer = {
            'layer': 'processed',
            'description': 'Cleaned and validated data',
            'transformations': ['null_removal', 'type_validation', 'outlier_clipping']
        }
        
        analytics_layer = df.groupby('product').agg({
            'revenue': ['sum', 'mean', 'count'],
            'quantity': 'sum'
        }).round(2)
        
        print("Data Lake Layers:")
        print(f"  Raw: {raw_layer['records']} records")
        print(f"  Processed: Cleaned data")
        print(f"  Analytics Layer (by product):")
        print(analytics_layer)
        
        return raw_layer, processed_layer, analytics_layer
    
    def save_to_local(self, df, processed_df, analytics_df):
        print("\nSTEP 4: Saving to local storage (simulating S3)...")
        
        os.makedirs('data_lake/raw', exist_ok=True)
        os.makedirs('data_lake/processed', exist_ok=True)
        os.makedirs('data_lake/analytics', exist_ok=True)
        
        df.to_csv('data_lake/raw/raw_data.csv', index=False)
        processed_df.to_csv('data_lake/processed/processed_data.csv', index=False)
        analytics_df.to_csv('data_lake/analytics/analytics_summary.csv')
        
        print("Files saved:")
        print("  - data_lake/raw/raw_data.csv")
        print("  - data_lake/processed/processed_data.csv")
        print("  - data_lake/analytics/analytics_summary.csv")
    
    def generate_metadata(self):
        print("\nSTEP 5: Generating metadata...")
        
        metadata = {
            'pipeline_name': 'Data Lake ETL',
            'timestamp': datetime.now().isoformat(),
            'version': '1.0',
            'layers': {
                'raw': {
                    'location': 's3://data-lake-demo/raw/',
                    'format': 'csv',
                    'retention': '1 year'
                },
                'processed': {
                    'location': 's3://data-lake-demo/processed/',
                    'format': 'csv',
                    'retention': '2 years',
                    'quality_checks': ['null_removal', 'type_validation']
                },
                'analytics': {
                    'location': 's3://data-lake-demo/analytics/',
                    'format': 'csv',
                    'sla': '99.9%'
                }
            }
        }
        
        with open('data_lake_metadata.json', 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print("Metadata generated: data_lake_metadata.json")
        return metadata
    
    def quality_report(self, df):
        print("\nSTEP 6: Data Quality Report...")
        
        report = {
            'total_records': len(df),
            'null_values': df.isnull().sum().sum(),
            'duplicate_rows': df.duplicated().sum(),
            'data_quality_score': round((1 - (df.isnull().sum().sum() / (len(df) * len(df.columns)))) * 100, 2),
            'processing_timestamp': datetime.now().isoformat()
        }
        
        print(f"Total records: {report['total_records']}")
        print(f"Null values: {report['null_values']}")
        print(f"Duplicates: {report['duplicate_rows']}")
        print(f"Data quality score: {report['data_quality_score']}%")
        
        return report

def main():
    print("="*60)
    print("AWS S3 DATA LAKE PIPELINE")
    print("="*60)
    
    pipeline = DataLakePipeline()
    
    df = pipeline.create_sample_data()
    processed_df = pipeline.validate_data(df)
    raw_layer, processed_layer, analytics_df = pipeline.organize_data_lake(processed_df)
    pipeline.save_to_local(df, processed_df, analytics_df)
    metadata = pipeline.generate_metadata()
    quality_report = pipeline.quality_report(processed_df)
    
    print("\n" + "="*60)
    print("DATA LAKE PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*60)

if __name__ == "__main__":
    main()