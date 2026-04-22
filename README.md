# 🎥 Mini MP4-like Video Compression System

A simplified video compression system implemented in Python that demonstrates core concepts of video compression such as frame differencing and Run-Length Encoding (RLE).

---

## Project Overview

This project simulates a basic MP4-like compression pipeline by reducing temporal redundancy between frames and compressing pixel data efficiently. It is designed as an educational tool to understand how video compression works internally.

---

## Features

- Load and process video files (.mp4, .avi)
- Compress video using:
  - Grayscale conversion
  - Frame differencing
  - Run-Length Encoding (RLE)
- Decompress video back to playable format
- Display:
  - Original size
  - Compressed size
  - Decompressed size
  - Compression ratio
- Visualization using graphs
- Quality metrics:
  - PSNR (Peak Signal-to-Noise Ratio)
  - SSIM (Structural Similarity Index)
- GUI built using Tkinter

---

## Project Structure

DC_PROJECT-APP/
│
├── data/                      # Input videos
├── output/                    # Output files
│
├── src/
│   ├── compressor.py
│   ├── decompressor.py
│   ├── frame_processing.py
│   ├── rle.py
│   ├── utils.py
│
├── gui_app.py
├── requirements.txt
├── README.md

---

## Installation

1. Clone the repository:

git clone https://github.com/your-username/video-compression-project.git  
cd video-compression-project  

2. Install dependencies:

pip install -r requirements.txt  

---

## Usage

Run the GUI application:

python gui_app.py  

Steps:
1. Click "Browse Video"
2. Select input video
3. Click "Compress Video"
4. Click "Decompress Video"
5. View results and statistics

---

## Methodology

Compression:
- Convert frames to grayscale
- Compute frame difference:
  D_i = F_i - F_{i-1}
- Apply Run-Length Encoding (RLE)
- Store compressed data in .npz file

Decompression:
- Decode RLE data
- Reconstruct frames:
  R_i = (R_{i-1} + D_i) mod 256
- Save output as video

---

## Results

- PSNR measures reconstruction quality
- SSIM measures structural similarity
- High SSIM (>0.9) indicates good visual quality
- Best performance on low-motion videos

---

## Limitations

- Works only in grayscale(converts rgb to grayscale then process)
- RLE is inefficient for high-motion videos
- Not comparable to real codecs like H.264

---

## Future Improvements

- Add Huffman Encoding
- Support RGB videos
- Implement motion estimation
- Deploy as web app (Streamlit/Flask)

---

## Technologies Used

- Python
- OpenCV
- NumPy
- Matplotlib
- Tkinter
- scikit-image

---

## **Screenshots**

>Below are Screenshots of the project:

### GUI of the Mini MP4-like Video Compressor 
![GUI](screenshots/GUI.png)

### Video File Selection Window for Compression 
![Vdo-selection](screenshots/selection.png)

### Successful Video Compression with Output Statistics Displayed 
![Compression - statistics](screenshots/compression-stat.png)

### Successful Video Decompression with Quality Metrics (PSNR and SSIM) Displayed 
![Decompression - statistics](screenshots/decompression.png)

### Original video 
![Original-vdo](screenshots/original- vdo.png)

### Decompressed video
![Decompressed - vdo](screenshots/decomp-vdo.png)

### Comparison Graph
![ComparisonGraph](screenshots/comparsion-graph.png)


---

---

## Author

Raagesh A  
M.Tech Integrated in Computer Science and Engineering (Data Science)  
Vellore Institute of Technology, Vellore

---

## License

This project is for academic and educational purposes.