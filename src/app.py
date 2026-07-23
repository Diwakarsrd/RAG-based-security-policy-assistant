"""
app.py

Gradio web UI for the RAG-based Security Policy Assistant. Gives the
system a live, demoable interface: ask a question, see the retrieved
policy excerpts (with dense/BM25/fused scores) and the generated,
cited answer side by side. Includes a visible confidence indicator so
it's obvious when the system abstains versus answers.

Run:
    python src/app.py
Then open the printed local URL (usually http://127.0.0.1:7860).
"""

import sys
from pathlib import Path

import gradio as gr

sys.path.insert(0, str(Path(__file__).parent))
from rag import RagIndex, generate_answer

print("Loading index (this runs once at startup)...")
rag_index = RagIndex()
print(f"Ready. Backend: {rag_index.backend}")


EXAMPLE_QUESTIONS = [
    "Can I email a customer's SSN to an external vendor?",
    "How long do we retain customer account data after account closure?",
    "What must a vendor sign before processing personal data on our behalf?",
    "Within what timeframe must a GDPR breach be reported?",
    "What is the difference between SOC 2 Type I and Type II?",
    "What is the best restaurant in Bengaluru for dosa?",  # deliberately out of scope
]


def ask(question, k):
    if not question or not question.strip():
        return "Enter a question above.", "", ""

    result = generate_answer(rag_index, question, k=int(k), verbose=False)

    # Confidence / status banner
    top = result["retrieved"][0] if result["retrieved"] else None
    if result["abstained"]:
        status = f"🔴 **Abstained** — top dense score {top['score']:.3f} was below the confidence threshold."
    else:
        status = f"🟢 **Answered** — top dense score {top['score']:.3f}, backend: `{rag_index.backend}`"

    # Retrieved chunks table (markdown)
    rows = ["| Rank | Source | Section | Dense | BM25 | Fused (RRF) |",
            "|---|---|---|---|---|---|"]
    for i, c in enumerate(result["retrieved"], start=1):
        rows.append(
            f"| {i} | `{c['source_file']}` | {c['section_title']} | "
            f"{c['dense_score']:.3f} | {c['bm25_score']:.2f} | {c['rrf_score']:.4f} |"
        )
    retrieval_table = "\n".join(rows)

    return status, result["answer"], retrieval_table


with gr.Blocks(title="Security Policy RAG Assistant") as demo:
    gr.Markdown(
        "# 🔒 RAG-based Security Policy Assistant\n"
        "Ask a question about the company's security/compliance policies "
        "(data classification, access control, encryption, GDPR, SOC 2, ISO 27001). "
        "Answers are grounded in retrieved policy text with citations — the system "
        "abstains rather than guessing when it doesn't have enough context."
    )

    with gr.Row():
        with gr.Column(scale=3):
            question_box = gr.Textbox(
                label="Your question",
                placeholder="e.g. Can I email a customer's SSN to an external vendor?",
                lines=2,
            )
        with gr.Column(scale=1):
            k_slider = gr.Slider(minimum=1, maximum=8, value=4, step=1, label="Chunks to retrieve (k)")

    ask_btn = gr.Button("Ask", variant="primary")

    gr.Examples(examples=EXAMPLE_QUESTIONS, inputs=question_box)

    status_box = gr.Markdown(label="Status")
    answer_box = gr.Textbox(label="Answer", lines=6, interactive=False)
    retrieval_box = gr.Markdown(label="Retrieved chunks")

    ask_btn.click(ask, inputs=[question_box, k_slider], outputs=[status_box, answer_box, retrieval_box])
    question_box.submit(ask, inputs=[question_box, k_slider], outputs=[status_box, answer_box, retrieval_box])


if __name__ == "__main__":
    import os
    demo.launch(
        server_name=os.environ.get("GRADIO_SERVER_NAME", "127.0.0.1"),
        server_port=int(os.environ.get("GRADIO_SERVER_PORT", "7860")),
    )
