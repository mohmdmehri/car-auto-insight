import os
import pandas as pd
from sqlalchemy.engine import create_engine


def load_csv_files(dir_path):
    data_csv_files = {}
    for csv_file in os.listdir(dir_path):
        file_name = csv_file.split(".csv")[0]
        data_csv_files[file_name] = pd.read_csv(dir_path / csv_file)
        print(f"\033[92mFile {file_name} Loaded Successfully!\033[0m")
    return data_csv_files


def df_save(df, file_name, dir_path):
    if f"{file_name}.csv" in os.listdir(dir_path):
        df.to_csv(f"{dir_path}/{file_name}.csv", mode="a", header=False, index=False)
    else:
        df.to_csv(f"{dir_path}/{file_name}.csv", index=False)

def save_df_to_db(dfs, table_name, engine):
    # table_name = "olist"
    # Step 2: Load dataFrame into PostgreSQL
    for name, df in dfs.items():
        if name == 'df_car':
            df.to_sql(table_name, engine, if_exists="replace", index=False)
            print(
                f"Data Frame \033[101m\033[97m {table_name} \033[0m loaded with {name} successfully!"
            )