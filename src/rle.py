import numpy as np

def rle_encode(arr: np.ndarray):
    """Run-Length Encoding for 1D numpy array."""
    if arr.size == 0:
        return np.array([], dtype=arr.dtype), np.array([], dtype=np.int32)

    diffs = np.diff(arr)
    idx = np.where(diffs != 0)[0] + 1
    runs = np.split(arr, idx)
    values = np.array([r[0] for r in runs], dtype=arr.dtype)
    counts = np.array([len(r) for r in runs], dtype=np.int32)
    return values, counts

def rle_decode(values: np.ndarray, counts: np.ndarray):
    """Decode RLE (values, counts) back into 1D numpy array."""
    return np.repeat(values, counts).astype(np.uint8)
