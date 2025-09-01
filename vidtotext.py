import os
import whisper
import SPOT
import multiprocessing

model = whisper.load_model("base", device="cuda")

#return array of strings 
def vid_to_db():
    vidTranscripts = []
    load_process = multiprocessing.Process(target=SPOT.loading)
    load_process.start()
    for vid in os.listdir(SPOT.INDIVIDUAL_VID_D):
        text = audio_to_text(vid)
        vidTranscripts.append(text)
    load_process.join()
    return vidTranscripts

#returns string
def audio_to_text(videoname, path=SPOT.INDIVIDUAL_VID_D):
    pathname = path+videoname
    result = model.transcribe(pathname)
    return result["text"]

