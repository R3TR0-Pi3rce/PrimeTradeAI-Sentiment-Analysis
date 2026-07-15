import pandas as pd
import os

def inspect_file(filepath):
    print(f"=== Inspecting {os.path.basename(filepath)} ===")
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return
    
    # Print size
    size_mb = os.path.getsize(filepath) / (1024 * 1024)
    print(f"File Size: {size_mb:.2f} MB")
    
    # Try reading first few lines or load with pandas
    try:
        # For very large files, read only a sample first
        df_sample = pd.read_csv(filepath, nrows=5)
        print("Columns:")
        print(df_sample.columns.tolist())
        print("\nFirst 3 rows:")
        print(df_sample.head(3))
        
        # Read total rows (approximate or exact)
        df_full_shape = pd.read_csv(filepath, usecols=[df_sample.columns[0]])
        print(f"\nTotal Rows: {len(df_full_shape)}")
    except Exception as e:
        print(f"Error reading file: {e}")
    print("\n" + "="*40 + "\n")

if __name__ == "__main__":
    inspect_file("fear_greed_index.csv")
    inspect_file("historical_data.csv")
