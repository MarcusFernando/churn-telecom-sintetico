"""Deterministic split of unique synthetic customer identifiers."""
import hashlib


def partition(customer_id):
    value = int.from_bytes(hashlib.sha256(('churn-v1:' + str(customer_id)).encode()).digest()[:8], 'big')
    return 'test' if value < (1 << 64) // 5 else 'train'
