# Image Processing Performance Analysis

This project analyzes the performance of sequential, parallel, and distributed image processing. The scripts resize images and add a watermark.

## Scripts

- `sequential_process.py`: Processes images sequentially.
- `parallel_process.py`: Processes images in parallel using `concurrent.futures.ProcessPoolExecutor`.
- `distributed_process.py`: Simulates a distributed image processing system using `multiprocessing`.

## How to Run

1.  **Install dependencies:**
    ```bash
    pip install Pillow
    ```
2.  **Run the scripts:**
    ```bash
    python sequential_process.py
    python parallel_process.py
    python distributed_process.py
    ```

## Report

The performance analysis is available in `report.txt`.
