"""Naive Bayes Bernoulli yang memahami jawaban tiga nilai: ya / tidak / tidak diketahui.

Gejala yang tidak diketahui (NaN) dikeluarkan dari perhitungan (marginalisasi),
sehingga TIDAK diperlakukan sebagai "tidak ada".
"""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin


class EvidenceNB(ClassifierMixin, BaseEstimator):
    def __init__(self, alpha=0.1):
        self.alpha = alpha

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y)
        self.classes_ = np.unique(y)
        theta = [(X[y == c].sum(axis=0) + self.alpha) / ((y == c).sum() + 2 * self.alpha) for c in self.classes_]
        self.theta_ = np.array(theta)  # P(gejala ada | kelas)
        self.n_features_in_ = X.shape[1]
        return self

    def predict_proba(self, X):
        X = np.atleast_2d(np.asarray(X, dtype=float))
        yes = np.nan_to_num((X == 1).astype(float))
        no = (X == 0).astype(float)
        # prior seragam: jumlah pola di dataset tidak mencerminkan prevalensi penyakit
        log = yes @ np.log(self.theta_).T + no @ np.log(1 - self.theta_).T
        log -= log.max(axis=1, keepdims=True)
        prob = np.exp(log)
        return prob / prob.sum(axis=1, keepdims=True)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]
