# Slicer Image Pro

A lightweight desktop tool to slice very large images (20,000px+) into smaller parts with full control over format and quality.

## Features

- Slice by height, width, or both
- Slice by pixel size or number of parts
- Supports PNG, JPG, WEBP, AVIF
- Adjustable quality (1–100)
- Drag & Drop support
- Progress bar
- Optimized for large images
- Automatic "Slices" folder creation

## Example

Height: every 1000px  
Width: 2 parts  
Format: WEBP  
Quality: 90  

Output:
slice_01_01.webp  
slice_01_02.webp  

## Installation

```bash
pip install -r requirements.txt
python slicer_image_pro.py
