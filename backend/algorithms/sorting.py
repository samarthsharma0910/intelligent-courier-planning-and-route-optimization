"""
Merge Sort implementation for parcel prioritisation.

Sorts parcels by:
1. Higher priority first  (High = 3, Medium = 2, Low = 1)
2. Earlier delivery deadline first
3. Parcel ID as tie-breaker

The original parcel list is not modified; a new sorted list is returned.
"""

import time
from datetime import datetime

PRIORITY_MAP = {
    "High": 3,
    "Medium": 2,
    "Low": 1,
}


def parse_deadline(deadline):
    """Convert a deadline string into a comparable datetime value.

    Accepts ISO-like strings such as "2026-12-15" or "2026-12-15 14:30".
    Returns datetime.max if the value cannot be parsed so that such
    parcels are sorted last.
    """
    if not deadline:
        return datetime.max
    if isinstance(deadline, datetime):
        return deadline
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(str(deadline), fmt)
        except ValueError:
            continue
    return datetime.max


def sort_key(parcel):
    """Build the comparison key for one parcel.

    Priority is negated because we want higher priority values first,
    while Python sorts in ascending order by default.
    """
    return (
        -PRIORITY_MAP.get(str(parcel.get("priority", "Low")), 1),
        parse_deadline(parcel.get("deadline")),
        str(parcel.get("id", "")),
    )


def merge(left, right):
    """Merge two sorted lists of (key, parcel) pairs."""
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    # Append any remaining elements
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def merge_sort(parcels):
    """Recursive merge sort over a list of (key, parcel) pairs."""
    if len(parcels) <= 1:
        return list(parcels)

    mid = len(parcels) // 2
    left = merge_sort(parcels[:mid])
    right = merge_sort(parcels[mid:])
    return merge(left, right)


def prioritize_parcels(parcels):
    """Public entry point. Returns sorted parcels and execution time in seconds."""
    start = time.perf_counter()
    # Parsing deadlines is slow, so each key is built once before sorting.
    pairs = [(sort_key(p), p) for p in parcels]
    sorted_parcels = [parcel for _, parcel in merge_sort(pairs)]
    end = time.perf_counter()
    return {
        "sorted_parcels": sorted_parcels,
        "execution_time": end - start,
    }
