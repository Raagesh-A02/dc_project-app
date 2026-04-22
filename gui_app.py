import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter.ttk import Progressbar
import os
import threading
import cv2
import matplotlib.pyplot as plt
from skimage.metrics import peak_signal_noise_ratio as psnr, structural_similarity as ssim
import numpy as np
from src.compressor import compress_video
from src.decompressor import decompress_video

# Paths
DATA_DIR = "data"
OUTPUT_DIR = "output"
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


class VideoCompressorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🎥 Raagesh's Mini MP4-like Video Compressor")
        self.root.geometry("640x560")
        self.root.resizable(False, False)

        self.video_path = tk.StringVar(value=os.path.join(DATA_DIR, "sample_video.mp4"))

        # Header
        tk.Label(root, text="Mini MP4-like Video Compressor", font=("Arial", 16, "bold")).pack(pady=10)
        tk.Label(root, text="Select a video file to compress", font=("Arial", 11)).pack()

        # File selection
        tk.Entry(root, textvariable=self.video_path, width=60).pack(pady=5)
        tk.Button(root, text="Browse Video", command=self.browse_video, bg="#4CAF50", fg="white").pack(pady=5)

        # Action buttons
        tk.Button(root, text="Compress Video", command=self.start_compression, bg="#0078D7", fg="white", width=20).pack(pady=10)
        tk.Button(root, text="Decompress Video", command=self.start_decompression, bg="#673AB7", fg="white", width=20).pack(pady=5)

        # Progress bar
        self.progress = Progressbar(root, orient="horizontal", length=350, mode="indeterminate")
        self.progress.pack(pady=15)

        # Stats label
        self.stats_label = tk.Label(root, text="", font=("Arial", 11))
        self.stats_label.pack(pady=5)

        # Play buttons
        tk.Button(root, text="▶ Play Original", command=lambda: self.play_video(self.video_path.get()), bg="#2196F3", fg="white", width=20).pack(pady=5)
        tk.Button(root, text="▶ Play Decompressed", command=lambda: self.play_video(os.path.join(OUTPUT_DIR, "decompressed_video.mp4")), bg="#FF9800", fg="white", width=20).pack(pady=5)

        # Chart button
        tk.Button(root, text="📊 Show Compression Graph", command=self.show_chart, bg="#00BCD4", fg="white", width=25).pack(pady=10)

        # Initialize PSNR/SSIM values
        self.psnr_value = 0
        self.ssim_value = 0

    # Browse for video
    def browse_video(self):
        path = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4 *.avi")])
        if path:
            self.video_path.set(path)

    # Compression thread
    def start_compression(self):
        threading.Thread(target=self.compress_video_thread).start()

    def compress_video_thread(self):
        self.progress.start()
        try:
            input_path = self.video_path.get()
            output_path = os.path.join(OUTPUT_DIR, "compressed_video.npz")
            compress_video(input_path, output_path)
            self.show_stats()
            messagebox.showinfo("Success", "✅ Compression completed successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            self.progress.stop()

    # Decompression thread
    def start_decompression(self):
        threading.Thread(target=self.decompress_video_thread).start()

    def decompress_video_thread(self):
        self.progress.start()
        try:
            input_path = os.path.join(OUTPUT_DIR, "compressed_video.npz")
            output_path = os.path.join(OUTPUT_DIR, "decompressed_video.mp4")
            decompress_video(input_path, output_path)

            # Compute PSNR and SSIM after decompression
            self.calculate_quality_metrics(self.video_path.get(), output_path)
            self.show_stats()

            messagebox.showinfo("Success", "✅ Decompression completed successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            self.progress.stop()

    # Compute PSNR/SSIM
    def calculate_quality_metrics(self, orig_path, decomp_path):
        cap1 = cv2.VideoCapture(orig_path)
        cap2 = cv2.VideoCapture(decomp_path)

        psnr_total, ssim_total, count = 0, 0, 0
        while True:
            ret1, f1 = cap1.read()
            ret2, f2 = cap2.read()
            if not ret1 or not ret2:
                break
            f1_gray = cv2.cvtColor(f1, cv2.COLOR_BGR2GRAY)
            f2_gray = cv2.cvtColor(f2, cv2.COLOR_BGR2GRAY)
            f1_gray = cv2.resize(f1_gray, (f2_gray.shape[1], f2_gray.shape[0]))

            psnr_val = psnr(f1_gray, f2_gray)
            if np.isfinite(psnr_val):
                psnr_total += psnr_val
            ssim_total += ssim(f1_gray, f2_gray)
            count += 1

        cap1.release()
        cap2.release()

        if count > 0:
            self.psnr_value = psnr_total / count if psnr_total != 0 else float("inf")
            self.ssim_value = ssim_total / count
        else:
            self.psnr_value = 0
            self.ssim_value = 0

    # Show stats
    def show_stats(self):
        orig = os.path.getsize(self.video_path.get()) / (1024 * 1024)
        comp = os.path.getsize(os.path.join(OUTPUT_DIR, "compressed_video.npz")) / (1024 * 1024)
        decomp_path = os.path.join(OUTPUT_DIR, "decompressed_video.mp4")
        decomp = os.path.getsize(decomp_path) / (1024 * 1024) if os.path.exists(decomp_path) else 0
        ratio = ((orig - comp) / orig) * 100

        # Handle infinite PSNR gracefully
        psnr_display = "Perfect" if np.isinf(self.psnr_value) else f"{self.psnr_value:.2f} dB"

        self.stats_label.config(
            text=(
                f"Original: {orig:.2f} MB | Compressed: {comp:.2f} MB | Decompressed: {decomp:.2f} MB\n"
                f"Reduction: {ratio:.2f}% | PSNR: {psnr_display} | SSIM: {self.ssim_value:.4f}"
            )
        )

    # Video playback
    def play_video(self, path):
        if not os.path.exists(path):
            messagebox.showwarning("Missing File", f"⚠ Video not found: {path}")
            return
        cap = cv2.VideoCapture(path)
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            cv2.imshow("Video Player - Press 'Q' to Close", frame)
            if cv2.waitKey(25) & 0xFF == ord('q'):
                break
        cap.release()
        cv2.destroyAllWindows()

    # Show compression chart
    def show_chart(self):
        comp_path = os.path.join(OUTPUT_DIR, "compressed_video.npz")
        decomp_path = os.path.join(OUTPUT_DIR, "decompressed_video.mp4")
        if not os.path.exists(comp_path):
            messagebox.showwarning("Warning", "Please compress a video first!")
            return

        orig_size = os.path.getsize(self.video_path.get()) / (1024 * 1024)
        comp_size = os.path.getsize(comp_path) / (1024 * 1024)
        decomp_size = os.path.getsize(decomp_path) / (1024 * 1024) if os.path.exists(decomp_path) else 0

        reduction = ((orig_size - comp_size) / orig_size) * 100
        decompressed_diff = ((decomp_size - orig_size) / orig_size) * 100

        plt.figure(figsize=(6, 4))
        bars = plt.bar(
            ["Original", "Compressed", "Decompressed"],
            [orig_size, comp_size, decomp_size],
            color=["#1E88E5", "#43A047", "#FB8C00"],
            edgecolor="black"
        )

        plt.title("File Size Comparison", fontsize=13, fontweight="bold")
        plt.ylabel("File Size (MB)")
        plt.grid(axis="y", linestyle="--", alpha=0.6)

        for bar, size in zip(bars, [orig_size, comp_size, decomp_size]):
            plt.text(bar.get_x() + bar.get_width() / 2,
                     bar.get_height() + 0.05,
                     f"{size:.2f} MB",
                     ha='center', fontsize=10)

        y_max = max(orig_size, comp_size, decomp_size)
        plt.text(0.9, y_max * 0.9, f"Compression: {abs(reduction):.2f}%", color="red", fontsize=10, ha="center")
        plt.text(2.1, y_max * 0.75, f"Decomp Diff: {decompressed_diff:.2f}%", color="blue", fontsize=10, ha="center")

        psnr_display = "Perfect" if np.isinf(self.psnr_value) else f"{self.psnr_value:.2f} dB"
        plt.text(1.0, y_max * 0.55, f"PSNR: {psnr_display}", color="purple", fontsize=10, ha="center")
        plt.text(1.0, y_max * 0.45, f"SSIM: {self.ssim_value:.4f}", color="darkgreen", fontsize=10, ha="center")

        plt.tight_layout()
        plt.show()


# Run GUI
if __name__ == "__main__":
    root = tk.Tk()
    app = VideoCompressorGUI(root)
    root.mainloop()
