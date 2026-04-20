import os
from openai import AsyncOpenAI
from config import OPENAI_API_KEY

client = AsyncOpenAI(api_key=OPENAI_API_KEY)

async def transcribe_audio(file_path: str) -> str:
    with open(file_path, "rb") as audio_file:
        transcript = await client.audio.transcriptions.create(
            model="whisper-1", 
            file=audio_file
        )
    return transcript.text

async def process_text_for_obsidian(text: str) -> dict:
    prompt = f"""
    Ты ассистент технического продакт-менеджера. Твоя задача:
    1. Проанализировать текст или транскрипт голоса.
    2. Выделить главную суть (саммари).
    3. Подобрать 2-3 релевантных тега.
    4. Придумать короткий заголовок (без спецсимволов).
    
    Верни результат строго в формате Markdown:
    ---
    title: "<заголовок>"
    date_created: {{DATE}}
    tags:
      - <тег1>
      - <тег2>
    ---
    # <заголовок>
    
    ## Саммари
    <твое саммари>
    
    ## Исходник
    {text}
    """
    
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    
    result = response.choices[0].message.content
    
    # Парсим title для имени файла
    title_line = [line for line in result.split('\n') if line.startswith('title:')]
    if title_line:
        filename = title_line[0].replace('title:', '').replace('"', '').replace("'", '').strip() + ".md"
    else:
        filename = "Idea.md"
        
    return {"filename": filename, "content": result}
