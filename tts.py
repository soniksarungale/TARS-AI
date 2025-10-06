# from TTS.api import TTS

# # Use a lightweight model
# model_name = "tts_models/en/ljspeech/tacotron2-DDC"

# # Initialize TTS
# tts = TTS(model_name=model_name)

# def text_to_speech(text, output_file="output.wav"):
#     tts.tts_to_file(text=text, file_path=output_file)
#     print(f"Speech saved to {output_file}")

# # Example usage
# text_to_speech("Hello, this is a test for lightweight text-to-speech synthesis.")


# from bark import generate_audio
# from scipy.io.wavfile import write

# text = "Hello! I am using Bark AI for Text-to-Speech. How do I sound?"
# audio_array = generate_audio(text)

# write("output.wav", 24000, audio_array)  # Save the audio file

from gtts import gTTS
import os

text = "नमस्ते! यह जीटीटीएस का उपयोग करते हुए एक परीक्षण भाषण है।"
tts = gTTS(text=text, lang="hi", tld="co.in", slow=False)

tts.save("hindi_in.mp3")  # Save as an MP3 file
#os.system("start output.mp3")  # Play audio on Windows
