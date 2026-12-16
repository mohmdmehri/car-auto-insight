def outlier_detection(df_cars, manufacture):
    df = df_cars[(df_cars["Manufactures"] == manufacture)]
    q1, q3 = df["Price"].quantile([0.25, 0.75])
    IQR = q3 - q1
    LB = q1 - 1.5 * IQR
    HB = q3 + 1.5 * IQR
    row_indices = df[(df["Price"] < LB) | (df["Price"] > HB)]["Price"].keys()
    df_cars = df_cars.drop(list(row_indices), axis=0).reset_index(drop=True)
    return df_cars
