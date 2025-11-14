import sys
from pynput import keyboard
import fitz
import time
import os
from threading import Thread
import subprocess

stop_countdown = False
stop_slide_timer = False
restart_slide_timer = False
total_time_minutes = 20

current_slide = 0
total_slides = 0


def open_pdf_silently(pdf_path):
    if os.name == "nt":  # Windows
        subprocess.Popen(
            ["start", "", pdf_path],
            shell=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    elif os.name == "posix":  # macOS / Linux
        opener = "open" if sys.platform == "darwin" else "xdg-open"
        subprocess.Popen(
            [opener, pdf_path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

def countdown(total_time_minutes):
    total_time_seconds = total_time_minutes * 60
    while total_time_seconds and not stop_countdown:
        mins, secs = divmod(total_time_seconds, 60)
        print(f"\033[3;0HTime remaining: {mins:02}:{secs:02}")
        mins, secs = divmod(total_time_seconds//(total_slides-current_slide), 60)
        print(f"\033[4;0HTime remaining per slide: {mins:01}:{secs:02}")
        total_time_seconds -= 1
        time.sleep(1)

def countup():
    global restart_slide_timer
    t = 0
    while not stop_slide_timer:
        if restart_slide_timer:
            t = 0
            restart_slide_timer = False
        mins, secs = divmod(t, 60)
        print(f"\033[2;0HTime on slide: {mins:02}:{secs:02}")
        t += 1
        time.sleep(1)

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def pdf_presentation_timer(pdf_path, total_time_minutes):
    pdf_document = fitz.open(pdf_path)
    global current_slide
    global total_slides
    total_slides = pdf_document.page_count
    total_time = Thread(target=countdown, args=[total_time_minutes])
    slide_time = Thread(target=countup)
    slide_times = [0] * total_slides
    start_time = 0

    clear_screen()
    print(f"Starting your {total_time_minutes}-minute presentation with {total_slides} slides. Timer starts after changing to the second slide.")
    print("Use the arrow keys to navigate slides. Press 'f' to quit.")
    print(f"Slide 1 of {total_slides}")

    open_pdf_silently(pdf_path)

    def on_press(key):
        global current_slide, restart_slide_timer
        nonlocal start_time
        try:
            if start_time == 0 and (key == keyboard.Key.right or key == keyboard.Key.left):
                clear_screen()
                start_time = time.time()
                total_time.start()
                slide_time.start()
            if key == keyboard.Key.right:
                if current_slide < total_slides - 1:
                    restart_slide_timer = True
                    slide_times[current_slide] += time.time() - start_time
                    current_slide += 1
                    start_time = time.time()
                    print(f"\033[0;0HCurrent slide: {current_slide + 1} of {total_slides}", end="\r")
            elif key == keyboard.Key.left:
                if current_slide > 0:
                    restart_slide_timer = True
                    slide_times[current_slide] += time.time() - start_time
                    current_slide -= 1
                    start_time = time.time()
                    print(f"\033[0;0HCurrent slide: {current_slide + 1} of {total_slides}", end="\r")
            elif key.char == 'f':  # Quit
                global stop_countdown
                stop_countdown = True
                global stop_slide_timer
                stop_slide_timer = True
                slide_times[current_slide] += time.time() - start_time
                clear_screen()
                return False
        except AttributeError:
            pass

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()

    print("Presentation Summary:")
    total = 0
    for i, slide_time in enumerate(slide_times):
        mins, secs = divmod(int(slide_time), 60)
        print(f"Slide {i + 1}: {mins:01}:{secs:02}")
        total += slide_time
    print("-"*25)
    mins, secs = divmod(int(total), 60)
    print(f"Total time: {mins:02}:{secs:02}")
    mins, secs = divmod(int(total)//total_slides, 60)
    print(f"Average time per slide: {mins:02}:{secs:02}")

if __name__ == "__main__":
    pdf_path = "output/beamer.pdf"
    pdf_presentation_timer(pdf_path, total_time_minutes)
