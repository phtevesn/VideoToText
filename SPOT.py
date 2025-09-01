from time import sleep

INDIVIDUAL_VID_D = "resources/IndividualVideos/"
VID_D = "resources/Videos/"

#\b
def loading():
    lines = ['|', '\\', '-', '/']
    while True:    
        for line in lines:
            print(f'\r{line}', end='', flush=True)
            sleep(0.1)
            print('\b',  end='', flush=True)




