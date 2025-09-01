import cv2
import pyautogui
import time
import numpy as np
import openapps

CENTERX = 864
CENTERY = 558

#for testing   
def show_img(img):
    cv2.imshow('Frame view', img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

def canny_detection(img):
    #blur to reduce the noise in the edge detection - helpful for canny 
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5,5), 0)    
    canny = cv2.Canny(blur, threshold1=300, threshold2=400)
    return canny

def find_contours(img):
    img_copy = np.copy(img)
    _, thresholded = cv2.threshold(img_copy, 127, 255, cv2.THRESH_BINARY)  

    contours, _ = cv2.findContours(thresholded, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(thresholded, contours, -1, (0,0,255),2)
    rectangles = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w > 700 and h > 700: 
            rectangles.append((x, y, w, h))
            
    # Draw rectangles on the image
    output_image = cv2.cvtColor(thresholded, cv2.COLOR_GRAY2BGR)
    for (x, y, w, h) in rectangles:
        cv2.rectangle(output_image, (x, y), (x + w, y + h), (0, 255, 0), 2)

    #show_img(output_image)
    if rectangles:
        return rectangles[0]
    else:
        return None

def move_click_mouse(x, y):
    time.sleep(2)
    pyautogui.moveTo(x,y,duration=0.3)
    pyautogui.click()
def move_click_center():
    move_click_mouse(CENTERX, CENTERY)
def move_default_pos():
    pyautogui.moveTo(10, 10, duration=0.3)

#input needs to be grayscaled so it does not try to unpack a color 
def scale_coordinates(x, y, w, h, img):
    screenWidth, screenHeight = pyautogui.size()
    imageHeight, imageWidth = img.shape
    screenX = int(x * screenWidth / imageWidth)
    screenY = int(y * screenHeight / imageHeight)
    screenWidthScaled = int(w * screenWidth / imageWidth)
    screenHeightScaled = int(h * screenHeight / imageHeight)
    
    return screenX, screenY, screenWidthScaled, screenHeightScaled
    
def find_video():
    time.sleep(3)
    screenshot_img = pyautogui.screenshot()
    screenshot_img_np = np.array(screenshot_img)
    screenshot_img_np = cv2.cvtColor(screenshot_img_np, cv2.COLOR_RGB2BGR)
    image_cannied = canny_detection(screenshot_img_np)
    rect = find_contours(image_cannied)
    if rect is not None:
        unscaled_videoX, unscaled_videoY, unscaled_videoWidth, unscaled_videoHeight = rect
        videoX, videoY, videoWidth, videoHeight = scale_coordinates(
            unscaled_videoX, unscaled_videoY, unscaled_videoWidth, unscaled_videoHeight, image_cannied)
        return videoX, videoY, videoWidth, videoHeight
    else:
        # Handle the case when no rectangle is found, you can return default values or raise an exception
        return None
    # Move the mouse to the corresponding screen coordinates
    
def click_video_settings():
    time.sleep(3)
    result = find_video()
    if result is not None:
        screenX, screenY, screenWidthScaled, screenHeightScaled = result
        
        # Ensure screenX, screenY, screenWidthScaled, screenHeightScaled are numbers before using them
        if all(isinstance(val, (int, float)) for val in [screenX, screenY, screenWidthScaled, screenHeightScaled]):
            move_click_mouse(screenX + 20, screenY + 20)
            #move_click_mouse(screenX + screenWidthScaled - 20, screenY + 20)
            #move_click_mouse(screenX + screenWidthScaled + 200, screenY + 20)
            #openapps.clickImage()
            time.sleep(3)
            pyautogui.moveTo(10, 10, duration=0.5)
        else:
            print("Invalid coordinates detected.")
    else:
        print("No video found.")
        


