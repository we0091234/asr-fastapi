from funasr import AutoModel
from funasr.utils.postprocess_utils import rich_transcription_postprocess
import time
model_dir = "./SenseVoiceSmall"
vad_model="./speech_fsmn_vad_zh-cn-16k-common-pytorch"

model = AutoModel(
    model=model_dir,
    vad_model=vad_model,
    # model_version="v2.0.4",
    vad_kwargs={"max_single_segment_time": 30000},
    device="cuda:0",
)

# en
time1 = time.time()
res = model.generate(
    input=f"audios/123.mp3",
    cache={},
    language="auto",  # "zn", "en", "yue", "ja", "ko", "nospeech"
    use_itn=True,
    batch_size_s=60,
    merge_vad=True,  #
    merge_length_s=15,
)
text = rich_transcription_postprocess(res[0]["text"])
time2 = time.time()
print(text,time2-time1," s")