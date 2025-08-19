import os
import json
import requests
import numpy as np
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

with open("skills.json", "r") as f:
    employees = json.load(f)

skill_embeddings = {}
for emp in employees:
    for skill in emp["skills"]:
        if skill not in skill_embeddings:
            skill_embeddings[skill] = model.encode(skill)

app = Flask(__name__)

def cosine_sim(a, b):
    a, b = np.array(a), np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def open_modal(trigger_id):
    url = "https://slack.com/api/views.open"
    headers = {
        "Authorization": f"Bearer {SLACK_BOT_TOKEN}",
        "Content-type": "application/json"
    }
    modal = {
        "trigger_id": trigger_id,
        "view": {
            "type": "modal",
            "callback_id": "skills_modal",
            "title": {"type": "plain_text", "text": "Skill Search (AI)"},
            "submit": {"type": "plain_text", "text": "Search"},
            "blocks": [
                {
                    "type": "input",
                    "block_id": "skills_input",
                    "element": {
                        "type": "plain_text_input",
                        "action_id": "skills_action",
                        "placeholder": {"type": "plain_text", "text": "e.g., cloud infra, devops, machine learning"}
                    },
                    "label": {"type": "plain_text", "text": "What skills are you looking for?"}
                }
            ]
        }
    }
    requests.post(url, headers=headers, json=modal)

@app.route("/slack/command", methods=["POST"])
def slash_command():
    trigger_id = request.form.get("trigger_id")
    open_modal(trigger_id)
    return "", 200

@app.route("/slack/interactions", methods=["POST"])
def interactions():
    payload = json.loads(request.form["payload"])

    if payload["type"] == "view_submission" and payload["view"]["callback_id"] == "skills_modal":
        query = payload["view"]["state"]["values"]["skills_input"]["skills_action"]["value"]
        query_emb = model.encode(query)
        results = []
        for emp in employees:
            sims = [cosine_sim(query_emb, skill_embeddings[skill]) for skill in emp["skills"]]
            avg_sim = float(np.mean(sims))
            results.append((avg_sim, emp))
        results.sort(key=lambda x: x[0], reverse=True)

        response_text = f"🔎 Results for: *{query}*\n\n"
        for sim, emp in results[:5]:
            response_text += f"👤 {emp['name']} → {', '.join(emp['skills'])}  (relevance: {sim:.2f})\n"

        user_id = payload["user"]["id"]
        post_message(user_id, response_text.strip())

        return jsonify({"response_action": "clear"}) 

    return "", 200

def post_message(user, text):
    url = "https://slack.com/api/chat.postMessage"
    headers = {"Authorization": f"Bearer {SLACK_BOT_TOKEN}"}
    payload = {"channel": "C09AQ0E3P2B", "text": text}
    requests.post(url, headers=headers, json=payload)

if __name__ == "__main__":
    app.run(port=3000)

















# import json
# import numpy as np
# import openai

# # Load dataset
# with open("skills.json", "r") as f:
#     employees = json.load(f)

# # Precompute embeddings for skills

# from sentence_transformers import SentenceTransformer
# import numpy as np

# model = SentenceTransformer("all-MiniLM-L6-v2")

# def get_embedding(text):
#     return model.encode(text)


# def get_embedding(text):
#     resp = openai.Embedding.create(
#         input=text,
#         model="text-embedding-ada-002"
#     )
#     return resp["data"][0]["embedding"]

# skill_embeddings = {}
# for emp in employees:
#     for skill in emp["skills"]:
#         if skill not in skill_embeddings:
#             skill_embeddings[skill] = get_embedding(skill)

# # Helper: cosine similarity
# def cosine_sim(a, b):
#     a, b = np.array(a), np.array(b)
#     return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# # Function to search skills with AI
# def search_skills(query):
#     query_emb = get_embedding(query)

#     results = []
#     for emp in employees:
#         sims = [cosine_sim(query_emb, skill_embeddings[skill]) for skill in emp["skills"]]
#         avg_sim = float(np.mean(sims))
#         results.append((avg_sim, emp))

#     results.sort(key=lambda x: x[0], reverse=True)

#     # Pretty output
#     print(f"\n🔎 AI-powered results for: '{query}'\n")
#     for sim, emp in results:
#         print(f"👤 {emp['name']} → {', '.join(emp['skills'])}  (relevance: {sim:.2f})")

# # Example test runs
# if __name__ == "__main__":
#     search_skills("cloud infra and automation")
#     search_skills("machine learning")


# import json
# import numpy as np
# from flask import Flask, request, jsonify
# from sentence_transformers import SentenceTransformer

# # Load free embedding model (local, no API key needed)
# model = SentenceTransformer("all-MiniLM-L6-v2")

# # Load dataset
# with open("skills.json", "r") as f:
#     employees = json.load(f)

# # Precompute embeddings for skills
# skill_embeddings = {}
# for emp in employees:
#     for skill in emp["skills"]:
#         if skill not in skill_embeddings:
#             skill_embeddings[skill] = model.encode(skill)

# # Helper: cosine similarity
# def cosine_sim(a, b):
#     a, b = np.array(a), np.array(b)
#     return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# # Function to search skills with AI
# def search_skills(query):
#     query_emb = model.encode(query)

#     results = []
#     for emp in employees:
#         sims = [cosine_sim(query_emb, skill_embeddings[skill]) for skill in emp["skills"]]
#         avg_sim = float(np.mean(sims))
#         results.append((avg_sim, emp))

#     results.sort(key=lambda x: x[0], reverse=True)
#     # return [{"name": emp["name"], "skills": emp["skills"], "score": sim} for sim, emp in results]

#     # Pretty output
#     print(f"\n🔎 AI-powered results for: '{query}'\n")
#     for sim, emp in results:
#         print(f"👤 {emp['name']} → {', '.join(emp['skills'])}  (relevance: {sim:.2f})")

# # Interactive loop
# if __name__ == "__main__":
#     print("🚀 SkillSearch AI ready! Type a skill query (or 'exit' to quit).")
#     while True:
#         query = input("\nEnter skills to search: ")
#         if query.lower() in ["exit", "quit"]:
#             print("👋 Exiting SkillSearch. Goodbye!")
#             break
#         search_skills(query)


# app = Flask(__name__)

# @app.route("/search", methods=["GET"])
# def search():
#     query = request.args.get("q")
#     if not query:
#         return jsonify({"error": "Please provide a query using ?q="}), 400
    
#     results = search_skills(query)
#     return jsonify({"query": query, "results": results})

# if __name__ == "__main__":
#     app.run(port=5000, debug=True)

