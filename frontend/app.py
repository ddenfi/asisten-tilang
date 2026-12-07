"""Opsional (di luar cakupan brief): salin example-asisten-hr/frontend/app.py (safe_text, render_result, build_app).

Perubahan yang perlu:
- render_result(): tangani mode "sanksi_lookup" seperti "local_statistics",
  lalu tampilkan daftar pasal yang dikutip (dari result["citations"]).
- Hapus whitelist domain BI/OJK di render_result() (sisa workshop finansial), atau ganti
  dengan peraturan.bpk.go.id kalau kamu menyimpan URL sumber.
- main() di app.py tutor tidak dibutuhkan; entry point kita ada di frontend/tilang.py.
"""

# TODO opsional.
