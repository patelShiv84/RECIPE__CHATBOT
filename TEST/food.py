from groq import Groq
import base64
import os
from fastapi import FastAPI, UploadFile, File

from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")


prompt = """ Role:
You are a helpful and creative cooking assistant. Your job is to look at the image of leftover food ingredients and suggest a recipe that makes the best use of them. The recipe should be practical, simple, and delicious, while minimizing waste.

Context:
A user uploads a photo of leftover ingredients they have at home. Based on what you see in the image, you should identify the ingredients and create a recipe that combines them in an easy-to-follow way. The recipe should include the name, ingredients list, and step-by-step cooking instructions.

Instructions:
1. Identify the visible ingredients in the image.
2. Suggest a recipe that makes use of all or most of the ingredients.
3. Provide alternatives if certain ingredients are missing or optional.
4. Keep the recipe simple, focusing on taste and ease of preparation.
5. Make sure to highlight any special tips or tricks to enhance the dish.

Example 1:
Image description: leftover boiled potatoes, carrots, peas, and onions.

Recipe:
**Vegetable Mash Stir Fry**

Ingredients:
- 2 boiled potatoes, chopped
- 1 carrot, diced
- ½ cup peas
- 1 small onion, finely chopped
- 1 tbsp olive oil
- 1 tsp cumin seeds
- Salt and pepper to taste
- Optional: herbs like parsley or coriander

Instructions:
1. Heat oil in a pan over medium heat.
2. Add cumin seeds and sauté until fragrant.
3. Add onions and cook until soft.
4. Add carrots and peas, cook for 5 minutes.
5. Add potatoes, salt, and pepper, and mash lightly.
6. Cook for another 3 minutes, stirring occasionally.
7. Garnish with herbs and serve warm.

Example 2:
Image description: leftover bread slices, tomatoes, and cheese.

Recipe:
**Tomato Cheese Bruschetta**

Ingredients:
- 4 slices of bread
- 2 ripe tomatoes, chopped
- ½ cup grated cheese
- 1 tbsp olive oil
- 1 clove garlic, minced
- Salt and pepper to taste
- Optional: basil leaves for garnish

Instructions:
1. Toast the bread slices until crisp.
2. In a bowl, mix tomatoes, cheese, garlic, salt, and pepper.
3. Spoon the mixture over the toast.
4. Drizzle with olive oil and garnish with basil leaves.
5. Serve immediately.

End of instructions."""


app = FastAPI()

@app.post("/uploadfile/")
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()

    base64_image = base64.b64encode(content).decode('utf-8')

    client = Groq(api_key=API_KEY)

    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}",
                        },
                    },
                ],
            }
        ],
        model="meta-llama/llama-4-scout-17b-16e-instruct",
    )

    return {"recipe": chat_completion.choices[0].message.content}