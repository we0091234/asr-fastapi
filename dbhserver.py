import sys
sys.path.append("..")

import os
import random
import time
import hashlib
import re
import threading
import json
from funasr import AutoModel
from flask import Flask, request, jsonify, Response
from logging_config import logger
from train import preprocess, train
from callback_guanxin import callback

app = Flask(__name__)

req_type_no_sample = "1"
req_type_small_sample = "2"

@app.route('/')
def hello():
    logger.info(f'success')
    logger.warning(f'failed')
    return 'hello flask'

@app.route('/nosample/virtual_man_id', methods=['POST'])
def upload_audio():
    if 'audio' not in request.files:
        logger.warning(f'input params miss')
        response = {
            'code': "3002",
            'msg': "no audio received",
            'virtualman_id': ""
        }
        return jsonify(response)

    if 'text' not in request.form:
        logger.warning(f'input params miss')
        response = {
            'code': "3002",
            'msg': "no text received",
            'virtualman_id': ""
        }
        return jsonify(response)

    save_dir = '/workspace/data/refaudio'
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    audio_file = request.files['audio']
    text_value = request.form.get('text')

    random_number = random.randint(100000, 999999)
    now_time = int(time.time())
    random_with_timestamp = str(random_number).encode('utf-8') + str(now_time).encode('utf-8')
    md5_hash = hashlib.md5()
    md5_hash.update(random_with_timestamp)
    file_name = req_type_no_sample + "_" + md5_hash.hexdigest() + ".wav"
    # 定义vid
    vid = file_name

    file_path = os.path.join(save_dir, file_name)
    audio_file.save(file_path)

    check_res_pass = voice_text_check(file_path, text_value)
    if not check_res_pass:
        os.remove(file_path)
        logger.warning(f'voice authorization not pass')
        response = {
            'code': "3001",
            'msg': "voice authorization not pass",
            'virtualman_id': ""
        }
        return jsonify(response)


    response = {
        'code': "2000",
        'msg': "succ",
        'virtualman_id': vid
    }
    return jsonify(response)

@app.route('/smallsample/virtual_man_id', methods=['POST'])
def upload_and_train():
    if 'audio' not in request.files:
        logger.warning(f'input params miss')
        response = {
            'code': "3002",
            'msg': "no audio received",
            'virtualman_id': ""
        }
        return jsonify(response)

    if 'ref_audio' not in request.files:
        logger.warning(f'input params miss')
        response = {
            'code': "3002",
            'msg': "no ref_audio received",
            'virtualman_id': ""
        }
        return jsonify(response)

    if 'text' not in request.form:
        logger.warning(f'input params miss')
        response = {
            'code': "3002",
            'msg': "no text received",
            'virtualman_id': ""
        }
        return jsonify(response)


    ref_dir = '/workspace/data/refaudio'
    long_audio_dir = '/workspace/data/longaudio'
    if not os.path.exists(ref_dir):
        os.makedirs(ref_dir)
    if not os.path.exists(long_audio_dir):
        os.makedirs(long_audio_dir)

    ref_audio_file = request.files['ref_audio']
    long_audio_file = request.files['audio']
    text_value = request.form.get('text')
    ext = ""
    if 'ext' in request.form:
        ext = request.form.get('ext')

    random_number = random.randint(100000, 999999)
    now_time = int(time.time())
    random_with_timestamp = str(random_number).encode('utf-8') + str(now_time).encode('utf-8')
    md5_hash = hashlib.md5()
    md5_hash.update(random_with_timestamp)
    file_name = req_type_small_sample + "_" + md5_hash.hexdigest() + ".wav"
    # 定义vid
    vid = file_name

    ref_audio_file_path = os.path.join(ref_dir, file_name)
    ref_audio_file.save(ref_audio_file_path)

    check_res_pass = voice_text_check(ref_audio_file_path, text_value)
    if not check_res_pass:
        os.remove(ref_audio_file_path)
        logger.warning(f'voice authorization not pass')
        response = {
            'code': "3001",
            'msg': "voice authorization not pass",
            'virtualman_id': ""
        }
        return jsonify(response)
    
    long_audio_file_path = os.path.join(long_audio_dir, file_name)
    long_audio_file.save(long_audio_file_path)
    # Async call train
    thread = threading.Thread(target=train_and_callback, args=(long_audio_file_path, vid, ext))
    thread.start()


    response = {
        'code': "2000",
        'msg': "succ",
        'virtualman_id': vid
    }
    return jsonify(response)

@app.route('/asr', methods=['POST'])
def voice_asr():
    if 'audio' not in request.files:
        logger.warning(f'input params miss')
        response = {
            'code': "3002",
            'msg': "no audio received",
            'text': ""
        }
        return jsonify(response)


    save_dir = 'temp_uploads/audio'
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    audio_file = request.files['audio']

    random_number = random.randint(100000, 999999)
    now_time = int(time.time())
    random_with_timestamp = str(random_number).encode('utf-8') + str(now_time).encode('utf-8')
    md5_hash = hashlib.md5()
    md5_hash.update(random_with_timestamp)
    file_name = md5_hash.hexdigest() + ".wav"

    file_path = os.path.join(save_dir, file_name)
    audio_file.save(file_path)
    logger.info(f'get audio succ, start asr')

    asr_res = voice_asr(file_path)

    try:
        os.remove(file_path)
    except:
        pass

    response = {
        'code': "2000",
        'msg': "succ",
        'text': asr_res
    }
    response = json.dumps(response, ensure_ascii=False)
    return Response(response, mimetype='application/json')


def voice_asr(wav_file):
    model = AutoModel(model="tools/asr/models/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch", model_revision="v2.0.4")
    asr_text = model.generate(input = wav_file)[0]["text"]
    asr_text = re.sub(r'[^\u4e00-\u9fff]', '', asr_text)
    return asr_text

def voice_text_check(wav_file, text):
    model = AutoModel(model="/workspace/tools/asr/models/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch", model_revision="v2.0.4")
    asr_text = model.generate(input = wav_file)[0]["text"]
    text = re.sub(r'[^\u4e00-\u9fff]', '', text)
    asr_text = re.sub(r'[^\u4e00-\u9fff]', '', asr_text)

    logger.info(f'asr_text:{asr_text}, text:{text}')

    return text == asr_text

def train_and_callback(long_audio_file_path, vid,ext):
    preprocess_succ, info = preprocess(long_audio_file_path, vid)
    print(info)
    if preprocess_succ:
        logger.info(f'vid:{vid} preprocess finished')
        train_succ, info = train(vid)
        print(train_succ)
        print(info)
        if train_succ:
            logger.info(f'vid:{vid} train finished')
            callback(vid, ext, train_succ, "train succ")
        else:
            logger.warning(f'vid:{vid} train failed')
            callback(vid, ext, train_succ, "train failed")
    else:
        logger.warning(f'vid:{vid} preprocess failed')
        callback(vid, ext, False, "preprocess failed")



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9050)
