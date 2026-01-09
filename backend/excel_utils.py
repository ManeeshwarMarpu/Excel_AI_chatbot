def map_columns(header_row):
    return {str(col).strip(): idx for idx, col in enumerate(header_row)}
