import speech_recognition as sr

def listen_for_keyword_and_capture():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    print("Listening for the keyword...")

    with mic as source:
        recognizer.adjust_for_ambient_noise(source)
        while True:
            try:
                audio = recognizer.listen(source)
                text = recognizer.recognize_google(audio).lower()      
                print("Raw: ", text)
                if "jarvis" in text:                    
                    print("Captured sentence: ", text)

            except sr.UnknownValueError:
                pass  # Ignore unrecognized audio
            except sr.RequestError:
                print("Error: Speech Recognition service not available")
                break

if __name__ == "__main__":
    listen_for_keyword_and_capture()
