
from PIL import Image, ImageFont, ImageDraw
import sys
import os
import numpy as np
import time
import json
import cv2
import tkinter as tk
import tkinter.font as tkFont

class ASCII_CONVERTER:
    def __init__(self, width, height, fps, font_size=10, characters="@#=-. "):
        self.characters = characters
        self.width = width
        self.height = height
        self.font_size = font_size



    def pick_character(self, gray_rgb_val):
        index = gray_rgb_val * int(len(self.characters)-1) // 256
        return self.characters[index]

    def img_to_ascii(self, image):
        font = ImageFont.truetype("COUR.TTF", self.font_size)
        # char_width = font.getlength("a")
        # characters_horizontal = int(self.width // char_width)

        img = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB)).convert("L")
        
        char_width = font.getlength("M")
        ascent, descent = font.getmetrics()
        char_height = ascent + descent

        chars_width = int(self.width // char_width)
        chars_height = int(self.height // char_height)  
        img = img.resize((chars_width, chars_height))


        pixels = img.load()

        lines = ""
        for y in range(chars_height):
            for x in range(chars_width):
                gray = pixels[x,y]
                lines += self.pick_character(gray)
            lines += "\n"

        return lines
    



class TKINTER_PLAYER:
    def __init__(self, fps, frames, bg_color="white", fg_color="black"):
        self.frames = frames
        self.fps = fps
        self.frame_delay = int(1000 / fps)
        self.frame_index = 0

        self.root = tk.Tk()
        self.root.title("ASCII Video Player")

        #character counts
        lines = frames[0].split("\n")
        self.height_char_count = len(lines)
        self.width_char_count = max(len(line) for line in lines)

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        #largest font that fits the screen
        font_size = 1
        while True:
            font = tkFont.Font(family="Courier", size=font_size)
            char_width = font.measure("M")
            char_height = font.metrics("linespace")

            window_width = char_width * self.width_char_count
            window_height = char_height * self.height_char_count

            if window_width > screen_width or window_height > screen_height:
                font_size -= 1  # last fitting size
                break
            font_size += 1

        # final font and window size
        self.font = tkFont.Font(family="Courier", size=font_size)
        char_width = self.font.measure("M")
        char_height = self.font.metrics("linespace")

        self.window_width = char_width * self.width_char_count
        self.window_height = char_height * self.height_char_count

        self.root.geometry(f"{self.window_width}x{self.window_height}")

        self.text_widget = tk.Text(
            self.root,
            font=self.font,
            bg=bg_color,
            fg=fg_color,
            padx=0,
            pady=0,
            wrap="none"
        )
        self.text_widget.pack(fill="both", expand=True)
        self.text_widget.configure(state="disabled")

    def show_frame(self):
        self.text_widget.configure(state="normal")
        self.text_widget.delete("1.0", tk.END)
        self.text_widget.insert(tk.END, self.frames[self.frame_index])
        self.text_widget.configure(state="disabled")

        self.frame_index = (self.frame_index + 1) % len(self.frames)

        self.root.after(self.frame_delay, self.show_frame)

    def play(self):
        self.show_frame()
        self.root.mainloop()

class COMPRESS_ASCII:
    def compress(text):
        pass
    
    def decompress(text):
        pass

def video_slicer(path_to_video, path_to_output="output.mp4", font_size=10, characters="@#=-. "):

    captured_video = cv2.VideoCapture(path_to_video)
    width  = int(captured_video.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(captured_video.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(captured_video.get(cv2.CAP_PROP_FPS))
    total_frames = int(captured_video.get(cv2.CAP_PROP_FRAME_COUNT))

    converter = ASCII_CONVERTER(width, height, fps, font_size, characters)

    frames = []

    with open("ascii_video.json", "w") as f:
        json.dump(frames, f)
        
    while True:
        ret, frame = captured_video.read()
        if not ret:
            break
        img_to_ascii = converter.img_to_ascii(frame)
        frames.append(img_to_ascii)

    captured_video.release()

    with open("ascii_video.json", "w") as f:
        json.dump(frames, f)
        
    player = TKINTER_PLAYER(fps, frames)
    player.play()

        



def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python ascii_video.py <input_video> [output_video] [font_size] [characters]")
        print("  ***characters should be arranged from dark to white")
        print("\nExamples:")
        print("  python ascii_video.py input.mp4")
        print("  python ascii_video.py input.mp4 output.mp4 12 \"@#*:. \"")
        sys.exit(1)

    path_to_video = sys.argv[1]
    path_to_output = sys.argv[2] if len(sys.argv) > 2 else "output.mp4"
    font_size = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    characters = sys.argv[4] if len(sys.argv) > 4 else "@#=-. "

    if not os.path.exists(path_to_video):
        print(f"Error: input video '{path_to_video}' does not exist.")
        sys.exit(1)

    print(f"Converting '{path_to_video}' → '{path_to_output}'")
    print(f"Font size: {font_size}, Characters: \"{characters}\"")

    video_slicer(path_to_video, path_to_output, font_size, characters)


if __name__ == "__main__":
    main()