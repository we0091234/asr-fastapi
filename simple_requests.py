import requests
import os
import time

file_path =r"audios/123.mp3"
url = "http://127.0.0.1:9050/asr"
time1 = time.time()
with open(file_path, 'rb') as f:
    files = {'audio': (os.path.basename(file_path), f, 'audio/mpeg')}
    # data = {
    #             'language': "auto",
    #             'use_itn': True,
    #             'batch_size_s': 60,
    #             'merge_vad': True,
    #             'merge_length_s': 15
    #         }
            
    
    response = requests.post(url, files=files)
    time_gap = time.time() - time1
    print(response.status_code,response.json(),time_gap," s")