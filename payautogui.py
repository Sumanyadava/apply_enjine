import random
import time
import pyautogui

START_WAIT_SEC = 2
MIN_DELAY_SEC = 10
MAX_DELAY_SEC = 40

pyautogui.FAILSAFE = True  # Move mouse quickly to any screen corner to abort
pyautogui.PAUSE = 0.25

print(f"Starting in {START_WAIT_SEC}s. Open Indeed, log in, set filters, and keep the window visible...")
time.sleep(START_WAIT_SEC)

print(pyautogui.position())
# Point(x=497, y=496)
pyautogui.moveTo(x=497, y=496, duration=1)

for _ in range(7):
    pyautogui.scroll(-180)
    pyautogui.click()
    time.sleep(1)


print("\nBatch finished.")