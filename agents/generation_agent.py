# agents/generation_agent.py

import os
from dotenv import load_dotenv
from openai import OpenAI

class GenerationAgent:
    def __init__(self):
        load_dotenv()
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def create_ads(self, patterns_path: str):
        # 1) Read the patterns JSON (as text)
        with open(patterns_path, "r", encoding="utf-8") as f:
            patterns_text = f.read()

        # 2) Read the generation prompt template
        prompt_path = os.path.join("prompts", "generation_prompt.md")
        with open(prompt_path, "r", encoding="utf-8") as f:
            template = f.read()

        # 3) Inject the patterns JSON into the template
        full_prompt = template.replace("{{PATTERNS_JSON}}", patterns_text)

        # 4) Call the OpenAI API with the full prompt
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": full_prompt
                }
            ],
        )

        content = response.choices[0].message.content

        # 5) Save the full response to a single file
        os.makedirs("output", exist_ok=True)
        output_path = os.path.join("output", "generated_ads.txt")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)

        print(f"[Generation Agent] Ads + AI-ready prompts created → {output_path}")
        return output_path
