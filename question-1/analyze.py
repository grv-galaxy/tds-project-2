import pandas as pd
import numpy as np

# Load datasets
recharges_df = pd.read_csv('recharges.csv')
dealer_log_df = pd.read_csv('dealer_import_log.csv')

print("--- Recharges Info ---")
print(recharges_df.info())
print("\n--- Recharges Head ---")
print(recharges_df.head(10))

print("\n--- Dealer Log Info ---")
print(dealer_log_df.head(10))
