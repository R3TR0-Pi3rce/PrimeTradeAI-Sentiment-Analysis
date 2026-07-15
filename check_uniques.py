import pandas as pd
df = pd.read_csv("historical_data.csv", nrows=1000)
print("Side uniques:", df['Side'].unique().tolist())
print("Direction uniques:", df['Direction'].unique().tolist())
print("Crossed uniques:", df['Crossed'].unique().tolist())
