import base64
from typing import Literal, Union, cast

from langchain_core.messages import HumanMessage, BaseMessage
from langchain_ollama import ChatOllama

def encode_image(image_path: str) -> str:
    """Getting the base64 string"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")
    
def encode(image: Union[bytes, bytearray, memoryview]):
    return base64.b64encode(image).decode("utf-8")


def image_summarize(img_base64: str, mode: Literal["summarize", "analyze"]) -> str:
    """Make image summary"""
    chat = ChatOllama(model="moondream:v2")

    # Summary Prompt
    summary_prompt_text = """What's in this image?"""

    # Analysis Prompt
    analysis_prompt_text = """Please provide bullet point summaries for the image in each of the following categories:
    - Medium: 
    - Subject: 
    - Scene: 
    - Mood: 
    - Style: 
    - Artistic Influence or Movement: 
    - Website:  
    - Color: 
    - Lighting:
    - Additional Details: 

    If you don't know the answer for one of the categories, leave it blank."""


    image_url = f"data:image/jpeg;base64,{img_base64}"

    prompt = analysis_prompt_text if mode == "analyze" else summary_prompt_text

    msg: BaseMessage = chat.invoke(
        input=[
            HumanMessage(
                content=[
                    {
                        "type": "text", "text": prompt},
                    {"type": "image_url", "image_url": image_url},
                ]
            )
        ]
    )

    return cast(str, msg.content)

