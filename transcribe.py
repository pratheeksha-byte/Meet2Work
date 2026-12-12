import base64, os
from openai import OpenAI

def transcribe(wav, team):
    llm = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.getenv("LLM_BASE_URL") or None)
    res = llm.chat.completions.create(model=os.environ["LLM_MODEL"], messages=[{"role": "user", "content": [
        {"type": "text", "text": f"Transcribe this meeting, one line per speaker turn as 'Name: words'. Possible names: {team}. Use a name only if the audio makes it clear, otherwise 'Speaker 1'. Do not invent words. If there is no speech, return nothing."},
        {"type": "input_audio", "input_audio": {"data": base64.b64encode(wav).decode(), "format": "wav"}}]}])
    return res.choices[0].message.content or ""
