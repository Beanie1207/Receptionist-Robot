import os
import json
import numpy as np
from openai import OpenAI
from langchain.text_splitter import RecursiveCharacterTextSplitter

OPENAI_API_KEY = ""

client = OpenAI(api_key=OPENAI_API_KEY)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=20,
    separators=["\n\n", "\n", ". ", " ", ""]
)

with open("introduction.txt", "r", encoding="utf-8") as f:
    doc = f.read()

if __name__ == "__main__":
    chunked_doc = splitter.split_text(doc)
    emb_model = "text-embedding-3-small"
    embeddings = []
    BATCH = 64
    for i in range(0, len(chunked_doc), BATCH):
        batch = chunked_doc[i:i+BATCH]
        resp = client.embeddings.create(
            model=emb_model,
            input=batch
        )
        embeddings.extend([data.embedding for data in resp.data])
    vec_doc = np.array(embeddings, dtype=np.float32)
    with open("chunked_doc.json", "w", encoding="utf-8") as f:
        json.dump(chunked_doc, f, indent=4, ensure_ascii=False)
    np.save("vec_doc.npy", vec_doc)
    print(f"Saved {len(chunked_doc)} chunks, vectors shape = {vec_doc.shape}")
