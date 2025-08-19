# SkillSyncAI – AI-Powered Skill Search in Slack

SkillSyncAI is a **Slack-integrated AI skill search assistant**.  
It allows you to run a custom Slack command (e.g., `/findskill`) and search for employees based on their skills using **semantic search**.  

Instead of plain keyword matching, it uses **Hugging Face embeddings** + **cosine similarity** to understand natural queries like:  
- `"cloud infra"`  
- `"frontend developer"`  
- `"data pipelines"`

…and returns the most relevant employees from your dataset.

---

## 🚀 Tech Stack

- **Python 3.9+** → Backend  
- **Flask** → Web server for Slack endpoints  
- **Slack API** → Slash command + bot messaging  
- **ngrok** → Expose local server to the internet  
- **Hugging Face Inference API** → Free embeddings (`sentence-transformers/all-MiniLM-L6-v2`)  
- **NumPy** → Similarity computation  

---