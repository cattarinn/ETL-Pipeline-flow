import pandas as pd

def load_reference_table(file_path: str) -> pd.DataFrame:

    if file_path.endswith((".xls", ".xlsx")):
        return pd.read_excel(file_path, dtype=str)
    elif file_path.endswith(".csv"):
        return pd.read_csv(file_path, dtype=str)
    else:
        raise ValueError(f"Unsupported file type: {file_path}")


def normalize_column(df: pd.DataFrame, col: str, reference: pd.DataFrame, ref_col_raw: str, ref_col_norm: str,
                     unmapped_output: str, empty_values=None) -> pd.DataFrame:

    df = df.copy()
    if empty_values is None:
        empty_values = ["", "0"]

    if col not in df.columns:
        return df

    df = df.merge(reference[[ref_col_raw, ref_col_norm]], how='left',
                  left_on=col, right_on=ref_col_raw)

    df[col + "_norm"] = df[ref_col_norm]

    mask_unmapped = df[col].notna() & ~df[col].astype(str).str.strip().isin(empty_values) & df[ref_col_norm].isna()
    df.loc[mask_unmapped, col + "_norm"] = "__UNMAPPED__"

    unmapped = df.loc[mask_unmapped, col].drop_duplicates()
    if not unmapped.empty:
        unmapped.to_excel(unmapped_output, index=False)

    df = df.drop(columns=[ref_col_raw, ref_col_norm], errors='ignore')

    return df
