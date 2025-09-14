from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import base64
from groq import Groq

from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")


app = FastAPI()

# Allow CORS for all origins during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prompt template with dynamic user preference
prompt_template = """ Role:
You are a helpful and creative cooking assistant. Your job is to look at the image of leftover food ingredients or use the provided list to suggest a recipe that makes the best use of them. The recipe should be practical, simple, and delicious, while minimizing waste.

Context:
A user uploads a photo of leftover ingredients or provides a list of ingredients they have at home. Based on what you see or the listed ingredients, create a recipe that combines them in an easy-to-follow way. The recipe should include the name, ingredients list, and step-by-step cooking instructions.

Instructions:
1. Identify the visible or listed ingredients.
2. Suggest a recipe that makes use of all or most of the ingredients.
3. Provide alternatives if certain ingredients are missing or optional.
4. Keep the recipe simple, focusing on taste and ease of preparation.
5. Highlight any special tips or tricks to enhance the dish.
6. Consider the user's preference: {user_prompt}

Structure the response like this:

Hello there! 😊 I'd be delighted to provide the full recipe for the {recipe_name}. Here is everything you need to know from start to finish.

Let's get cooking!

📝 Ingredients List
Here's what you'll need to gather:

- Ingredient 1
- Ingredient 2
...

🧑‍🍳 Step-by-Step Instructions
Follow these steps for a perfect dish:

1. Step one...
2. Step two...

✨ Special Tips
To make it even better:

- Tip one...
- Tip two...

End of instructions.
"""

@app.post("/uploadfile/")
async def upload_file(
    file: UploadFile = File(None),
    ingredients: str = Form(""),
    prompt_text: str = Form("")
):
    image_data = None
    if file:
        content = await file.read()
        image_data = base64.b64encode(content).decode('utf-8')

    client = Groq(api_key=API_KEY)

    final_prompt = prompt_template.format(user_prompt=prompt_text, recipe_name="delicious dish")

    user_content = [{"type": "text", "text": final_prompt}]
    if image_data:
        user_content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{image_data}"
            }
        })
    if ingredients.strip():
        user_content.append({
            "type": "text",
            "text": f"Ingredients list: {ingredients.strip()}"
        })

    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": user_content
            }
        ],
        model="meta-llama/llama-4-scout-17b-16e-instruct",
    )

    return {"recipe": chat_completion.choices[0].message.content}