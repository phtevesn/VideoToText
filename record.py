import obsws_python as obs
import time
cl = None

def connect_to_ws():
    global cl 
    cl = obs.ReqClient(host='localhost', port=4455, password='divine2@', timeout=3)

def start_recording():
    if cl:
        cl.start_record()
    else:
        print("not connected to websocket")

async def stop_recording():

    if cl:
        cl.stop_record()
        '''
        status = cl.get_record_status()
        print(status.output_active)
        if status.output_active:
        '''
        await cl.stop_record()
    else:
        print("not connected to websocket")
