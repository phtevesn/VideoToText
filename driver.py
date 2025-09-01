#gensim]
import asyncio
import os
import openapps 
import findtiktokvideo
import record
import popupdetection
import time
import splitvideos
import vidtotext
import subprocess
import emailer
from collections import deque

HOURS = 3600
NUM_HOURS = 2
fiveMin = 60*5
openapps.open_firefox()
record.connect_to_ws()
record.start_recording()

start_time = time.time()
while True:
    popupdetection.monitor_screen_for_popup()
    elapsed_time = time.time() - start_time
    if elapsed_time >= fiveMin:
        openapps.mouse_center
        popupdetection.scroll_live
        fiveMin += 300
    if elapsed_time >= (HOURS*NUM_HOURS):  
        break

openapps.open_obs()
openapps.stop_recording()
os.system("pkill firefox")
emailer.send_email()

