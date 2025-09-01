import pytesseract
import pyautogui
import cv2
from PIL import Image
import numpy as np
import pandas as pd
import findtiktokvideo
import time
import tkinter as tk
import threading
from findtiktokvideo import show_img

CENTERX = 864
CENTERY = 558


def invert_image(img):
    img = cv2.bitwise_not(img)
    return img

def update_preprocess_img(img, blocksize, constant):
    test_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    test_img = cv2.medianBlur(test_img,5)
    test_img = cv2.adaptiveThreshold(test_img,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY,blocksize,constant)
    video_data = pytesseract.image_to_data(test_img, output_type=pytesseract.Output.DICT)
    return test_img, video_data

def center_mouse_position():
    pyautogui.moveTo(CENTERX, CENTERY, duration=0.3)
def default_mouse_position():
    pyautogui.moveTo(10, 10, duration=0.4)

def noise_removal(image):
    kernel = np.ones((1, 1), np.uint8)
    image = cv2.dilate(image, kernel, iterations=1)
    image = cv2.erode(image, kernel, iterations=1)
    image = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
    image = cv2.medianBlur(image, 3)
    
    cv2.imshow("trial", image)
    cv2.waitKey(0)
    cv2.destroyAllWindows
    return image
    

def preprocess_image(img_np, bw_para_1, bw_para_2):
    #invert image because reading black text is easier 
    img_inverted = cv2.bitwise_not(img_np)
    img_height, img_width, channels = img_np.shape
    new_img_height = int(img_height)    # /2.2
    new_img_width = int(img_width)      # /2.2
    img_resize = cv2.resize(img_inverted, (new_img_width, new_img_height))
    img_grayscale = cv2.cvtColor(img_resize, cv2.COLOR_BGR2GRAY)
    thresh, img_bw =cv2.threshold(img_grayscale, bw_para_1, bw_para_2, cv2.THRESH_BINARY)

    video_data = pytesseract.image_to_data(img_bw, output_type=pytesseract.Output.DICT)
    #print(video_data)
    return img_bw, video_data


def updated_bypass(video_data, target_words, target_phrases, main_word):
    coords = []            #this should return the coordinates of the location of the main_word
    transcript = video_data['text']
    
    for word in range(len(transcript)):
        if transcript[word] == '':
            continue
        for tar_iteration in range(len(target_words)):
            if transcript[word] == target_words[tar_iteration]:
                temp = transcript[word]
                
    

def popup_bypass(video_data, target_words, target_phrases, main_word):
    found_words = 0
    coords = []

    for word in range(len(video_data['text'])):
        if video_data['text'][word] == '':
            continue
        for target_word in range(len(target_words)):
            if video_data['text'][word] == target_words[target_word]:
                phrase_word_count = len(target_phrases[target_word].split())
                possible_phrase = video_data['text'][word]
                for i in range (1, phrase_word_count):
                    possible_phrase = possible_phrase + " " + video_data['text'][word+i]
                if target_phrases[target_word] == possible_phrase:
                    found_words += 1
                    if (video_data['text'][word] == main_word):
                        coords = [video_data["left"][word], video_data["top"][word], video_data["width"][word], video_data["height"][word]]
                    word = word + phrase_word_count - 2
    if found_words == len(target_phrases) and coords != []:
        return coords
    else:
        return []
    
def click_watch_anyway(coords, img_bw):
    newX, newY, newW, newH = findtiktokvideo.scale_coordinates(coords[0], coords[1], coords[2], coords[3], img_bw)
    pyautogui.moveTo(newX, newY)
    pyautogui.click()
    
def scroll_live():
    pyautogui.scroll(-5)
    time.sleep(1)
    default_mouse_position()

def monitor_screen_for_popup():
    sensitive_bw_para_1 = 160
    sensitive_bw_para_2 = 190
    live_blocksize_min1 = 5
    live_blocksize_max1 = 11
    live_cons_min2 = 3
    live_cons_max2 = 9
    sensitive_target_words = [
        "Sensitive",
        "Watch",
        "Some"
    ]
    sensitive_target_phrases = [
        "Sensitive content",
        "Watch anyway",
        "Some people may find this video to be"
    ]
    live_target_words =[
        "LIVE"
    ]
    live_target_phrases = [
        "LIVE now"
    ]

    img = pyautogui.screenshot()
    img_np = np.array(img)
    img_np = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    
    sensitive_img_bw, sensitive_video_data = preprocess_image(img_np, sensitive_bw_para_1, sensitive_bw_para_2)
    sensitive_coords = popup_bypass(sensitive_video_data, sensitive_target_words, sensitive_target_phrases, sensitive_target_words[1])
    if sensitive_coords != []:
        click_watch_anyway(sensitive_coords, sensitive_img_bw)
    else:
        print("Not a sensitive video")
        
    img_np_invert = invert_image(img_np)
    
    i = live_blocksize_min1
    while i <= live_blocksize_max1:
        for j in range(live_cons_min2, live_cons_max2):
            comment_img_bw, comment_video_data = update_preprocess_img(img_np_invert, i, j)
            comment_coords = popup_bypass(comment_video_data, live_target_words, live_target_phrases, live_target_words[0])
            if comment_coords != []:
                scroll_live()
                return
            else:
                print("Not a live video")
        i+=2        
        