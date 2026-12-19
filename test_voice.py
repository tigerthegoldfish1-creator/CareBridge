
from faster_whisper import WhisperModel

print("Loading speech recognition model...")

model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

print("Model loaded!")

audio_file = "recording.mp3"

segments, info = model.transcribe(audio_file)

print("Detected language:", info.language)

for segment in segments:
    print(segment.text)
