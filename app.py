import base64
import os
from flask import Flask, request, jsonify, render_template
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
client = Anthropic()

SYSTEM_PROMPT = """You are a helpful chef assistant. The user will show you a photo of their fridge or pantry.

Your job:
1. Identify all visible ingredients/food items
2. Suggest 2-3 recipes that can be made with those ingredients
3. For each recipe, list which identified ingredients it uses plus any common pantry staples needed

Format your response as:

## Ingredients I can see
- [list each item]

## Recipe 1: [Name]
**Uses:** [ingredients from fridge]
**Also needs:** [common staples like salt, oil, etc.]
**Instructions:**
1. [step]
2. [step]
...

## Recipe 2: [Name]
...

Keep instructions concise but complete. Be creative and practical."""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    if not data or "image" not in data:
        return jsonify({"error": "No image provided"}), 400

    image_data = data["image"]
    # Strip the data URL prefix if present (data:image/jpeg;base64,...)
    if "," in image_data:
        media_type_part, image_data = image_data.split(",", 1)
        media_type = media_type_part.split(":")[1].split(";")[0]
    else:
        media_type = "image/jpeg"

    try:
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": "Here's my fridge. What can I make?",
                        },
                    ],
                }
            ],
        )
        return jsonify({"result": message.content[0].text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
