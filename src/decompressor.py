import cv2
import numpy as np
from .rle import rle_decode

def decompress_video(input_path, output_path):
    data = np.load(input_path, allow_pickle=True)
    meta = data["meta"].item()
    n = int(data["n_frames"].tolist())
    h, w = meta["height"], meta["width"]
    fps = float(meta["fps"])

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(output_path, fourcc, fps, (w, h), isColor=False)

    prev = None
    for i in range(n):
        v = data[f"v{i}"]
        c = data[f"c{i}"]
        t = data[f"t{i}"].item()

        if t == "key":
            flat = v
            recon = flat.reshape((h, w))
        elif t == "raw_diff":
            flat = v
            diff = flat.reshape((h, w))
            recon = (prev.astype("int16") + diff.astype("int16")) % 256
            recon = recon.astype("uint8")
        elif t == "rle_diff":
            flat = rle_decode(v, c)
            diff = flat.reshape((h, w))
            recon = (prev.astype("int16") + diff.astype("int16")) % 256
            recon = recon.astype("uint8")
        else:  # fallback
            recon = prev

        writer.write(recon)
        prev = recon

    writer.release()
    print(f"✅ Decompression done. Video saved to {output_path}")
