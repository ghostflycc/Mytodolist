#!/usr/bin/env python
"""测试背景图片加载"""
import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk

root = tk.Tk()
root.geometry("800x600")

# 加载背景图片
background_path = Path(__file__).parent / "assets" / "background.jpg"
print(f"Looking for background image at: {background_path}")
print(f"Exists: {background_path.exists()}")

if background_path.exists():
    try:
        image = Image.open(background_path)
        print(f"Image loaded: {image.size}, mode: {image.mode}")

        # 缩放到窗口大小
        image = image.resize((800, 600), Image.Resampling.LANCZOS)
        bg_image = ImageTk.PhotoImage(image)

        bg_label = tk.Label(root, image=bg_image)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # 添加测试标签
        test_label = tk.Label(root, text="背景图片测试", font=("Arial", 24, "bold"), bg="white")
        test_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        root.mainloop()
    except Exception as e:
        print(f"Error: {e}")
else:
    print("Background image not found!")
    error_label = tk.Label(root, text=f"背景图片未找到\n路径: {background_path}")
    error_label.pack()
    root.mainloop()
