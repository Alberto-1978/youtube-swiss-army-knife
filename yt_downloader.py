import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import yt_dlp

def start_download():
    url = url_entry.get().strip()
    if not url:
        messagebox.showwarning("Input Error", "Please paste a YouTube URL first.")
        return

    fmt = format_var.get()
    save_folder = filedialog.askdirectory(title=f"Select Folder to Save {fmt}")
    if not save_folder:
        return

    # Disable button and reset progress bar
    download_btn.config(state="disabled")
    progress_bar["value"] = 0
    status_label.config(text="Starting download...", fg="gray")

    # Run download in a separate thread so the window doesn't freeze
    threading.Thread(target=download_worker, args=(url, save_folder, fmt), daemon=True).start()

def progress_hook(d):
    if d['status'] == 'downloading':
        total = d.get('total_bytes') or d.get('total_bytes_estimate')
        downloaded = d.get('downloaded_bytes', 0)
        if total:
            percent = (downloaded / total) * 100
            root.after(0, update_progress, percent, f"Downloading: {percent:.1f}%")
    elif d['status'] == 'finished':
        root.after(0, update_progress, 100, "Converting / merging with FFmpeg...")

def update_progress(percent, text):
    progress_bar["value"] = percent
    status_label.config(text=text)

def download_worker(url, save_folder, fmt):
    if fmt == "MP3":
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': f'{save_folder}/%(title)s.%(ext)s',
            'progress_hooks': [progress_hook],
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        }
    else:
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': f'{save_folder}/%(title)s.%(ext)s',
            'merge_output_format': 'mp4',
            'progress_hooks': [progress_hook],
        }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        root.after(0, download_complete, fmt)
    except Exception as e:
        root.after(0, download_error, str(e))

def download_complete(fmt):
    progress_bar["value"] = 100
    status_label.config(text="Download complete!", fg="green")
    download_btn.config(state="normal")
    messagebox.showinfo("Success", f"{fmt} saved successfully!")

def download_error(err_msg):
    progress_bar["value"] = 0
    status_label.config(text="Error occurred.", fg="red")
    download_btn.config(state="normal")
    messagebox.showerror("Download Failed", err_msg)

# Set up the GUI window
root = tk.Tk()
root.title("YouTube Downloader")
root.geometry("460x230")
root.minsize(360, 220)

tk.Label(root, text="Paste YouTube Link:", font=("Arial", 10)).pack(pady=(15, 5))

url_entry = tk.Entry(root)
url_entry.pack(pady=5, padx=20, fill="x")

# Format selector (MP4 vs MP3)
format_var = tk.StringVar(value="MP4")
format_frame = tk.Frame(root)
format_frame.pack(pady=5)

tk.Radiobutton(format_frame, text="MP4 (Video)", variable=format_var, value="MP4", font=("Arial", 9)).pack(side="left", padx=10)
tk.Radiobutton(format_frame, text="MP3 (Audio Only)", variable=format_var, value="MP3", font=("Arial", 9)).pack(side="left", padx=10)

download_btn = tk.Button(root, text="Download", command=start_download, bg="#cc0000", fg="white", font=("Arial", 10, "bold"), width=18)
download_btn.pack(pady=8)

# Progress bar
progress_bar = ttk.Progressbar(root, orient="horizontal", mode="determinate")
progress_bar.pack(pady=(5, 2), padx=20, fill="x")

status_label = tk.Label(root, text="", font=("Arial", 9), fg="gray")
status_label.pack()

root.mainloop()
