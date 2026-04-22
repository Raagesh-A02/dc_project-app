import cv2
import numpy as np
import os
from .frame_processing import to_grayscale, resize_frame, frame_difference
from .rle import rle_encode

def compress_video(input_path, output_path, scale=0.5, keyframe_interval=10):
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open {input_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    meta = {"fps": fps, "width": int(w * scale), "height": int(h * scale), "scale": scale}
    values, counts, frame_type = {}, {}, {}
    prev = None
    idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = to_grayscale(frame)
        if scale != 1.0:
            gray = resize_frame(gray, scale)

        if idx % keyframe_interval == 0 or prev is None:
            # ✅ Store as keyframe (raw)
            flat = gray.flatten()
            values[f"v{idx}"] = flat
            counts[f"c{idx}"] = np.array([-2])  # marker for keyframe
            frame_type[f"t{idx}"] = "key"
            prev = gray
        else:
            # ✅ Store as difference frame
            diff = frame_difference(gray, prev)
            flat = diff.flatten()
            v, c = rle_encode(flat)

            if v.size + c.size > flat.size:  # fallback if RLE inefficient
                values[f"v{idx}"] = flat
                counts[f"c{idx}"] = np.array([-1])  # raw diff
                frame_type[f"t{idx}"] = "raw_diff"
            else:
                values[f"v{idx}"] = v
                counts[f"c{idx}"] = c
                frame_type[f"t{idx}"] = "rle_diff"

            prev = gray

        idx += 1

    cap.release()

    save_dict = {"meta": meta, "n_frames": idx}
    save_dict.update(values)
    save_dict.update(counts)
    save_dict.update(frame_type)
    np.savez_compressed(output_path, **save_dict)

    original_size = os.path.getsize(input_path) / 1024
    compressed_size = os.path.getsize(output_path) / 1024
    ratio = compressed_size / original_size

    print(f"✅ Compression done. Saved {idx} frames to {output_path}")
    print(f"📊 Original size: {original_size:.2f} KB | Compressed size: {compressed_size:.2f} KB | Ratio: {ratio:.2f}")
