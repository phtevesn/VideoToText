import numpy as np
import cv2
import os
import datetime
import pytesseract
import ffmpeg
import SPOT
import multiprocessing

def preprocess_img(img):
    img = cv2.bitwise_not(img)
    test_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, test_img = cv2.threshold(test_img, 127, 255, cv2.THRESH_BINARY)
    test_img = noise_removal(test_img)
    return test_img

def noise_removal(image):
    kernel = np.ones((1, 1), np.uint8)
    image = cv2.dilate(image, kernel, iterations=1)
    image = cv2.erode(image, kernel, iterations=1)
    image = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
    #image = cv2.medianBlur(image, 3)
    return image

current_date = datetime.datetime.now()
cur_date = current_date.strftime('%m-%d-%Y') 
cur_date_obs_format = current_date.strftime('%d-%m-%Y')
tiktokheart = cv2.imread("resources/tiktoklikes.png")
tiktokheart = preprocess_img(tiktokheart)

def show_img(img):
    cv2.imshow('Frame view', img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

def resize_hearts(img):
    new_width = int(img.shape[1] * 0.5)  
    new_height = int(img.shape[0] * 0.5)
    resized_img = cv2.resize(img, (new_width, new_height))
    return resized_img


def crop_bottom_right(img, width, height):
    img_height, img_width = img.shape[:2]
    cropped_img = img[img_height - height:img_height, img_width - width:img_width]
    return cropped_img

def find_likes(img):
    img = crop_bottom_right(img, 800, 800)
    img = preprocess_img(img)
    result = cv2.matchTemplate(img, tiktokheart, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
    heartx = max_loc[0] - 10
    hearty = max_loc[1] 
    hearth, heartw = tiktokheart.shape
    heartw += 20
    hearth += 40
    img = img[hearty:hearty+hearth, heartx:heartx+heartw] 
    return img
    
def process_likes(img):
    if img is None:
        print("Img not received")
        return -1
    try:
        img = cv2.bitwise_not(img)  
        video_data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        print(video_data['text'])
        for word in range(len(video_data['text'])):
            if video_data['text'][word] != '':
                return video_data['text'][word]
    except Exception as e:
        print(f"Error processing fram: {e}")
        return -1
    return -1

def trim(in_file, out_file, start, end):
    if (end - start) > 3:
        full_out_file = os.path.join(SPOT.INDIVIDUAL_VID_D, out_file)

        if os.path.exists(full_out_file):
            os.remove(full_out_file)

        (
            ffmpeg
            .input(in_file)
            .filter_("atrim", start=start, end=end)
            .filter_("asetpts", "PTS-STARTPTS")
            .output(full_out_file, format='wav')
            .run()
        )
    
def check_vid_created():
    file_path = "/home/phtevenubuntu/SlangDataCollection/resources/Videos/tiktok"+ cur_date_obs_format+".mkv"
    if os.path.isfile(file_path):
        return file_path
    else:
        return "-1"


def split_video(video_name):
    unique = video_name[:-3]
    video = SPOT.VID_D + video_name
    cap = cv2.VideoCapture(video)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    ret = True
    video_iteration = 0
    init_likes = 0
    init_timestamp = 0
    video_title = cur_date + str(video_iteration) + ".wav"
    
    height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
    fps = cap.get(cv2.CAP_PROP_FPS)
    #output_video = cv2.VideoWriter(new_video_title, cv2.videoWriter_fourcc(*"MP4V"), fps, (width, height))
    
    for frame in range(frame_count):
        ret, img = cap.read()
        if ret == False:
            trim(video, video_title, init_timestamp, cur_timestamp)
            break
        else:
            if frame%10 == 0:
                cur_likes = process_likes(find_likes(img))
                if (init_likes != cur_likes):
                    init_likes = cur_likes
                    
                    cur_timestamp = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0  #works after .read() by just finding where it is in video
                    
                    trim(video, video_title, init_timestamp, cur_timestamp)
                    
                    init_timestamp = cur_timestamp
                    video_iteration+=1
                    
                    video_title = unique + str(video_iteration)  + ".wav"
    cap.release()

import emailer

def split_videos():
    videolist = os.listdir(SPOT.VID_D)
    if len(videolist) > 0:
        pool = multiprocessing.Pool()
        pool.map(split_video, videolist)
        pool.close()
        pool.join()
    




