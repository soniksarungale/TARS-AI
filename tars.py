from openai import OpenAI
import time
from helpers import *
from core import *


NEBIUS_API_KEY = ""

client = OpenAI(
    base_url="https://api.studio.nebius.ai/v1/",
    api_key=NEBIUS_API_KEY
)

# Define TARS’s personality settings
tars_personality = {
    'humor': 0.8,
    'honesty': 0.85,
    'sarcasm': 0.3,
    'creativity': 0.6,
    'intelligence': 0.9,
    'curiosity': 0.8,
    'friendliness': 0.9
}
conversation_history = []
agent_memory = []

def update_personality(humor: float, honesty: float, sarcasm: float, creativity: float, intelligence: float, curiosity: float, friendliness: float):
    global tars_personality
    tars_personality = {
        'humor': humor,
        'honesty': honesty,
        'sarcasm': sarcasm,
        'creativity': creativity,
        'intelligence': intelligence,
        'curiosity': curiosity,
        'friendliness': friendliness
    }
    
def remember(sentence: str):
    global agent_memory
    agent_memory.append(sentence)

function_data = {
    "update_personality": {
        "call": update_personality,
        "params": "humor: float, honesty: float, sarcasm: float, creativity: float, intelligence: float, curiosity: float, friendliness: float",
        "definition": "Update humor, honesty, sarcasm, creativity, intelligence, curiosity, friendliness."
    },
    "remember": {
        "call": remember,
        "params": "sentence: str",
        "definition": "Remember important information about user.",
    }
}



def think(user_input, tars_personality, function_data):
    """
    Appends the user's input to the conversation history, sends the entire
    conversation context to the LLM API, and returns the assistant's response.
    """
    global conversation_history
    global agent_memory

    conversation_meta = get_conversation_meta(agent_memory, tars_personality, function_data)
    
    conversation_history.append(
        {
            "role": "user", 
            "content": f"User Request: {user_input}"
        }
    )
    conversation = conversation_meta + conversation_history

    try:
        response = client.chat.completions.create(
            model="meta-llama/Meta-Llama-3.1-405B-Instruct",
            max_tokens=512,
            messages=conversation,
            temperature=0.1,
            top_p=0.9,
            extra_body={"top_k": 50},
        )
        # Extract and append TARS's reply to the conversation history
        reply = response.choices[0].message.content.strip()
        conversation_history.append({"role": "assistant", "content": reply})
        return reply
    except Exception as e:
        error_msg = f"Error communicating with Nebius AI: {str(e)}"
        conversation_history.append({"role": "assistant", "content": error_msg})
        return error_msg
    
def main():
    print("Say 'exit' or 'quit' to end the conversation.")
    thread_manager = SimpleReusableThread()
    while True:
        user_input = listen()
        #user_input = 'Can you increase humor to 95%'

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("Goodbye!")
            break
        
        if user_input:
            if "stop" in user_input and thread_manager.is_alive():
                thread_manager.stop()
                continue
            response = think(user_input, tars_personality, function_data)

            print(response)
            response_inst = get_response_data(response)

            print(response_inst)

            speak_data = response_inst["speak_data"]
            fun_data = response_inst["function_data"]
            if len(speak_data) != len(fun_data):
                if len(speak_data) > 0:
                    if thread_manager.is_alive():
                        thread_manager.stop()
                    speach = ". ".join(speak_data)
                    print(speach)
                    thread_manager.submit_task(speak, (speach,))
                
                if len(fun_data) > 0:
                    for i, func in enumerate(fun_data):
                        execute_fun(function_data, func)
            else:
                for i, speach in enumerate(speak_data):
                    if thread_manager.is_alive():
                        thread_manager.stop()
                    thread_manager.submit_task(speak, (speach,))
                    execute_fun(function_data, fun_data[i])

            print("---------------- New Memory ---------------")
            print(agent_memory)
            print("---------------- tars_personality ---------------")
            print(tars_personality)

                
            
            #response = "Hello test this is sample output text so this is not going be too much big so test so big what can be done so lets stop this conversation in middle so now this should work"
            #print("TARS:", response)
        
            #thread_manager.submit_task(speak, (response,))
            #speak(response)
            


if __name__ == '__main__':
    main()
