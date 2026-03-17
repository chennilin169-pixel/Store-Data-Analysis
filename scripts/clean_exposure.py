import pandas as pd
import yaml
import os

def load_config(config_path):
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def clean_exposure(input_path, output_path):
    print(f"Cleaning exposure data from {input_path}...")
    # TODO: Implement cleaning logic
    # 1. Load data
    # 2. Apply column aliases
    # 3. Apply store aliases
    # 4. Apply cleaning rules
    # 5. Save to output_path
    print(f"Saved cleaned data to {output_path}")

if __name__ == "__main__":
    print("Run this script to clean exposure data.")
