from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import numpy as np

def run_regression_prediction(excel_data, target_col_idx, feature_col_idxs):
    data = excel_data[1:]  # skip header

    X = []
    y = []

    for row in data:
        try:
            X.append([float(row[i]) for i in feature_col_idxs])
            y.append(float(row[target_col_idx]))
        except:
            continue

    X = np.array(X)
    y = np.array(y)

    model = LinearRegression()
    model.fit(X, y)

    prediction = model.predict([X[-1]])[0]
    confidence = r2_score(y, model.predict(X))

    return {
        "predicted_value": prediction,
        "confidence": max(0.0, min(confidence, 1.0))  # clamp 0–1
    }
