"""Frozen CPU experiment. This is the only module that reads the test rows."""
import datetime
import hashlib
import json
import math
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from split import partition

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data/churn.csv'
EXPECTED = '6e1fe14a709655ae9952d16d6ed98ca22fa08d7d647d98099b624f853f61cb03'
FEATURES = ['Age', 'Gender', 'Tenure', 'MonthlyCharges', 'Contract', 'PaymentMethod', 'TotalCharges']
NUMERIC = ['Age', 'Tenure', 'MonthlyCharges', 'TotalCharges']
CATEGORICAL = ['Gender', 'Contract', 'PaymentMethod']


def main():
    checksum = hashlib.sha256(DATA.read_bytes()).hexdigest()
    if checksum != EXPECTED:
        raise ValueError('Dataset checksum mismatch')
    df = pd.read_csv(DATA)
    if df.CustomerID.isna().any() or df.CustomerID.duplicated().any():
        raise ValueError('CustomerID must be unique and non-null')
    if not set(df.Churn.unique()).issubset({'Yes', 'No'}):
        raise ValueError('Unexpected label')
    df['Churn'] = df.Churn.map({'No': 0, 'Yes': 1})
    # Assignment is performed before fitting or inspecting metrics.
    assignment = df.CustomerID.map(partition)
    train, test = df.loc[assignment.eq('train')], df.loc[assignment.eq('test')]
    y_train, y_test = train.Churn, test.Churn
    pre = ColumnTransformer([('numeric', StandardScaler(), NUMERIC),
                             ('categorical', OneHotEncoder(handle_unknown='ignore'), CATEGORICAL)])
    models = {'prevalence': DummyClassifier(strategy='prior'),
              'logistic': make_pipeline(pre, LogisticRegression(max_iter=1000, random_state=42))}
    result = {'dataset_sha256': checksum, 'split': 'sha256 churn-v1:ID, first 64 bits, test < 1/5',
              'train_n': len(train), 'test_n': len(test), 'train_churn': float(y_train.mean()),
              'test_churn': float(y_test.mean()), 'overall_churn': float(df.Churn.mean()),
              'versions': {'python': platform.python_version(), 'numpy': np.__version__,
                           'pandas': pd.__version__, 'sklearn': sklearn.__version__}, 'models': {}}
    for name, model in models.items():
        model.fit(train[FEATURES], y_train)
        probabilities = model.predict_proba(test[FEATURES])[:, 1]
        k = math.ceil(len(test) * 0.1)
        order = np.argsort(-probabilities, kind='stable')[:k]
        top_rate = float(y_test.iloc[order].mean())
        bins = []
        for i in range(10):
            mask = (probabilities >= i/10) & (probabilities < (i+1)/10 if i < 9 else probabilities <= 1)
            if mask.any():
                bins.append({'bin': i, 'n': int(mask.sum()), 'mean_probability': float(probabilities[mask].mean()),
                             'observed_rate': float(y_test.to_numpy()[mask].mean())})
        metrics = {'average_precision_pr_auc': float(average_precision_score(y_test, probabilities)),
                   'recall_threshold_0_5': float(recall_score(y_test, probabilities >= 0.5, zero_division=0)),
                   'brier': float(brier_score_loss(y_test, probabilities)), 'calibration_bins': bins,
                   'top_10_percent_k': k, 'top_10_percent_churn_rate': top_rate,
                   'top_10_percent_lift': top_rate / float(y_test.mean())}
        if name == 'logistic':
            importance = permutation_importance(model, test[FEATURES], y_test, scoring='average_precision',
                                                n_repeats=3, random_state=42, n_jobs=1)
            metrics['permutation_importance_ap_mean'] = dict(zip(FEATURES, importance.importances_mean.tolist()))
        result['models'][name] = metrics
    result['executed_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
