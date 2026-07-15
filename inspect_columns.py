import pandas as pd
df = pd.read_csv("historical_data.csv", nrows=1000)
print("Side unique values:", df['Side'].unique())
print("Direction unique values:", df['Direction'].unique())
print("Crossed unique values:", df['Crossed'].unique())
print("Start Position unique values:", df['Start Position'].unique())
print("Null counts in columns:")
print(df.isnull().sum())
