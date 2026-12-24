
import soundcard as sc
import soundfile as sf

# Audio settings
SAMPLE_RATE = 48000
DURATION = 10

print("Searching for loopback audio device...")

# Find laptop speaker loopback
loopback_devices = [
    mic for mic in sc.all_microphones(include_loopback=True)
    if mic.isloopback
]

if not loopback_devices:
    raise RuntimeError("No loopback audio device found!")

speaker = loopback_devices[0]

print(f"Selected device: {speaker.name}")
print("\nRecording will start now!")
print("Play a YouTube video or music on your laptop.")

# Capture system audio
audio_data = speaker.record(
    samplerate=SAMPLE_RATE,
    numframes=SAMPLE_RATE * DURATION
)

# Save recording
sf.write("test_audio.wav", audio_data, SAMPLE_RATE)

print("\nRecording completed!")
print("Saved file: test_audio.wav")
print(f"Audio shape: {audio_data.shape}")
