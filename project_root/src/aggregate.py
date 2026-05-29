import pandas as pd


def make_matrix(df, rows, columns):
    matrix = (
        df.groupby([rows, columns])
        .size()
        .unstack(fill_value=0)
        .astype(int)
    )

    matrix["TOTAL"] = matrix.sum(axis=1)
    matrix.loc["TOTAL"] = matrix.sum(axis=0)

    return matrix