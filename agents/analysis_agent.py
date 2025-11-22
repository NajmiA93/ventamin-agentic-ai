import os
import json
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

class AnalysisAgent:
    def __init__(self):
        load_dotenv()
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def analyze_ads(self, dataset_path: str) -> str:
        df = pd.read_csv(dataset_path)

        # Combine brand + text for a small batch analysis
        ads_snippets = []
        for _, row in df.iterrows():
            text = f"Brand: {row['brand']}\nType: {row['ad_type']}\nCopy: {row['primary_text']}\nHeadline: {row['headline']}\nCTA: {row['cta']}"
            ads_snippets.append(text)

        ads_block = "\n\n---\n\n".join(ads_snippets)

        prompt = f"""
You are a marketing analyst.

Analyze the following competitor ads for AG1, IM8 and Loop.
For all ads together, identify:

1. Recurring hooks (list 5–10).
2. Recurring benefit claims.
3. Common CTAs.
4. Typical tone of voice.
5. Visual style (based on the copy).
6. Opportunities for a new brand, Ventamin, to differentiate while staying performance-focused.

Ads:
{ads_block}

Return your answer as clear structured JSON with keys:
"hooks", "benefits", "ctas", "tone", "visual_style", "opportunities".
"""

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
        )

        content = response.choices[0].message.content

        # Save as JSON text (not strict parsing, for simplicity)
        os.makedirs("data", exist_ok=True)
        patterns_path = os.path.join("data", "patterns.json")
        with open(patterns_path, "w", encoding="utf-8") as f:
            f.write(content)

        print(f"[Analysis Agent] Pattern report → {patterns_path}")
        return patterns_path
