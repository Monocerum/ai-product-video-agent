import os
import time

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = os.getenv("GEMINI_MODEL")

# Upload the video
video_file = client.files.upload(
    file="input/A001_12101546_C230.mp4"
)

print("Video uploaded. Waiting for processing...")

# Wait until Gemini finishes processing
while (
    not video_file.state
    or video_file.state.name != "ACTIVE"
):
    time.sleep(5)

    video_file = client.files.get(
        name=video_file.name
    )

print("Video is ready for analysis.")

# Ask Gemini to analyze the footage
response = client.models.generate_content(
    model=model,
    contents=[
        video_file,
        """
        Analyze this product video.

        Identify:
        1. What product is being shown.
        2. The different scenes and actions.
        3. The timestamps of important moments.
        4. Which moments would be useful for a
           polished product showcase.
        5. Which moments should be excluded.

        Return your findings in a structured format.
        """
    ]
)

print(response.text)