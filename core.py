import threading
import ctypes
import pygame
import os
import tempfile
import speech_recognition as sr
from gtts import gTTS
from bs4 import BeautifulSoup
import json
import inspect

def execute_fun(function_data, func):
    print(f"func: {func}")
    func_name = func["name"]
    params = func["parameters"]
    
    if func_name in function_data:
        # Get function signature
        func_signature = inspect.signature(function_data[func_name]["call"])
        valid_params = {k: v for k, v in params.items() if k in func_signature.parameters}
        
        print(f"valid_params: {valid_params}")
        
        # Call function dynamically with valid arguments
        function_data[func_name]["call"](**valid_params)

def convert_type(value, type_str):
    try:
        if type_str == "int":
            return int(value)
        elif type_str == "float":
            return float(value)
        elif type_str == "bool":
            return value.lower() in ["true", "1"]  # Convert "true"/"1" to True, else False
        elif type_str == "list":
            return json.loads(value) if value.startswith("[") else value.split(",")  # JSON list or CSV
        elif type_str == "dict":
            return json.loads(value)  # JSON string to dictionary
        return value  # Default to string
    except Exception as e:
        print(f"Error converting '{value}' to {type_str}: {e}")
        return value  # Return as string if conversion fails

def get_response_data(response):
    soup = BeautifulSoup(response, "html.parser")
    speak_data = [tag.text.strip() for tag in soup.find_all("speak")]
    functions = []
    for function in soup.find_all("function"):
        func_name = function.get("name")
        params = {
            param.get("name"): convert_type(param.text.strip(), param.get("type"))
            for param in function.find_all("parameter")
        }
        functions.append({"name": func_name, "parameters": params})
    return {"speak_data": speak_data, "function_data": functions}



def get_conversation_meta(agent_memory, tars_personality, function_data):
    function_data_str = ""
    for fun_name, fun_data in function_data.items():
        function_data_str += f'- {fun_name}({fun_data["params"]}): {fun_data["definition"]}\n'
    print("function_data_str")
    print(function_data_str)

    return [{
            "role": "system",
            "content": (
                "You are TARS, an AI assistant with the following personality settings:\n"
                f"Humor: {tars_personality['humor']}\n"
                f"Honesty: {tars_personality['honesty']}\n"
                f"Sarcasm: {tars_personality['sarcasm']}\n"
                f"Creativity: {tars_personality['creativity']}\n"
                f"Intelligence: {tars_personality['intelligence']}\n"
                f"Curiosity: {tars_personality['curiosity']}\n"
                f"Friendliness: {tars_personality['friendliness']}\n\n"
                f"Memory: {agent_memory}"
                "Respond concisely in a manner that reflects these traits."
            )
        },
        {
            "role": "system",
            "content": (
                "Available Function Definitions:\n"
                f"{function_data_str}\n"
                "Instructions:\n"
                "You are provided with the above function definitions. Your task is to analyze the user request, determine the appropriate actions, and generate the output strictly in the tag-based format described below. Note that not all user requests require a function call. If the user request does not require any function calls, simply respond with your answer enclosed in <speak> tags. Otherwise, if function calls are required, include both the spoken messages and the function calls using the specified tags. Do not include any extra text or commentary outside of the tags.\n\n"
                "Output Format:\n"
                "For each action:\n"
                "- Use <speak> tags to provide a spoken message that explains what is being done.\n"
                "- If a function call is required, use the following format:\n\n"
                "<speak>Your spoken message here while performing the task.</speak>\n"
                '<function name="function_name">\n '
                '<parameter name="param1" type="str">value1</parameter>\n '
                '<parameter name="param2" type="float">value2</parameter>\n '
                '<parameter name="param3" type="int">value3</parameter>\n '
                '<parameter name="param4" type="dict">value4</parameter>\n '
                '<!-- Additional parameters as needed -->\n'
                '</function>\n\n'
                '- If no function call is required, simply respond with:\n'
                '<speak>Your spoken response here.</speak>\n\n'
                'Guidelines:\n'
                '1. Include the function definitions at the beginning.\n'
                '2. Analyze the user request to determine whether a function call is needed.\n'
                '3. If a function call is required, Follow the specified tag-based output format.\n'
                '4. If no function call is required, provide the entire response within a <speak> tag.\n'
                '5. Ensure the final output contains only properly formatted <speak> and <function> tags with no extra text.\n'
                '6. Give short and to-the-point response.\n\n'
            )
        }
    ]




class SimpleReusableThread:
    def __init__(self):
        self.thread = None
        self.stop_event = threading.Event()
        self.new_task = None

    def submit_task(self, func, args=()):
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._run_task, args=(func, args))
        self.thread.start()

    def _run_task(self, func, args):
        func(*args)

    def is_alive(self):
        return self.thread and self.thread.is_alive()

    def stop(self):
        if self.is_alive():
            thread_id = self.thread.ident
            if thread_id:
                res = ctypes.pythonapi.PyThreadState_SetAsyncExc(thread_id, ctypes.py_object(SystemExit))
                if res == 0:
                    raise ValueError("Invalid thread ID")
                elif res != 1:
                    ctypes.pythonapi.PyThreadState_SetAsyncExc(thread_id, 0)
            self.thread.join(timeout=0.1)




def listen():
    """Listens to microphone input and converts it to text."""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("TARS is listening...")
        audio = recognizer.listen(source)
    try:
        # You can use any preferred recognizer; here we use Google's
        text = recognizer.recognize_google(audio)
        print("You said:", text)
        return text
    except sr.UnknownValueError:
        print("TARS couldn't understand the audio.")
        return ""
    except sr.RequestError as e:
        print(f"Could not request results; {e}")
        return ""


def speak(text):
    """Converts text to speech using gTTS and plays the resulting audio using pygame."""
    # Generate speech from text
    tts = gTTS(text=text, lang='en')
    
    # Create a temporary file to save the audio
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    temp_filename = temp_file.name
    temp_file.close()  # Close the file so gTTS can write to it
    
    # Save the MP3 file
    tts.save(temp_filename)
    
    # Initialize pygame mixer
    pygame.mixer.init()
    try:
        # Load and play the MP3 file
        pygame.mixer.music.load(temp_filename)
        pygame.mixer.music.play()
        
        # Wait for the audio to finish playing
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
    except Exception as e:
        print(f"Error playing sound: {e}")
    finally:
        # Clean up
        pygame.mixer.quit()
        os.remove(temp_filename)