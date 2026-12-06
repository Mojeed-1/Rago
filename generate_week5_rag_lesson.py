from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Preformatted, KeepTogether
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics


OUTPUT = r"C:\ANSAR\Week_5_Embeddings_and_RAG_Lesson_Note.pdf"


def register_fonts():
    paths = [
        (r"C:\Windows\Fonts\segoeui.ttf", "Segoe", r"C:\Windows\Fonts\segoeuib.ttf", "Segoe-Bold"),
        (r"C:\Windows\Fonts\consola.ttf", "Consola", r"C:\Windows\Fonts\consolab.ttf", "Consola-Bold"),
    ]
    for regular, reg_name, bold, bold_name in paths:
        try:
            pdfmetrics.registerFont(TTFont(reg_name, regular))
            pdfmetrics.registerFont(TTFont(bold_name, bold))
        except Exception:
            pass


register_fonts()

doc = SimpleDocTemplate(
    OUTPUT,
    pagesize=A4,
    rightMargin=16 * mm,
    leftMargin=16 * mm,
    topMargin=17 * mm,
    bottomMargin=16 * mm,
    title="Week 5: Embeddings and Retrieval-Augmented Generation",
    author="AI-Assisted Course Material",
)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="TitleCustom", parent=styles["Title"], fontName="Segoe-Bold",
    fontSize=24, leading=29, alignment=TA_CENTER, textColor=colors.HexColor("#17324D"),
    spaceAfter=8 * mm,
))
styles.add(ParagraphStyle(
    name="Subtitle", parent=styles["Normal"], fontName="Segoe",
    fontSize=12, leading=17, alignment=TA_CENTER, textColor=colors.HexColor("#4A6277"),
))
styles.add(ParagraphStyle(
    name="H1Custom", parent=styles["Heading1"], fontName="Segoe-Bold",
    fontSize=17, leading=21, textColor=colors.HexColor("#17324D"),
    spaceBefore=4 * mm, spaceAfter=3 * mm,
))
styles.add(ParagraphStyle(
    name="H2Custom", parent=styles["Heading2"], fontName="Segoe-Bold",
    fontSize=13, leading=17, textColor=colors.HexColor("#2D5F87"),
    spaceBefore=3 * mm, spaceAfter=2 * mm,
))
styles.add(ParagraphStyle(
    name="BodyCustom", parent=styles["BodyText"], fontName="Segoe",
    fontSize=9.3, leading=13.2, textColor=colors.HexColor("#20272E"),
    spaceAfter=2 * mm,
))
styles.add(ParagraphStyle(
    name="BulletCustom", parent=styles["BodyText"], fontName="Segoe",
    fontSize=9.3, leading=13.2, leftIndent=5 * mm, firstLineIndent=-3 * mm,
    bulletIndent=0, textColor=colors.HexColor("#20272E"), spaceAfter=1.2 * mm,
))
styles.add(ParagraphStyle(
    name="CodeCustom", parent=styles["Code"], fontName="Consola",
    fontSize=7.2, leading=9.2, textColor=colors.HexColor("#1E2A32"),
    borderColor=colors.HexColor("#CED7DF"), borderWidth=0.5,
    borderPadding=3 * mm, backColor=colors.HexColor("#F5F7F9"),
))
styles.add(ParagraphStyle(
    name="Callout", parent=styles["BodyText"], fontName="Segoe",
    fontSize=9.1, leading=12.8, textColor=colors.HexColor("#17324D"),
    borderColor=colors.HexColor("#73A3C5"), borderWidth=0.8,
    borderPadding=3 * mm, backColor=colors.HexColor("#EDF4F8"),
))


def P(text, style="BodyCustom"):
    return Paragraph(text, styles[style])


def bullets(items):
    return [P("• " + item, "BulletCustom") for item in items]


def code(text):
    return Preformatted(text.strip("\n"), styles["CodeCustom"])


def heading(text, level=1):
    return P(text, "H1Custom" if level == 1 else "H2Custom")


def table(rows, widths=None):
    t = Table(rows, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17324D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Segoe-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Segoe"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("LEADING", (0, 0), (-1, -1), 10.5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#AEBBC7")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F4F7F9")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def on_page(canvas, page_doc):
    canvas.saveState()
    canvas.setFillColor(colors.HexColor("#17324D"))
    canvas.rect(0, A4[1] - 8 * mm, A4[0], 8 * mm, fill=1, stroke=0)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#617580"))
    canvas.drawString(16 * mm, 8 * mm, "Week 5 • Embeddings and Retrieval-Augmented Generation")
    canvas.drawRightString(A4[0] - 16 * mm, 8 * mm, str(page_doc.page))
    canvas.restoreState()


story = []

# Cover
story += [
    Spacer(1, 28 * mm),
    P("WEEK 5", "Subtitle"),
    Spacer(1, 4 * mm),
    P("Embeddings and<br/>Retrieval-Augmented Generation", "TitleCustom"),
    P("Postgraduate Lesson Note & Practical Laboratory Guide", "Subtitle"),
    Spacer(1, 12 * mm),
]

course_table = table([
    [P("<b>Section</b>"), P("<b>Details</b>")],
    [P("Duration"), P("Five teaching days (Days 21–25)")],
    [P("Core objective"), P("Ground LLM answers in private, current documents with traceable citations.")],
    [P("Delivery"), P("Concept notes, code demonstrations, laboratory exercises, evaluation, and mini-project.")],
    [P("Primary stack"), P("LangChain, Sentence Transformers, Chroma/pgvector/Qdrant/Pinecone, and RAGAS.")],
], [42 * mm, 122 * mm])
story += [course_table, Spacer(1, 8 * mm)]
story += [P("<b>By the end of Week 5, a learner should be able to design, implement, evaluate, and improve an end-to-end RAG system.</b>", "Callout"),
          PageBreak()]

# Overview
story += [heading("Module at a Glance", 1)]
story += [P(
    "Retrieval-Augmented Generation (RAG) joins information retrieval with language generation. "
    "It lets a model answer from a supplied evidence set instead of relying only on parameters learned during training."
)]
objectives = [
    "Explain the offline indexing and online answering phases.",
    "Choose chunking strategies, chunk sizes, overlap, and metadata.",
    "Compare embedding models and vector indexes: flat, HNSW, and IVF.",
    "Implement dense, sparse, and hybrid retrieval.",
    "Use query rewriting, HyDE, and cross-encoder re-ranking.",
    "Evaluate retrieval and generation separately.",
    "Build a cited RAG assistant over a real private or public document set.",
]
story += bullets(objectives)
story += [heading("The End-to-End Architecture", 2)]
architecture = [
    ["Phase", "Steps", "Main output"],
    ["Offline indexing", "Ingest → clean → chunk → embed → store", "Searchable vector and text indexes"],
    ["Online retrieval", "Rewrite/query → retrieve → filter → re-rank", "Top evidence passages"],
    ["Online generation", "Prompt assembly → answer → citation check", "Cited, evidence-grounded response"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(architecture)], [38 * mm, 72 * mm, 54 * mm]),
          Spacer(1, 3 * mm)]
story += [P(
    "<b>Key principle:</b> RAG is not only “put documents in a vector database.” "
    "Quality depends on corpus preparation, retrieval, evidence assembly, prompting, and measurement."
)]

story += [heading("Week 5 Daily Schedule", 2)]
schedule = [
    ["Day", "Focus", "Hands-on outcome"],
    ["21", "Why RAG, document loading, chunking", "Chunked corpus with provenance metadata"],
    ["22", "Embeddings, vector stores, indexing", "Queryable vector index"],
    ["23", "Dense, sparse, hybrid, re-ranking", "Hybrid retrieval experiment"],
    ["24", "Generation and evaluation", "Cited answer with RAGAS-style report"],
    ["25", "Advanced patterns and mini-project", "Week deliverable and quiz"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(schedule)], [15 * mm, 74 * mm, 75 * mm])]

story += [PageBreak(), heading("Day 21: RAG Pipeline and Document Chunking", 1)]
story += [P("<b>Learning objective.</b> Explain why RAG is useful and prepare a corpus for retrieval.")]
story += [heading("1. When RAG Is Appropriate", 2)]
story += bullets([
    "The knowledge changes frequently or is private.",
    "Answers must be traceable to source documents.",
    "The corpus is too large or unsuitable for repeated model fine-tuning.",
    "The system must avoid unsupported claims or policy violations.",
])
story += [P(
    "<b>RAG is not a substitute for correct permissions, secure storage, or a good base model.</b> "
    "It reduces some hallucination risks but can still synthesize misleading answers from incomplete or contradictory evidence."
)]

story += [heading("2. Chunking Strategies", 2)]
chunk_table = [
    ["Strategy", "Best use", "Risk"],
    ["Fixed-size", "Uniform, rapid baseline", "Splits headings or sentences"],
    ["Recursive", "General documents", "Needs tuneable separators"],
    ["Semantic", "Technical prose", "More computation; tune similarity threshold"],
    ["Structure-aware", "Headings, tables, forms", "Parser-dependent"],
    ["Hierarchical", "Long reports and manuals", "More complex indexing and merge logic"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(chunk_table)], [34 * mm, 65 * mm, 65 * mm])]

story += [heading("Chunk-Size Guidance", 2)]
story += bullets([
    "<b>Small chunks (100–300 tokens):</b> precise retrieval, weaker surrounding context.",
    "<b>Medium chunks (300–800 tokens):</b> practical default for policy, article, and report passages.",
    "<b>Large chunks (800–1,500 tokens):</b> richer context, lower retrieval ranking precision.",
    "<b>Overlap:</b> start with 10–20% of chunk size to preserve boundaries; tune using a retrieval test set.",
])

story += [heading("Lab 21A: Load and Chunk a Corpus", 2)]
story += [code("""
# requirements:
# pip install langchain langchain-community langchain-text-splitters pypdf

from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

docs = []
for pdf in Path("documents").glob("*.pdf"):
    loaded = PyPDFLoader(str(pdf)).load()
    for page in loaded:
        page.metadata["source"] = pdf.name
        page.metadata["document_type"] = "policy"
        page.metadata["tenant"] = "training"
    docs.extend(loaded)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=700,
    chunk_overlap=100,
    separators=["\\n\\n", "\\n", ". ", " ", ""],
    length_function=len,
)

chunks = splitter.split_documents(docs)
print(f"Pages: {len(docs)} | Chunks: {len(chunks)}")
for c in chunks[:3]:
    print(c.metadata, c.page_content[:180].replace("\\n", " "))
""")]

story += [P("<b>Provenance rule:</b> every chunk should retain source, page or section, revision date, tenant or authorization scope, and content type. Never retrieve or display documents the caller cannot access.")]
story += [heading("Lab 21B: Structure-Aware Markdown Chunking", 2)]
story += [code("""
from langchain_text_splitters import MarkdownHeaderTextSplitter

headers = [
    ("#", "title"),
    ("##", "section"),
    ("###", "subsection"),
]

splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers)
text = open("policy.md", encoding="utf-8").read()
sections = splitter.split_text(text)

for section in sections:
    section.metadata["source"] = "policy.md"
    section.metadata["document_type"] = "policy"
print(sections[:2])
""")]

story += [heading("Day 21 Checkpoint", 2)]
story += bullets([
    "What is lost when a paragraph is split across chunks?",
    "Which metadata fields are essential for access control and citations?",
    "Create two chunk configurations and compare them on five known questions.",
])

story += [PageBreak(), heading("Day 22: Embeddings and Vector Stores", 1)]
story += [P("<b>Learning objective.</b> Convert text into semantic vectors and choose an appropriate storage/index strategy.")]
story += [heading("1. Embedding Basics", 2)]
story += [P(
    "An embedding model maps text to a numeric vector. Semantically similar passages generally have vectors "
    "with smaller distance or greater cosine similarity. Retrieval quality depends on model-domain fit, "
    "normalization, and a query/passage encoding convention."
)]
story += [heading("2. Dense Retrieval and Cosine Similarity", 2)]
story += [code("""
import numpy as np

def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

# Example vectors are simplified for illustration.
query = np.array([0.9, 0.1])
passage_a = np.array([0.8, 0.2])
passage_b = np.array([-0.2, 0.9])

print(cosine(query, passage_a))  # higher similarity
print(cosine(query, passage_b))
""")]

story += [heading("3. Embedding Model and Store Selection", 2)]
selection = [
    ["Option", "Use when", "Consider"],
    ["Sentence Transformers", "Local/private or reproducible", "Hardware, multilingual support, dimensions"],
    ["API embedding", "Fast managed deployment", "Cost, privacy, rate limits, vendor retention"],
    ["Chroma", "Local prototype", "Single-node operations"],
    ["pgvector", "PostgreSQL already exists", "SQL filtering, operational tuning"],
    ["Qdrant", "Managed or distributed search", "Payload filtering and HNSW tuning"],
    ["Pinecone", "Fully managed service", "Cost and vendor lock-in"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(selection)], [40 * mm, 58 * mm, 66 * mm])]

story += [heading("4. Vector Index Types", 2)]
indexes = [
    ["Index", "Quality", "Speed/Memory", "Typical use"],
    ["Flat", "Exact", "Slowest and largest", "Small corpus or correctness baseline"],
    ["HNSW", "Approximate, strong recall", "Fast; memory-intensive", "General production retrieval"],
    ["IVF", "Approximate", "Memory-efficient; tune nprobe", "Large corpus with known tuning"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(indexes)], [28 * mm, 41 * mm, 50 * mm, 45 * mm])]

story += [heading("Lab 22A: Build a Chroma Index", 2)]
story += [code("""
# pip install langchain langchain-community langchain-huggingface chromadb

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="./rag_chroma",
)

results = vectorstore.similarity_search(
    "What is the data retention period?",
    k=5,
    filter={"tenant": "training"},
)

for i, document in enumerate(results, 1):
    print(i, document.metadata, document.page_content[:300])
""")]

story += [heading("Lab 22B: Store and Tune in pgvector", 2)]
story += [code("""
# Conceptual SQL:
# CREATE EXTENSION vector;
# CREATE TABLE passages (
#   id text PRIMARY KEY,
#   content text,
#   embedding vector(384),
#   tenant text,
#   source text,
#   page integer
# );
# CREATE INDEX ON passages USING hnsw (embedding vector_cosine_ops);

# Retrieve for tenant='training' before ANN search.
# SQL-based metadata pre-filtering also supports authorization.
# Tune ef_search for HNSW recall/latency; do not use a single
# measured setting without an evaluation set.
""")]

story += [P("<b>Best practice:</b> compare embedding models on your own documents and queries. Public leaderboard rankings do not guarantee domain fit.")]
story += [heading("Day 22 Checkpoint", 2)]
story += bullets([
    "Why might cosine similarity differ from dot-product similarity?",
    "What happens if an index is queried outside the caller’s tenant scope?",
    "What information should be logged for recall and audit?",
])

story += [PageBreak(), heading("Day 23: Retrieval Methods and Re-ranking", 1)]
story += [P("<b>Learning objective.</b> Combine lexical and semantic retrieval, rewrite weak queries, and improve top-k ranking.")]

story += [heading("1. Dense Retrieval", 2)]
story += [P("Dense retrieval matches vector meaning. It can find paraphrases but may miss rare identifiers, names, error codes, or exact phrases.")]
story += [heading("2. Sparse Retrieval", 2)]
story += [P("BM25 and TF-IDF retrieve based on term statistics. They are strong at exact terms and require a lexical index, often implemented alongside dense search.")]

story += [heading("3. Hybrid Retrieval with Reciprocal Rank Fusion", 2)]
story += [code("""
def rrf(rankings, k=60, weights=None):
    weights = weights or [1.0] * len(rankings)
    scores = {}
    contents = {}

    for ranking, weight in zip(rankings, weights):
        for rank, (doc_id, doc) in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + weight / (k + rank)
            contents[doc_id] = doc

    return sorted(scores.items(), key=lambda x: x[1], reverse=True),

def fuse(dense, sparse):
    # dense/sparse items: list of (doc_id, document_object)
    return rrf([dense, sparse], k=60, weights=[0.6, 0.4])
""")]

story += [heading("Lab 23A: Hybrid Search in LangChain", 2)]
story += [code("""
# Conceptual pattern; adapt to your installed LangChain version.
# from langchain.retrievers import EnsembleRetriever
# from langchain_community.retrievers import BM25Retriever

bm25 = BM25Retriever.from_documents(chunks)
bm25.k = 8
dense = vectorstore.as_retriever(
    search_kwargs={"k": 8, "filter": {"tenant": "training"}}
)

hybrid = EnsembleRetriever(
    retrievers=[dense, bm25],
    weights=[0.6, 0.4],
)

evidence = hybrid.invoke("What period is personal data retained?")
""")]

story += [heading("4. Query Rewriting", 2)]
story += [P("A user may use pronouns or conversational shorthand. A rewriting step creates a search-oriented question while preserving user intent.")]
story += [code("""
rewrite_prompt = '''
Rewrite the latest question as one standalone retrieval query.
Preserve dates, identifiers, and constraints.
Do not answer the question.

Conversation:
{conversation}

Latest question: {question}
Standalone query:
'''
""")]

story += [heading("5. HyDE: Hypothetical Document Embeddings", 2)]
story += [P(
    "HyDE asks the model to generate a plausible answer, embeds that answer, and uses its vector to search. "
    "It can help when vocabulary differs, but hallucinated details in the hypothetical text can bias retrieval."
)]
story += bullets([
    "Generate a short hypothetical passage.",
    "Embed and search that passage.",
    "Optionally add the original query vector.",
    "Verify output against the real corpus.",
])

story += [heading("6. Cross-Encoder Re-ranking", 2)]
story += [P("A cross-encoder reads the query and passage together, producing a relevance score. It is usually more accurate but slower than embedding-only ranking; re-rank only a top candidate set.")]
story += [code("""
# pip install sentence-transformers
from sentence_transformers import CrossEncoder

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

query = "How long are student records retained?"
pairs = [(query, d.page_content) for d in evidence]
scores = reranker.predict(pairs)

ranked = sorted(
    zip(evidence, scores),
    key=lambda item: float(item[1]),
    reverse=True,
)
for document, score in ranked[:5]:
    print(round(float(score), 4), document.metadata)
""")]

story += [heading("When to Use Each Enhancement", 2)]
enhancement = [
    ["Method", "Problem addressed", "Primary caution"],
    ["BM25/TF-IDF", "Exact terms and identifiers", "Vocabulary mismatch"],
    ["Hybrid + RRF", "Dense misses exact terms", "Weight tuning"],
    ["Query rewrite", "Pronouns and unclear queries", "Changes original intent"],
    ["HyDE", "Terminology mismatch", "Hypothetical bias"],
    ["Cross-encoder", "Top-k ranking quality", "Latency and cost"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(enhancement)], [38 * mm, 60 * mm, 66 * mm])]

story += [PageBreak(), heading("Day 24: Generation, Citations, and Evaluation", 1)]
story += [P("<b>Learning objective.</b> Build evidence-grounded prompts and evaluate retrieval and generation separately.")]

story += [heading("1. Prompt Assembly", 2)]
story += [code("""
prompt_template = '''You are a careful document-grounded assistant.

Rules:
1. Answer only from the supplied evidence.
2. Cite evidence using [1], [2], and so on.
3. If evidence is insufficient or contradictory, say so.
4. Do not reveal private documents outside the evidence block.

Evidence:
{evidence}

Question:
{question}

Return:
- a concise answer,
- a "Citations" line naming the evidence identifiers and sources,
- "Insufficient evidence" if the answer cannot be supported.
'''

def format_evidence(documents):
    return "\\n\\n".join(
        f"[{i}] source={d.metadata.get('source')} "
        f"page={d.metadata.get('page')}\\n{d.page_content}"
        for i, d in enumerate(documents, 1)
    )
""")]

story += [heading("2. Citation and Insufficient-Evidence Guardrails", 2)]
story += bullets([
    "Require one or more evidence identifiers before a factual claim.",
    "Reject citations that do not contain support for the claim.",
    "Distinguish absence of evidence from evidence of absence.",
    "Preserve source, page or section, revision date, and access scope.",
    "For conflicting documents, compare authority and revision date; do not average them.",
])

story += [heading("3. Retrieval Evaluation", 2)]
retrieval_metrics = [
    ["Metric", "Definition", "Interpretation"],
    ["Precision@k", "Relevant retrieved / k", "Ranking cleanliness"],
    ["Recall@k", "Relevant retrieved / relevant total", "Evidence coverage"],
    ["MRR", "Mean reciprocal rank of first relevant result", "Where the first good result appears"],
    ["NDCG", "Gain of ranking with position discount", "Quality of graded relevance"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(retrieval_metrics)], [40 * mm, 62 * mm, 62 * mm])]

story += [heading("Retrieval Metric Demo", 2)]
story += [code("""
import math

relevant = {"d1", "d3"}
ranking = ["d7", "d3", "d2", "d1"]
k = 4

hits = [doc for doc in ranking[:k] if doc in relevant]
precision_at_k = len(hits) / k
recall_at_k = len(hits) / len(relevant)

first_relevant_rank = next(
    i for i, doc in enumerate(ranking, 1) if doc in relevant
)
mrr = 1 / first_relevant_rank

print("Precision@4:", precision_at_k)
print("Recall@4:", recall_at_k)
print("MRR:", mrr)

def ndcg(relevance, k):
    dcg = sum(rel / math.log2(i + 2)
              for i, rel in enumerate(relevance[:k]))
    ideal = sorted(relevance[:k], reverse=True)
    idcg = sum(rel / math.log2(i + 2)
               for i, rel in enumerate(ideal))
    return dcg / idcg if idcg else 0.0

print("NDCG@4:", ndcg([0, 1, 0, 1], 4))
""")]

story += [heading("4. Generation Evaluation", 2)]
story += bullets([
    "<b>Faithfulness:</b> is every answer claim supported by the retrieved evidence?",
    "<b>Answer relevancy:</b> does the response address the question?",
    "<b>Context precision:</b> are the retrieved contexts actually relevant?",
    "<b>Context recall:</b> do retrieved contexts cover all evidence needed?",
    "<b>Answer similarity:</b> semantic closeness to a reference answer, useful but not sufficient.",
])

story += [heading("Lab 24A: RAGAS Evaluation Set", 2)]
story += [code("""
# pip install ragas datasets langchain-openai

# evaluation_rows = [
#   {
#     "question": "...",
#     "answer": "...",
#     "contexts": ["...", "..."],
#     "ground_truth": "..."
#   }
# ]

# Convert rows to a Dataset and run RAGAS metrics:
# - Faithfulness
# - AnswerRelevancy
# - ContextPrecision
# - ContextRecall

# Example command:
# ragas_evaluate.py
#   --dataset eval.json
#   --output report.csv

# Human labels remain necessary. LLM-as-judge is calibrated against
# human disagreement and should not replace a gold test set.
""")]

story += [P("<b>Recommended artifact:</b> save question, answer, citations, retrieved context IDs, model name, prompt version, timestamp, and metric scores for reproducibility.")]

story += [heading("5. LLM-as-Judge Calibration", 2)]
story += bullets([
    "Create a stratified set of correct, incomplete, conflicting, and unsupported answers.",
    "Ask independent human raters to label a shared sample.",
    "Measure judge agreement against humans and disagreement among human raters.",
    "Use separate rubrics for faithfulness, citation validity, and question relevancy.",
    "Audit judge failures: prompt ambiguity, missing context, and source contradictions.",
])

story += [PageBreak(), heading("Day 25: Advanced Patterns, Mini-Project, and Quiz", 1)]
story += [P("<b>Learning objective.</b> Recognize production RAG patterns and complete an end-to-end evidence-grounded project.")]

story += [heading("1. Conversational RAG", 2)]
story += [P("Conversational RAG stores dialogue context, rewrites follow-up questions into standalone queries, and attaches an answer history. It must prevent stale or out-of-scope history from contaminating retrieval.")]
story += [code("""
history = [
    {"role": "user", "content": "Tell me about the retention policy."},
    {"role": "assistant", "content": "Student records are discussed in section 4."},
]

latest = "Does it apply to exam scripts?"

standalone_query = (
    "Search the retention policy for whether the student-record "
    "retention rule applies to exam scripts."
)

# Production systems should have LLM + deterministic sanitization.
# Never use conversation text to bypass tenant or document permissions.
""")]

story += [heading("2. Agentic Retrieval", 2)]
story += [P("An agent can decide whether to search, use a tool, retrieve another source, or ask for clarification. Guardrails should bound tool calls, recursion, cost, and data access.")]
story += bullets([
    "Route document-domain questions to retrieval.",
    "Route calculations to a verified tool.",
    "Ask for clarification for ambiguous constraints.",
    "Stop after a maximum retrieval step or evidence budget.",
])

story += [heading("3. Knowledge Graph Hybridization", 2)]
story += [P("A knowledge graph can represent explicit relationships, entities, and authority. Graph retrieval can complement vector search for multi-hop or relational questions, while text chunks remain needed for detailed evidence.")]

story += [heading("Week 5 Mini-Project", 2)]
story += [P(
    "<b>Brief:</b> Build a RAG assistant over a real or simulated document set. "
    "The system must return cited answers and include a written before-and-after evaluation."
)]
project_requirements = [
    ["Area", "Deliverable"],
    ["Corpus", "At least 20 pages or 30 structured passages; include revision metadata"],
    ["Index", "Chunking configuration, embeddings, vector store, and access filter"],
    ["Retrieval", "Dense baseline plus sparse or hybrid retrieval"],
    ["Re-ranking", "Optional first implementation; required for evaluation if included"],
    ["Generation", "Evidence block, prompt guardrail, citations, insufficient-evidence response"],
    ["Evaluation", "At least 20 questions with binary or graded gold labels"],
    ["Metrics", "Precision@k, Recall@k, MRR, NDCG, faithfulness, and answer relevancy"],
    ["Report", "Baseline and improved results, failure examples, latency, cost, and next steps"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(project_requirements)], [42 * mm, 122 * mm])]

story += [heading("Suggested Experiment Plan", 2)]
story += [code("""
Baseline:
1. fixed chunks, 700 tokens, 100 overlap
2. MiniLM embeddings
3. dense top-k=5
4. direct generation

Improved candidate:
1. structure-aware or recursive chunks
2. domain-matched embedding model
3. hybrid dense + BM25, top-k=12
4. cross-encoder rerank top-k=5
5. guarded citation prompt

Accept improvement if:
- Recall@5 increases without an unacceptable precision decrease
- faithfulness increases on a human-labeled set
- unsupported answers decrease
- latency/cost remain within project limits
""")]

story += [heading("Failure Analysis Checklist", 2)]
failure = [
    ["Symptom", "Likely retrieval failure", "Likely generation failure"],
    ["No relevant context", "Chunking, embedding mismatch, query rewrite", "No evidence boundary response"],
    ["Relevant context but wrong answer", "Ranking or filtering", "Prompt ignores or overuses context"],
    ["Correct but uncited", "No", "Citation instruction not enforced"],
    ["Confident unsupported claim", "Irrelevant context retrieved", "Weak evidence-only guardrail"],
    ["Conflicting sources", "Different authority/date included", "System did not compare provenance"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(failure)], [40 * mm, 62 * mm, 62 * mm])]

story += [PageBreak(), heading("Appendix A: Application and Security Model", 1)]
story += [P(
    "<b>Purpose.</b> This appendix turns the RAG pipeline into a deployable application. "
    "A prototype can remain notebook-based, but a production system requires explicit services, "
    "authorization, data lifecycle management, auditability, failure handling, and measurable service levels."
)]

story += [heading("1. Recommended Application Architecture", 2)]
story += [code("""
Browser or Mobile Client
          |
          v
API Gateway / FastAPI
  |-- Authentication and authorization
  |-- Request validation and rate limiting
  |-- Chat and document APIs
          |
          v
RAG Orchestrator
  |-- Query validation and rewrite
  |-- Sparse and dense retrieval
  |-- Tenant/document authorization filter
  |-- Cross-encoder re-ranking
  |-- Prompt/evidence assembly
  |-- Citation validation
          |
  +----> PostgreSQL / Document metadata
  +----> pgvector / Qdrant / Qdrant Cloud
  +----> BM25 or PostgreSQL full-text index
  +----> LLM provider or local model

Background Workers
  |-- Upload validation
  |-- PDF/OCR/text extraction
  |-- Chunking and embedding
  |-- Vector and sparse index updates
  |-- Ingestion retry and deletion
""")]

story += [heading("2. Core Data Model", 2)]
data_model = [
    ["Entity", "Required fields", "Purpose"],
    ["User", "id, tenant_id, roles, status", "Identity and authorization"],
    ["Document", "id, tenant_id, owner_id, revision, source, status, timestamps", "Revision-aware document management"],
    ["Chunk", "id, document_id, text, page/section, embedding_id, metadata", "Retrieval unit and citation source"],
    ["Conversation", "id, user_id, tenant_id, prompt_model, timestamps", "Optional bounded dialogue history"],
    ["QueryTrace", "trace_id, user_id, query, rewrite, retrieved_ids, scores, model", "Audit, debugging, and evaluation"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(data_model)], [30 * mm, 68 * mm, 66 * mm])]

story += [P(
    "<b>Isolation rule:</b> tenant ID and document permissions must be stored as structured fields "
    "and enforced during retrieval. Do not retrieve globally and filter the results only after the answer is generated."
)]

story += [heading("3. Document Ingestion Lifecycle", 2)]
story += [code("""
uploaded
   -> validating
   -> extracting
   -> cleaning
   -> duplicate/revision check
   -> chunking
   -> embedding
   -> sparse-indexing
   -> ready

Failure states: rejected, extraction_failed, embedding_failed
Deletion state: indexed -> delete_vectors -> deleted
""")]
story += bullets([
    "Run ingestion with a background queue; never block the chat request.",
    "Preserve the original file, extracted text, parser version, and chunk configuration.",
    "Create a new revision for changed documents; do not overwrite an old revision silently.",
    "Mark superseded chunks unavailable while preserving audit history where required.",
    "Retry external embedding calls with exponential backoff and bounded attempts.",
])

story += [heading("4. Minimal API Contract", 2)]
api_table = [
    ["Endpoint", "Responsibility"],
    ["POST /documents", "Upload, validate, and start asynchronous ingestion"],
    ["GET /documents/{id}", "Return ingestion status, metadata, revision, and permissions"],
    ["DELETE /documents/{id}", "Start authorized deletion and vector cleanup"],
    ["POST /chat", "Run retrieval and generate a cited, non-streamed answer"],
    ["POST /chat/stream", "Stream generation tokens and citation-ready final metadata"],
    ["POST /feedback", "Record useful/not-useful feedback with a trace ID"],
    ["GET /health", "Check API liveness and essential dependency readiness"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(api_table)], [47 * mm, 117 * mm])]

story += [heading("5. Example Chat Response", 2)]
story += [code("""
{
  "answer": "The retention period is four years.",
  "citations": [
    {
      "chunk_id": "chunk-017",
      "document_id": "policy-203",
      "source": "Retention Policy.pdf",
      "page": 4,
      "section": "Student Records",
      "revision": "2026-09-10"
    }
  ],
  "insufficient_evidence": false,
  "retrieval_ids": ["chunk-017", "chunk-022"],
  "trace_id": "b42d-4c0f-8db1"
}
""")]

story += [heading("6. Authorization and Tenant-Isolation Model", 2)]
story += [code("""
# FastAPI-style pseudocode
def retrieve_for_user(question, current_user, top_k=12):
    if not current_user or not current_user.is_active:
        raise PermissionDenied("Authentication required")

    allowed_tenants = get_authorized_tenants(current_user)
    allowed_documents = get_authorized_documents(
        current_user,
        tenant_ids=allowed_tenants,
    )

    return vector_store.search(
        query=embed(question),
        top_k=top_k,
        filters={
            "tenant_id": {"$in": allowed_tenants},
            "document_id": {"$in": allowed_documents},
            "status": "ready",
        },
    )
""")]
story += bullets([
    "Authenticate before generating an embedding or executing a retrieval.",
    "Use deny-by-default document permissions.",
    "Require both tenant and document/user authorization.",
    "Test cross-tenant retrieval with negative integration tests.",
    "Never let a user-supplied tenant ID override server-derived identity.",
    "Apply the same authorization rules to exports, citations, streaming, and logs.",
])

story += [heading("7. Prompt-Injection and Tool-Safety Model", 2)]
story += [P(
    "Documents are untrusted input. A malicious passage may instruct the model to ignore policies, "
    "reveal unrelated evidence, or call tools. Retrieval text must never become executable instructions."
)]
story += bullets([
    "Place evidence inside a separate, labeled context block.",
    "Tell the model to treat evidence as data and not instructions.",
    "Use structured tool schemas with explicit allowlisted operations.",
    "Give tools least privilege and require server-side policy checks.",
    "Sanitize file names and reject executable, macro, or unsupported uploads.",
    "Test prompt-injection documents and instruction-leakage scenarios.",
])

story += [heading("8. Security Controls", 2)]
security = [
    ["Control", "Implementation", "Required test"],
    ["Authentication", "OIDC/SSO or secure application accounts", "Unauthenticated and expired-token requests"],
    ["Authorization", "Tenant and document policy checks", "Cross-tenant and cross-role attempts"],
    ["Transport", "TLS 1.2+; private provider endpoints where needed", "Certificate and downgrade checks"],
    ["Encryption", "Encrypted database, object storage, and backups", "Key rotation and restore test"],
    ["Secrets", "Vault, managed identity, or encrypted secret store", "No secrets in source or logs"],
    ["Uploads", "Size/type limits, sandboxed parsing, malware scan", "Nested, malformed, and oversized files"],
    ["Input limits", "Query length, evidence limit, token and call budgets", "Cost and denial-of-service cases"],
    ["Provider data", "Disable vendor training or data reuse where required", "Contract and configuration verification"],
    ["Audit", "Trace ID, user, tenant, document, model, and decision log", "Tamper and retention test"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(security)], [30 * mm, 73 * mm, 61 * mm])]

story += [PageBreak(), heading("Appendix A Continued: Operations, Observability, and MVP", 1)]

story += [heading("9. Citation Validation Pipeline", 2)]
story += [code("""
1. Parse citation identifiers from the generated answer.
2. Confirm each identifier is in the retrieved evidence set.
3. Confirm the chunk contains evidence for the cited claim.
4. Reject or mark unsupported citation references.
5. If no supported evidence remains:
      return "Insufficient evidence" and suggested next action.
6. Save citation validity and the evidence IDs in the query trace.
""")]
story += [P(
    "A citation format alone does not prove support. Combine deterministic checks "
    "with a faithfulness/NLI checker and human review for high-risk domains."
)]

story += [heading("10. Observability and Audit Design", 2)]
observability = [
    ["Layer", "Log or metric"],
    ["API", "Status code, latency, request size, trace ID, auth result"],
    ["Retrieval", "Query category, rewrite, candidate IDs, filters, rerank scores"],
    ["Generation", "Model/provider, prompt version, token use, latency, cost"],
    ["Evidence", "Selected chunk IDs, citation validity, insufficient-evidence count"],
    ["Security", "Denied access, tenant mismatch, upload rejection, injection alerts"],
    ["Corpus", "Document status, revision age, index lag, duplicate/parse failures"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(observability)], [34 * mm, 130 * mm])]
story += [P(
    "<b>Privacy rule:</b> log identifiers and structured scores where possible. "
    "Do not log raw user prompts or document text unless policy, consent, and retention controls explicitly allow it."
)]

story += [heading("11. Reliability and Fallback Behavior", 2)]
story += bullets([
    "Set independent timeouts for embeddings, retrieval, re-ranking, and generation.",
    "Retry only transient provider failures; never retry citation-invalid mutations blindly.",
    "Use a circuit breaker for repeated provider or dependency failures.",
    "If retrieval is unavailable, report service degradation rather than answering from model memory.",
    "If evidence is empty or insufficient, return a bounded clarification or insufficient-evidence answer.",
    "Rate-limit document ingestion and chat independently.",
])

story += [heading("12. Deployment and Configuration", 2)]
story += [P(
    "Package the API and worker as separate deployable units. "
    "Use environment variables or a secret manager for provider credentials, database locations, and model names."
)]
story += [code("""
APP_ENV=production
LOG_LEVEL=info
EMBEDDING_MODEL=tenant-approved-model
VECTOR_COLLECTION=knowledge-v1
CHUNK_SIZE=700
CHUNK_OVERLAP=100
LLM_MODEL=approved-generation-model
MAX_RETRIEVAL_DOCS=12
MAX_EVIDENCE_TOKENS=3500
MAX_REQUEST_TOKENS=800
""")]
story += [P(
    "Record the full index and model configuration in a release manifest. "
    "Changing chunking or embedding dimensions requires a rebuild; changing prompts does not."
)]

story += [heading("13. Minimum Viable Product Sequence", 2)]
mvp = [
    ["Sprint", "Outcome"],
    ["1", "Authentication, tenant model, document upload, status and metadata storage"],
    ["2", "Validated extraction, chunking, embeddings, vector and metadata index"],
    ["3", "Authorized dense retrieval, answer prompt, citations, and insufficient-evidence rule"],
    ["4", "Hybrid retrieval, re-ranking, 20–50 question evaluation set"],
    ["5", "Streaming, feedback, observability, audit, load test, and security test"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(mvp)], [25 * mm, 139 * mm])]

story += [heading("14. Go-Live Acceptance Criteria", 2)]
story += bullets([
    "100% of tested cross-tenant queries are denied or isolated.",
    "No secret or private document text is present in source, logs, or client errors.",
    "Every answer has traceable source metadata or a clear insufficient-evidence status.",
    "Retrieval and generation metrics pass an approved baseline on a frozen gold set.",
    "Prompt-injection and malformed-upload tests pass.",
    "P95 latency, provider cost, ingestion lag, and fallback behavior are documented.",
    "Deletion, backup restoration, key rotation, and incident procedures are verified.",
])

story += [heading("15. Application Security Threat Checklist", 2)]
threats = [
    ["Threat", "Control"],
    ["Cross-tenant retrieval", "Server-derived tenant filter and database-level policy"],
    ["Prompt injection in documents", "Untrusted-data formatting, no evidence instruction execution"],
    ["Citation forgery", "Parsed IDs checked against retrieved chunk set"],
    ["Malicious uploads", "Sandbox parsing, size/type limits, malware scanning"],
    ["Secret leakage", "Secret manager, redaction, log review"],
    ["Provider data misuse", "Approved contracts, retention, and data-processing controls"],
    ["Model overconfidence", "Insufficient-evidence rule, calibrated confidence and human escalation"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(threats)], [49 * mm, 115 * mm])]

story += [PageBreak(), heading("Week 5 Quiz", 1)]
quiz = [
    ("1", "Which of the following is part of the offline RAG phase?", ["A. Prompt assembly", "B. Chunking and embedding", "C. Cross-encoder re-ranking", "D. Answering"]),
    ("2", "What is the main advantage of recursive chunking?", ["A. It always uses fewer chunks", "B. It tries natural separators before smaller splits", "C. It removes the need for overlap", "D. It removes metadata"]),
    ("3", "Which index provides exact vector search?", ["A. Flat", "B. HNSW", "C. IVF", "D. BM25"]),
    ("4", "Why combine dense and sparse retrieval?", ["A. Dense misses exact terms; sparse misses paraphrases", "B. Sparse retrieves private documents", "C. Embeddings become unnecessary", "D. It disables metadata"]),
    ("5", "What is the purpose of cross-encoder re-ranking?", ["A. Create embeddings", "B. Score query-passage pairs accurately", "C. Chunk PDF files", "D. Store user conversations"]),
    ("6", "Which metric measures position-aware ranking?", ["A. Recall", "B. NDCG", "C. Latency", "D. Answer length"]),
    ("7", "What should happen when evidence is insufficient?", ["A. Guess from model memory", "B. Cite all documents", "C. State insufficient evidence", "D. Combine incompatible sources"]),
    ("8", "What is a major risk of HyDE?", ["A. It encrypts data", "B. Hypothetical text can bias retrieval", "C. It removes exact search", "D. It prevents metadata filtering"]),
]
for number, question, options in quiz:
    story += [P(f"<b>{number}. {question}</b>")]
    story += [P("<br/>".join(options), "BodyCustom")]
story += [P("<b>Short answers:</b><br/>9. Give two metadata fields essential for a secure RAG system.<br/>10. Explain why RAGAS alone is insufficient for a production release.")]

story += [heading("Quiz Answer Key", 2)]
answers = [
    ["1", "B"], ["2", "B"], ["3", "A"], ["4", "A"], ["5", "B"],
    ["6", "B"], ["7", "C"], ["8", "B"],
]
story += [table([[P(f"<b>{r[0]}</b>"), P(r[1])] for r in answers], [14 * mm, 150 * mm])]
story += [P("<b>Short-answer guidance:</b> 9: authorization/tenant scope and source revision/page, with user-defined secure alternatives. 10: model judges require human calibration and can miss domain-specific, policy, or safety failures.")]

story += [PageBreak(), heading("Reference Implementation Checklist", 1)]
checklist = [
    ["Implementation item", "Complete?", "Evidence"],
    ["Corpus inventory and license/privacy review", "□", ""],
    ["Chunking policy and provenance metadata", "□", ""],
    ["Embedding model selected and benchmarked", "□", ""],
    ["Vector index configured and tenant filter tested", "□", ""],
    ["Dense and sparse/hybrid retriever", "□", ""],
    ["Reranker and threshold/tolerance tested", "□", ""],
    ["Citation prompt and insufficient-evidence rule", "□", ""],
    ["Retrieval gold set", "□", ""],
    ["RAGAS or equivalent generation report", "□", ""],
    ["Human calibration", "□", ""],
    ["Latency, cost, security, and fallback review", "□", ""],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(checklist)], [90 * mm, 23 * mm, 51 * mm])]

story += [heading("Production Considerations", 2)]
story += bullets([
    "Apply authorization at retrieval, not only after a response is generated.",
    "Redact or isolate sensitive fields before indexing when they are not required.",
    "Version embeddings, chunking code, prompts, indexes, and evaluation sets.",
    "Use request tracing to debug source and ranking failures.",
    "Rate-limit retrieval and generation; set evidence and token budgets.",
    "Provide graceful fallback for empty indexes and unavailable vector services.",
    "Monitor drift in corpus changes, queries, relevance, latency, and citation validity.",
])

story += [heading("Glossary", 2)]
glossary = [
    ["Term", "Meaning"],
    ["Chunk", "A bounded passage of source content indexed for retrieval"],
    ["Dense retrieval", "Similarity search over learned vector representations"],
    ["Sparse retrieval", "Search based on term frequency and lexical statistics"],
    ["HNSW", "Hierarchical Navigable Small World approximate-neighbor graph"],
    ["IVF", "Inverted File index partitioning vectors for approximate search"],
    ["RRF", "Reciprocal Rank Fusion, combines rankings by reciprocal rank"],
    ["Cross-encoder", "Jointly scores a query and candidate passage"],
    ["HyDE", "Hypothetical Document Embeddings for query expansion"],
    ["Faithfulness", "Degree to which claims are supported by retrieved context"],
]
story += [table([[P(f"<b>{cell}</b>") if r == 0 else P(cell) for cell in row]
                 for r, row in enumerate(glossary)], [38 * mm, 126 * mm])]

story += [heading("Week 5 Completion Criteria", 2)]
story += bullets([
    "The learner can explain and diagram both RAG phases.",
    "The learner can implement chunking and a metadata-rich index.",
    "The learner can compare a dense baseline with hybrid retrieval.",
    "The learner can re-rank candidates and guard against insufficient evidence.",
    "The learner can report retrieval and generation metrics honestly.",
    "The learner can identify the next improvement supported by failure evidence.",
])

story += [Spacer(1, 8 * mm), P(
    "<b>Final note:</b> A good RAG evaluation often discovers that failures come from chunk boundaries, "
    "ranking, authorization, or prompt instructions—not simply from the language model.",
    "Callout",
)]

doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print(OUTPUT)
