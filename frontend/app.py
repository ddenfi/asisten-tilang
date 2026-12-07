"""UI Gradio minimal, disalin dari example-asisten-hr/frontend/app.py (safe_text, render_result, build_app).

Perubahan dari tutor: mode "local_statistics" dan whitelist domain BI/OJK dibuang; sumber ditampilkan dari
metadata title (UU, pasal, ayat, halaman) karena source_url kita berupa nama file PDF, bukan tautan.
Entry point ada di frontend/tilang.py.
"""
import html
import re


def safe_text(text):
    """Tampilkan teks hasil model sebagai teks biasa, bukan tautan atau markup."""
    return re.sub(r"([\\`*_{}\[\]()#+.!|~-])", r"\\\1", html.escape(str(text)))


def render_result(result, evidence_label="Lihat kutipan hasil pencarian (top-k)"):
    """Jawaban, sumber yang dikutip, lalu semua kutipan hasil pencarian dalam blok yang bisa dibuka."""
    lines = [safe_text(result["answer"])]
    sources = dict.fromkeys(c["title"] for c in result["citations"])
    if sources:
        lines.append("**Sumber jawaban**\n\n" + "\n".join(f"- {safe_text(s)}" for s in sources))
    # Hasil pencarian juga memuat kutipan yang tidak dipakai untuk mendukung jawaban.
    evidence = "\n\n".join(f"- **{safe_text(d.metadata['chunk_id'])} · {safe_text(d.metadata['title'])}**\n"
                           f"  {safe_text(d.page_content)}" for d in result["evidence"])
    if evidence:
        lines.append(f"<details><summary>{html.escape(evidence_label)}</summary>\n\n{evidence}\n\n</details>")
    return "\n\n".join(lines)


def build_app(rag, *, title, description=None, examples=None, insufficient_message=None, format_error=None):
    """Terima fungsi tanya jawab agar tampilan bisa diuji dengan jawaban contoh."""
    import gradio as gr

    def chat(message, history):
        try:
            result = rag(message)
            if insufficient_message and result["status"] == "insufficient_evidence":
                return insufficient_message
            return render_result(result)
        except Exception as error:
            if format_error:
                return format_error(error)
            return "Permintaan gagal diproses. Tidak ada jawaban yang dibuat."

    return gr.ChatInterface(fn=chat, title=title, description=description, examples=examples,
                            cache_examples=False, run_examples_on_click=False, flagging_mode="never",
                            save_history=False, concurrency_limit=1)
