from pynput import keyboard
import fitz
import time
import os
from threading import Thread

stopCountdown = False
stopSlideTimer = False
restartSlideTimer = False

def countdown(total_time_minutes):
    total_time_seconds = total_time_minutes * 60
    while total_time_seconds and not stopCountdown:
        mins, secs = divmod(total_time_seconds, 60)
        print(f"\033[3;0HTime remaining: {mins:02}:{secs:02}")
        total_time_seconds -= 1
        time.sleep(1)

def countup():
    global restartSlideTimer
    t = 0
    while not stopSlideTimer:
        if restartSlideTimer:
            t = 0
            restartSlideTimer = False
        mins, secs = divmod(t, 60)
        print(f"\033[2;0HTime on slide: {mins:02}:{secs:02}")
        t += 1
        time.sleep(1)

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def pdf_presentation_timer(pdf_path, total_time_minutes):
    pdf_document = fitz.open(pdf_path)
    total_pages = pdf_document.page_count
    current_slide = 0
    total_time = Thread(target=countdown, args=[total_time_minutes])
    slide_time = Thread(target=countup)
    slide_times = [0] * total_pages
    start_time = 0

    clear_screen()
    print(f"Starting your {total_time_minutes}-minute presentation with {total_pages} slides. Timer starts after changing to the second slide.")
    print("Use the arrow keys to navigate slides. Press 'q' to quit.")
    print(f"Slide 1 of {total_pages}")

    os.system(f"start {pdf_path}" if os.name == "nt" else f"open {pdf_path}")

    def on_press(key):
        nonlocal current_slide, start_time
        global restartSlideTimer
        if start_time == 0:
            start_time = time.time()
            total_time.start()
            slide_time.start()
            clear_screen()
        try:
            if key == keyboard.Key.right:
                if current_slide < total_pages - 1:
                    restartSlideTimer = True
                    slide_times[current_slide] += time.time() - start_time
                    current_slide += 1
                    start_time = time.time()
                    print(f"\033[0;0HCurrent slide: {current_slide + 1} of {total_pages}", end="\r")
            elif key == keyboard.Key.left:
                if current_slide > 0:
                    restartSlideTimer = True
                    slide_times[current_slide] += time.time() - start_time
                    current_slide -= 1
                    start_time = time.time()
                    print(f"\033[0;0HCurrent slide: {current_slide + 1} of {total_pages}", end="\r")
            elif key.char == 'q':  # Quit
                global stopCountdown
                stopCountdown = True
                global stopSlideTimer
                stopSlideTimer = True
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
        print(f"Slide {i + 1}: {slide_time:.1f} seconds")
        total += slide_time
    print("-"*25)
    mins, secs = divmod(int(total), 60)
    print(f"Total time: {mins:02}:{secs:02}")

if __name__ == "__main__":
    pdf_path = "/home/joao/Documents/MSc2425-JoaoMatos/Presentation/output/beamer.pdf"
    total_time_minutes = 20
    pdf_presentation_timer(pdf_path, total_time_minutes)
