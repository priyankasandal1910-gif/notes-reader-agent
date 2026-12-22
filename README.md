# 📚 Notes Reader Agent

An AI-powered PDF assistant that transforms static study notes into interactive learning material. Upload your PDFs, ask questions, generate summaries, and create quizzes using AI.

## ✨ Features

- 📄 **PDF Upload:** Upload and process study materials.
- 💬 **Question Answering:** Ask questions and get answers based on PDF content.
- 📝 **Smart Summarization:** Generate concise summaries of documents.
- 🧠 **Quiz Generation:** Create quizzes from uploaded notes.
- 🔍 **Relevant Information Retrieval:** Retrieve matching content using BM25.
- 🤖 **AI-Powered Responses:** Generate context-aware answers using Groq API and Qwen LLM.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | User interface |
| Groq API | LLM integration |
| Qwen LLM | Response generation |
| BM25 | Information retrieval |
| PyPDF | PDF text extraction |

## ⚙️ How It Works

1. User uploads a PDF document.
2. Text is extracted from the PDF.
3. Extracted content is divided into smaller chunks.
4. BM25 retrieves relevant chunks based on the user's query.
5. Relevant context is passed to the Qwen model through Groq API.
6. The model generates a context-aware response.

**Workflow:**

`PDF → Text Extraction → Chunking → BM25 Retrieval → Groq API (Qwen) → Response`

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/priyankasandal1910-gif/notes-reader-agent.git
```

### 2. Navigate to the Project

```bash
cd notes-reader-agent
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

Create a `.env` file in the project directory:

```env
GROQ_API_KEY=your_groq_api_key
```

### 5. Run the Application

```bash
streamlit run app.py
```

## 🔐 Security

Keep your API keys private. Never commit `.env` or other secret files to GitHub.

## 🌐 Live Demo

[Try Notes Reader Agent](https://notes-reader-agent.streamlit.app/)

## 👩‍💻 Author

**Priyanka Sandal**

- GitHub: [@priyankasandal1910-gif](https://github.com/priyankasandal1910-gif)

---

⭐ If you find this project useful, don't forget to star the repository!
