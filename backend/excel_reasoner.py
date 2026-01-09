def analyze_excel_data(excel_data):
    """
    excel_data = [[8, 9, 11, 17]]
    """
    flat = [x for row in excel_data for x in row if isinstance(x, (int, float))]
    diffs = [flat[i+1] - flat[i] for i in range(len(flat)-1)]

    return {
        "values": flat,
        "differences": diffs
    }
