# # app/kb/service.py

# from sqlalchemy.orm import Session
# from groq import Groq
# import os
# import requests

# from app.kb.ingestion import extract_text, chunk_text
# from app.kb.vector_store import add_chunks, query_chunks
# from app.kb.model import KBChunk

# client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# print("🔑 GROQ_API_KEY from env:", os.getenv("GROQ_API_KEY"))

# # ---------------------------
# # SIMPLE SESSION MEMORY
# # ---------------------------
# LAST_TECH_ISSUE = None
# LAST_OS = "windows"

# # ---------------------------
# # YOUTUBE HELPER
# # ---------------------------
# YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")


# def get_youtube_videos(query: str, limit=2):
#     try:
#         url = "https://www.googleapis.com/youtube/v3/search"

#         params = {
#             "part": "snippet",
#             "q": query,
#             "type": "video",
#             "maxResults": limit,
#             "key": YOUTUBE_API_KEY,
#         }

#         res = requests.get(url, params=params).json()

#         videos = []
#         for item in res.get("items", []):
#             video_id = item["id"]["videoId"]
#             videos.append(f"https://www.youtube.com/watch?v={video_id}")

#         return videos

#     except Exception as e:
#         print("YouTube API error:", e)
#         return []


# # ---------------------------
# # OS DETECTION
# # ---------------------------
# def detect_os(text: str):
#     text = text.lower()

#     if "mac" in text or "macbook" in text or "macos" in text:
#         return "mac"
#     if "linux" in text or "ubuntu" in text:
#         return "linux"

#     return "windows"


# # ---------------------------
# # VIDEO INTENT DETECTION
# # ---------------------------
# def is_video_request(text: str):
#     text = text.lower()
#     video_words = ["video", "youtube", "tutorial", "watch", "show video"]
#     return any(w in text for w in video_words)


# # ---------------------------
# # EXTRACT VIDEO TOPIC
# # ---------------------------
# def extract_video_topic(text):
#     text = text.lower()
#     for w in ["video", "youtube", "tutorial", "show", "give", "watch"]:
#         text = text.replace(w, "")
#     return text.strip()


# # ---------------------------
# # INGEST DOCUMENT
# # ---------------------------
# def ingest_document(db: Session, doc):
#     try:
#         text = extract_text(doc.file_path, doc.file_type)

#         if not text or len(text.strip()) == 0:
#             doc.status = "Failed (no text)"
#             db.commit()
#             return

#         chunks = chunk_text(text)

#         for chunk in chunks:
#             db.add(KBChunk(document_id=doc.id, content=chunk))

#         db.commit()

#         metadata = [
#             {
#                 "title": doc.title,
#                 "category": doc.category,
#                 "document_id": doc.id,
#             }
#             for _ in chunks
#         ]

#         add_chunks(chunks, metadata)

#         doc.chunk_count = len(chunks)
#         doc.status = "Indexed"
#         db.commit()

#         print(f"✅ KB indexed: {doc.title} ({len(chunks)} chunks)")

#     except Exception as e:
#         print("INGEST ERROR:", e)
#         doc.status = "Failed"
#         db.commit()


# # ---------------------------
# # ANSWER QUESTION
# # ---------------------------
# def answer_question(db: Session, question: str):
#     global LAST_TECH_ISSUE, LAST_OS

#     # ---------------------------
#     # VIDEO REQUEST HANDLING
#     # ---------------------------
#     if is_video_request(question):
#         topic = extract_video_topic(question)

#         if not topic and LAST_TECH_ISSUE:
#             topic = LAST_TECH_ISSUE
#             os_type = LAST_OS
#         else:
#             os_type = detect_os(topic)

#         if topic:
#             videos = get_youtube_videos(topic + f" {os_type} fix tutorial")

#             return {
#                 "answer": "Here’s a tutorial that may help:",
#                 "videos": videos,
#                 "intent": "video",
#                 "source": "youtube",
#                 "confidence": 1.0,
#                 "suggest_ticket": False
#             }

#     # ---------------------------
#     # VECTOR SEARCH
#     # ---------------------------
#     result = query_chunks(question)

#     retrieved_docs = result.get("documents", [[]])[0]
#     distances = result.get("distances", [[]])[0]

#     documents = []
#     SIMILARITY_THRESHOLD = 1.0

#     for doc_text, dist in zip(retrieved_docs, distances):
#         if dist < SIMILARITY_THRESHOLD:
#             documents.append(doc_text)

#     context = "\n\n".join(documents) if documents else ""

#     # ---------------------------
#     # FALLBACK (NO KB MATCH)
#     # ---------------------------
#     # FIND THIS ENTIRE BLOCK (remove all of it):
#     if not context:
#         LAST_TECH_ISSUE = question
#         LAST_OS = detect_os(question)

#         try:
#             fallback_prompt = f"""
# You are a helpful IT support assistant.

# User OS: {LAST_OS}

# Provide concise troubleshooting steps.

# User question:
# {question}
# """

#             response = client.chat.completions.create(
#                 model="llama-3.1-8b-instant",
#                 messages=[{"role": "user", "content": fallback_prompt}],
#                 temperature=0.4
#             )

#             llm_answer = response.choices[0].message.content.strip()

#         except Exception as e:
#             print("Fallback LLM error:", e)
#             llm_answer = "I can help troubleshoot that issue."

#         return {
#             "answer": llm_answer,
#             "intent": "llm_fallback",
#             "source": "llm",
#             "confidence": 0.5,
#             "suggest_ticket": False
#         }


# # REPLACE WITH THIS:
#     if not context:
#         it_keywords = [
#             "laptop", "computer", "wifi", "network", "internet",
#             "password", "login", "system", "software", "hardware",
#             "printer", "screen", "keyboard", "mouse", "error",
#             "crash", "slow", "virus", "malware", "install",
#             "update", "windows", "mac", "linux", "email",
#             "phone", "mobile", "app", "browser", "file",
#             "folder", "access", "permission", "account", "firewall",
#             "ram", "storage", "disk", "cpu", "driver", "bluetooth"
#         ]

#         question_lower = question.lower()
#         is_it_related = any(k in question_lower for k in it_keywords)

#         if not is_it_related:
#             return {
#                 "answer": "I'm sorry, I can only help with IT and support related questions. Please create a support ticket if you need human assistance!",
#                 "intent": "out_of_scope",
#                 "source": "kb",
#                 "confidence": 0.0,
#                 "suggest_ticket": True
#             }

#         # IT related but not in KB → GROQ answers
#         try:
#             fallback_prompt = f"""
# You are an IT helpdesk support assistant.
# Answer ONLY IT and technical support questions.
# Be concise and give numbered steps.
# User OS: {detect_os(question)}
# Question: {question}
# """
#             response = client.chat.completions.create(
#                 model="llama-3.1-8b-instant",
#                 messages=[{"role": "user", "content": fallback_prompt}],
#                 temperature=0.3
#             )
#             llm_answer = response.choices[0].message.content.strip()

#         except Exception as e:
#             print("Fallback LLM error:", e)
#             llm_answer = "Please create a support ticket and our agent will help you!"

#         return {
#             "answer": llm_answer,
#             "intent": "llm_fallback",
#             "source": "llm",
#             "confidence": 0.5,
#             "suggest_ticket": False
#         }
#     # ---------------------------
#     # KB + LLM ANSWER
#     # ---------------------------
#     LAST_TECH_ISSUE = question
#     LAST_OS = detect_os(question)

#     prompt = f"""
# You are an IT helpdesk support assistant.

# User OS: {LAST_OS}

# Rules:
# - Answer like a real support engineer
# - Be concise
# - Use numbered steps when needed
# - Use ONLY the context
# - Do NOT invent information
# - Provide steps specific to the OS

# Context:
# {context}

# User question:
# {question}
# """

#     try:
#         response = client.chat.completions.create(
#             model="llama-3.1-8b-instant",
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0.3
#         )

#         answer_text = response.choices[0].message.content.strip()

#     except Exception as e:
#         print("GROQ ERROR:", e)
#         answer_text = "Something went wrong. Please try again."

#     return {
#         "answer": answer_text,
#         "intent": "kb_answer",
#         "source": "kb",
#         "confidence": 0.85,
#         "suggest_ticket": False
#     }





# app/kb/service.py

from sqlalchemy.orm import Session
from groq import Groq
import os
import requests

from app.kb.ingestion import extract_text, chunk_text
from app.kb.vector_store import add_chunks, query_chunks
from app.kb.model import KBChunk

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

print("🔑 GROQ_API_KEY from env:", os.getenv("GROQ_API_KEY"))

# ---------------------------
# CONVERSATION MEMORY
# ✅ Stores last 10 messages per session
# ---------------------------
conversation_history = []
MAX_HISTORY = 10

LAST_TECH_ISSUE = None
LAST_OS = "windows"

# ---------------------------
# YOUTUBE HELPER
# ---------------------------
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")


def get_youtube_videos(query: str, limit=2):
    try:
        url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "part": "snippet",
            "q": query,
            "type": "video",
            "maxResults": limit,
            "key": YOUTUBE_API_KEY,
        }
        res = requests.get(url, params=params).json()
        videos = []
        for item in res.get("items", []):
            video_id = item["id"]["videoId"]
            videos.append(f"https://www.youtube.com/watch?v={video_id}")
        return videos
    except Exception as e:
        print("YouTube API error:", e)
        return []


# ---------------------------
# OS DETECTION
# ---------------------------
def detect_os(text: str):
    text = text.lower()
    if "mac" in text or "macbook" in text or "macos" in text:
        return "mac"
    if "linux" in text or "ubuntu" in text:
        return "linux"
    return "windows"


# ---------------------------
# VIDEO INTENT DETECTION
# ---------------------------
def is_video_request(text: str):
    text = text.lower()
    video_words = ["video", "youtube", "tutorial", "watch", "show video"]
    return any(w in text for w in video_words)


# ---------------------------
# EXTRACT VIDEO TOPIC
# ---------------------------
def extract_video_topic(text):
    text = text.lower()
    for w in ["video", "youtube", "tutorial", "show", "give", "watch"]:
        text = text.replace(w, "")
    return text.strip()


# ---------------------------
# SUPPORTED TOPIC CHECK
# ---------------------------
SUPPORTED_KEYWORDS = [
    # IT
    "laptop", "computer", "wifi", "network", "internet",
    "password", "login", "system", "software", "hardware",
    "printer", "screen", "keyboard", "mouse", "error",
    "crash", "slow", "virus", "malware", "install",
    "update", "windows", "mac", "linux", "email",
    "phone", "mobile", "app", "browser", "file",
    "folder", "access", "permission", "account", "firewall",
    "ram", "storage", "disk", "cpu", "driver", "bluetooth",
    "monitor", "cable", "usb", "port", "server", "database",
    "not working", "issue", "problem", "help", "support",
    "fix", "broken", "cant", "cannot", "unable", "failed",
    # HR
    "salary", "leave", "hr", "payroll", "attendance",
    "holiday", "resignation", "offer", "appraisal",
    "insurance", "benefits", "onboarding", "policy",
    # Facilities
    "ac", "air condition", "chair", "desk", "parking",
    "pantry", "lift", "elevator", "electricity", "light",
    "water", "cleaning", "maintenance", "office", "room",
    "projector", "whiteboard", "facility", "building"
]


def is_supported_topic(question: str) -> bool:
    question_lower = question.lower()
    return any(k in question_lower for k in SUPPORTED_KEYWORDS)


# ---------------------------
# ✅ GET FAQ CONTEXT FROM DB
# ---------------------------
def get_faq_context(db: Session, question: str) -> str:
    try:
        from app.faqs.model import FAQ
        faqs = db.query(FAQ).all()

        if not faqs:
            return ""

        question_lower = question.lower()
        matched = []

        for faq in faqs:
            # Check if question words match FAQ question
            faq_words = faq.question.lower().split()
            if any(word in question_lower for word in faq_words if len(word) > 3):
                matched.append(f"Q: {faq.question}\nA: {faq.answer}")

        if matched:
            return "\n\n".join(matched[:3])  # top 3 matching FAQs

        return ""

    except Exception as e:
        print("FAQ fetch error:", e)
        return ""


# ---------------------------
# INGEST DOCUMENT
# ---------------------------
def ingest_document(db: Session, doc):
    try:
        text = extract_text(doc.file_path, doc.file_type)

        if not text or len(text.strip()) == 0:
            doc.status = "Failed (no text)"
            db.commit()
            return

        chunks = chunk_text(text)

        for chunk in chunks:
            db.add(KBChunk(document_id=doc.id, content=chunk))

        db.commit()

        metadata = [
            {
                "title": doc.title,
                "category": doc.category,
                "document_id": doc.id,
            }
            for _ in chunks
        ]

        add_chunks(chunks, metadata)

        doc.chunk_count = len(chunks)
        doc.status = "Indexed"
        db.commit()

        print(f"✅ KB indexed: {doc.title} ({len(chunks)} chunks)")

    except Exception as e:
        print("INGEST ERROR:", e)
        doc.status = "Failed"
        db.commit()


# ---------------------------
# ANSWER QUESTION
# ---------------------------
def answer_question(db: Session, question: str):
    global LAST_TECH_ISSUE, LAST_OS, conversation_history

    # ---------------------------
    # STEP 1: VIDEO REQUEST
    # ---------------------------
    if is_video_request(question):
        topic = extract_video_topic(question)
        if not topic and LAST_TECH_ISSUE:
            topic = LAST_TECH_ISSUE
            os_type = LAST_OS
        else:
            os_type = detect_os(topic)
        if topic:
            videos = get_youtube_videos(topic + f" {os_type} fix tutorial")
            return {
                "answer": "Here's a tutorial that may help:",
                "videos": videos,
                "intent": "video",
                "source": "youtube",
                "confidence": 1.0,
                "suggest_ticket": False
            }

    # ---------------------------
    # STEP 2: TOPIC CHECK
    # ---------------------------
    if not is_supported_topic(question):
        return {
            "answer": "⚠️ I can only help with IT, HR, and Facilities related questions. For anything else, please create a support ticket and our agent will assist you!",
            "intent": "out_of_scope",
            "source": "kb",
            "confidence": 0.0,
            "suggest_ticket": True
        }

    # ---------------------------
    # STEP 3: CHECK FAQs FIRST
    # ✅ New - searches FAQ table in DB
    # ---------------------------
    faq_context = get_faq_context(db, question)

    # ---------------------------
    # STEP 4: VECTOR SEARCH IN KB
    # ---------------------------
    result = query_chunks(question)
    retrieved_docs = result.get("documents", [[]])[0]
    distances = result.get("distances", [[]])[0]

    documents = []
    SIMILARITY_THRESHOLD = 1.0

    for doc_text, dist in zip(retrieved_docs, distances):
        if dist < SIMILARITY_THRESHOLD:
            documents.append(doc_text)

    kb_context = "\n\n".join(documents) if documents else ""

    # Combine FAQ + KB context
    combined_context = ""
    if faq_context:
        combined_context += f"FAQ Knowledge:\n{faq_context}\n\n"
    if kb_context:
        combined_context += f"Knowledge Base:\n{kb_context}"

    # ---------------------------
    # STEP 5: BUILD CONVERSATION
    # ✅ Adds memory of previous messages
    # ---------------------------
    LAST_TECH_ISSUE = question
    LAST_OS = detect_os(question)

    # Add current question to history
    conversation_history.append({
        "role": "user",
        "content": question
    })

    # Keep only last MAX_HISTORY messages
    if len(conversation_history) > MAX_HISTORY:
        conversation_history = conversation_history[-MAX_HISTORY:]

    # ---------------------------
    # STEP 6: NO CONTEXT AT ALL
    # → GROQ with strict prompt + memory
    # ---------------------------
    if not combined_context:
        try:
            system_msg = {
                "role": "system",
                "content": """You are a strict helpdesk support assistant.
You ONLY answer questions about:
- IT support (laptops, wifi, software, hardware)
- HR queries (salary, leave, attendance, policies)
- Facilities (office equipment, maintenance, building)

If question is NOT about above topics reply ONLY:
'I can only help with IT, HR, and Facilities questions.
Please create a support ticket for other queries.'

Be concise. Use numbered steps if needed."""
            }

            # ✅ Send full conversation history to GROQ
            messages = [system_msg] + conversation_history

            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                temperature=0.1
            )
            llm_answer = response.choices[0].message.content.strip()

            # ✅ Save bot response to history
            conversation_history.append({
                "role": "assistant",
                "content": llm_answer
            })

        except Exception as e:
            print("Fallback LLM error:", e)
            llm_answer = "Please create a support ticket and our agent will help you!"

        return {
            "answer": llm_answer,
            "intent": "llm_fallback",
            "source": "llm",
            "confidence": 0.5,
            "suggest_ticket": False
        }

    # ---------------------------
    # STEP 7: CONTEXT FOUND
    # → Answer from FAQ + KB + memory
    # ---------------------------
    system_msg = {
        "role": "system",
        "content": f"""You are an IT helpdesk support assistant.
User OS: {LAST_OS}

Rules:
- Answer like a real support engineer
- Be concise
- Use numbered steps when needed
- Use ONLY the context provided
- Do NOT invent information
- Give steps specific to the OS
- Remember previous conversation context

Context:
{combined_context}"""
    }

    # ✅ Send full conversation history to GROQ
    messages = [system_msg] + conversation_history

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            temperature=0.3
        )
        answer_text = response.choices[0].message.content.strip()

        # ✅ Save bot response to history
        conversation_history.append({
            "role": "assistant",
            "content": answer_text
        })

    except Exception as e:
        print("GROQ ERROR:", e)
        answer_text = "Something went wrong. Please try again."

    return {
        "answer": answer_text,
        "intent": "kb_answer",
        "source": "kb",
        "confidence": 0.85,
        "suggest_ticket": False
    }