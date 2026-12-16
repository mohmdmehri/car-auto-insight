import pandas as pd
import numpy as np


def insert_empty_rows(df, df_cars_to_be_nullified):
    indices_to_be_nullified = []
    empty_row = pd.DataFrame([{col: np.nan for col in df}])
    already_empty_indices = list(df[df["token"].isnull()].index)
    for ind in list(df_cars_to_be_nullified["Row ID"]):
        if ind not in already_empty_indices:
            indices_to_be_nullified.append(ind)
    while len(indices_to_be_nullified) != 0:
        ind = indices_to_be_nullified[0]
        df = pd.concat([df.iloc[:ind], empty_row, df.iloc[ind:]], ignore_index=True)
        indices_to_be_nullified.remove(indices_to_be_nullified[0])
    return df, indices_to_be_nullified
