"""Utility for deriving a crop health label using a tiny neural network."""

from __future__ import annotations

from typing import Dict, Tuple

import numpy as np

CLASS_LABELS: Tuple[str, str, str] = ("POOR", "NEEDS_ATTENTION", "GOOD")
MODEL_VERSION = "mlp-v1"

# Two-layer perceptron weights tuned to emphasise vegetation and moisture signals.
WEIGHTS_1 = np.array(
    [
        [3.5, -1.5, 2.6, -0.2, 1.0, -0.4],
        [-3.2, 1.2, -2.4, 0.3, -0.6, 0.7],
        [0.6, 2.4, 0.3, -0.3, 1.9, 2.3],
        [-0.9, -0.1, 0.4, 3.2, -2.1, -0.3],
    ],
    dtype=np.float32,
)
BIAS_1 = np.array([0.2, 0.4, -0.2, 0.25], dtype=np.float32)

WEIGHTS_2 = np.array(
    [
        [1.9, -0.7, -0.9, -0.5],
        [-0.6, 1.6, 1.1, 0.6],
        [-1.2, -0.6, -1.1, 2.0],
    ],
    dtype=np.float32,
)
BIAS_2 = np.array([-0.25, 0.05, 0.45], dtype=np.float32)

FEATURE_MAP = (
    ("ndvi", "mean"),
    ("ndvi", "std_dev"),
    ("evi", "mean"),
    ("evi", "std_dev"),
    ("ndwi", "mean"),
    ("vari", "mean"),
)


def _extract_feature_vector(statistics: Dict[str, Dict[str, float]]):
    features = []
    debug_features: Dict[str, float] = {}
    for metric, key in FEATURE_MAP:
        raw_value = statistics.get(metric, {}).get(key)
        value = float(raw_value) if raw_value is not None else 0.0
        features.append(value)
        debug_features[f"{metric}_{key}"] = value
    vector = np.array(features, dtype=np.float32)
    vector = np.nan_to_num(vector, nan=0.0, posinf=0.0, neginf=0.0)
    return vector, debug_features


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits)
    exp_values = np.exp(shifted)
    return exp_values / exp_values.sum()


def predict_health_status(statistics: Dict[str, Dict[str, float]]):
    if not statistics:
        default_probabilities = np.array([0.25, 0.5, 0.25], dtype=np.float32)
        return {
            "label": CLASS_LABELS[1],
            "probabilities": {label: float(prob) for label, prob in zip(CLASS_LABELS, default_probabilities)},
            "model_version": MODEL_VERSION,
            "features": {},
        }

    feature_vector, debug_features = _extract_feature_vector(statistics)
    hidden = np.tanh(np.matmul(WEIGHTS_1, feature_vector) + BIAS_1)
    logits = np.matmul(WEIGHTS_2, hidden) + BIAS_2
    probabilities = _softmax(logits)

    best_index = int(np.argmax(probabilities))

    return {
        "label": CLASS_LABELS[best_index],
        "probabilities": {
            label: float(probabilities[idx]) for idx, label in enumerate(CLASS_LABELS)
        },
        "model_version": MODEL_VERSION,
        "features": debug_features,
    }


