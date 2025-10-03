import os
import json
import re
import time
import numpy as np
from gtts import gTTS
import pygame
import speech_recognition as sr
from openai import OpenAI

OPENAI_API_KEY = 

OUTPUT_FILE = "output"
INFORMATION_FILE = "informations.json"
CONVERSATION_FILE = "conversation.json"
AUDIO_FILE_FORMAT = [".mp3", ".wav"]

client = OpenAI(api_key=OPENAI_API_KEY)
EMB_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o-mini"

vec_doc = np.load("vec_doc.npy")
with open("chunked_doc.json", "r", encoding="utf-8") as f:
    chunked_doc = json.load(f)

if os.path.exists(INFORMATION_FILE):
    with open(INFORMATION_FILE, 'r', encoding='utf-8') as f:
        information = json.load(f)
else:
    information = {}

if os.path.exists(CONVERSATION_FILE):
    with open(CONVERSATION_FILE, 'r', encoding='utf-8') as f:
        conversation_history = json.load(f)
else:
    conversation_history = []

pygame.init()
pygame.mixer.init()

def cosine_similarity(a, b):
    return abs(a.dot(b)) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b))

def vector_search(query_vector, top_k=5, threshold=0.8):
    similarity = cosine_similarity(vec_doc, query_vector)
    top_index = np.argsort(similarity[np.argwhere(similarity >= threshold)].reshape(-1))[-top_k:].tolist()
    return top_index

def embed_text(text: str) -> np.ndarray:
    resp = client.embeddings.create(model=EMB_MODEL, input=text)
    return np.array(resp.data[0].embedding, dtype=np.float32)

def gpt_response(user_text: str) -> str:
    q_vec = embed_text(user_text)
    top_idx = vector_search(q_vec, top_k=5, threshold=0.15)
    relevant_chunks = [chunked_doc[i] for i in top_idx]
    system_prompt = (
        "Bạn là iVASTBot đến từ Viện Hàn lâm Khoa học và Công nghệ Việt Nam. "
        "Trả lời NGẮN GỌN, chính xác, lịch sự bằng tiếng Việt. "
        "Nếu câu hỏi ngoài phạm vi tài liệu, hãy nói không chắc và gợi ý hỏi lại."
    )
    context_block = (
        "Các đoạn thông tin có thể hữu ích (trích từ cơ sở tri thức):\n"
        + "\n---\n".join(relevant_chunks)
    )
    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        temperature=0.2,
        max_tokens=400,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": context_block},
            {"role": "user", "content": f"Câu hỏi của người dùng: {user_text}"},
        ],
    )
    text = resp.choices[0].message.content.strip()
    text = re.sub(r"\*", "", text)
    return text

def text_to_speech(text, output_file, lang='vi'):
    try:
        tts = gTTS(text=text, lang=lang)
        path = output_file + AUDIO_FILE_FORMAT[0]
        tts.save(path)
        pygame.mixer.music.load(path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.2)
    except Exception as e:
        print(f"Error TTS: {e}")

def speech_to_text():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Hãy nói gì đó...")
        try:
            audio = r.listen(source, timeout=5)
            text = r.recognize_google(audio, language="vi-VN")
            print(f"Bạn đã nói: {text}")
            return text
        except sr.UnknownValueError:
            print("Không thể nhận diện giọng nói.")
        except sr.RequestError as e:
            print(f"Lỗi dịch vụ Google Speech Recognition: {e}")

def main():
    global conversation_history
    while True:
        try:
            text = speech_to_text()
            if not text:
                continue
            reply = gpt_response(text)
            text_to_speech(reply, OUTPUT_FILE)
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
            conversation_history.append({"user": text, "bot": reply})
            if len(conversation_history) > 20:
                conversation_history = conversation_history[-20:]
            with open(CONVERSATION_FILE, "w", encoding="utf-8") as f:
                json.dump(conversation_history, f, indent=4, ensure_ascii=False)
        except sr.WaitTimeoutError:
            text_to_speech("Tôi có thể giúp gì cho bạn", OUTPUT_FILE)

if __name__ == "__main__":
    main()
