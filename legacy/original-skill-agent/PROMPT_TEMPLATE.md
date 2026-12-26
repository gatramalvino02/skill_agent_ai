# Prompt Template — Khusus Prompt Coder / Vibe Coder (Skill Agent AI)

Template ini dibuat supaya kamu **tidak perlu bingung atau nge-prompt ngasal lagi**. Cukup **copy-paste**, isi bagian `[...]`, dan kirim. Setiap blok langsung terkoneksi dengan aturan **Skill Agent AI** (`onboard`, `brief`, `Model Check`, `modules/`, `verify --hygiene --track`, `MISTAKES_GUARD.md`, dan `audit`).

---

## 0. Penjelasan Singkat: Kenapa Ada `.ai-records/`?

**`.ai-records/` adalah 100% milik Skill Agent AI** (bukan bawaan Antigravity/VS Code).
Tujuannya supaya **semua AI agent apa pun** (Antigravity, Claude Code, Codex, Cursor, Windsurf, Copilot) punya **ingatan & track record yang sama**:
- `ACTIVE_STATE.md` -> kondisi terakhir sesi (maks 35 baris, biar hemat token)
- `BLUEPRINT.md` -> roadmap langkah `[x]` / `[ ]` + tag model `[LIGHT/BALANCED/HEAVY]`
- `WORK_LOG.md` -> **track record penuh** semua perubahan kecil & besar (+ daftar file berubah)
- `MISTAKES_GUARD.md` -> catatan kesalahan/bug agar AI tidak mengulangi
- `CODEBASE_MAP.md` & `PROJECT_MEMORY.md` -> peta project hasil scan 0-token (`onboard`)
- `MODELS_REGISTRY.md` -> daftar model kamu hasil screenshot
- `HANDOFF_CAPSULE.md` -> ringkasan cepat saat pindah agent/chat
- `LINKED_SKILLS.md` -> aturan jalan tengah kalau ada skill lain
- `AUDIT_REPORT.md` -> hasil cek kebenaran seluruh file (`audit`)

> Tips: Kalau tidak mau folder ini ikut ke GitHub, tambahkan `.ai-records/` di `.gitignore` project.

---

## 1. Template Kilat (Harian / Paling Sering Dipakai)

```text
[TUGAS]
Tolong kerjakan: [tulis 1-2 kalimat apa yang kamu mau]

[BAGIAN / FILE]
Fokus di: [nama file / folder / halaman / fitur — atau tulis "cari otomatis"]

[BATASAN / JANGAN]
- Jangan ubah: [bagian yang sudah jalan / tulis "tidak ada"]
- Mode: [STEP-BY-STEP / ONE-SHOT / langsung saja kalau kecil]

[ATURAN SKILL AGENT]
- Cek konteks pakai `san_engine.py brief` (jangan baca file tidak perlu biar hemat token).
- Sebelum edit, tulis 1 baris rekomendasi `Model | Thinking` sesuai `MODELS_REGISTRY.md`.
- Setelah selesai, WAJIB `san_engine.py verify . --hygiene --track` dan tutup dengan 4-Block Report + Rule Receipt.
```

---

## 2. Template Debug / Benerin Error

```text
[DEBUG]
Masalahnya: [jelaskan gejala yang terjadi]
Error / Log (kalau ada): [paste error singkat / tulis "belum ada"]
Bagian terkait: [nama file / halaman / tombol / API — atau "cari otomatis"]

[HASIL YANG DIINGINKAN]
Seharusnya: [perilaku yang benar itu gimana]

[ATURAN SKILL AGENT]
- Pakai `san_engine.py brief` dulu (hemat token).
- Sebelum edit, rekomendasikan `Model | Thinking` yang pas untuk debug ini.
- Cari akar masalah (jangan cuma nambal gejala / jangan matikan test).
- Setelah fix, jalankan `verify . --hygiene --track --mistake "[ringkasan penyebab bug]"` biar tercatat di `WORK_LOG.md` & `MISTAKES_GUARD.md`.
```

---

## 3. Template Fitur Baru / Project Baru

```text
[GOAL]
Saya mau bikin: [nama fitur / aplikasi]
Untuk siapa / kegunaan: [1 kalimat singkat]

[SYARAT WAJIB (R1..Rn)]
- R1: [syarat 1]
- R2: [syarat 2]
- R3: [syarat 3 / opsional]

[STACK / TAMPILAN] (kosongkan kalau mau AI pilihkan)
- Stack: [Next.js / FastAPI / dll. atau "pilihkan yang terbaik"]
- Tampilan: [minimalis / dark mode / responsif HP / dll.]

[ATURAN SKILL AGENT]
- Jika folder baru: kasih Default Stack + Choice Matrix singkat, lalu buat `BLUEPRINT.md`.
- Jika folder sudah ada: pakai `san_engine.py brief` & ikuti pola kode yang sudah ada.
- Sebelum edit, tulis rekomendasi `Model | Thinking` per tahap.
- Eksekusi mode: ["gas jalankan step by step" / "jalankan sekaligus tanpa membuat kesalahan"].
```

---

## 4. Template Scan Project Lama (`onboard`) & Cek Kebenaran (`audit`)

### A. Baru Buka Project Lama (Ingin AI Paham Semua)
```text
Tolong onboard & telusuri seluruh project ini pakai `san_engine.py onboard . --force` (0 token AI).
Setelah itu laporkan ringkas:
1. Stack & arsitektur utama
2. File penting / route / database yang sudah jadi
3. Risiko / TODO / kekurangan yang terlihat
4. Roadmap langkah berikutnya di `BLUEPRINT.md`
Jangan ubah kode dulu sebelum saya konfirmasi.
```

### B. Periksa Semua File & Cek Kebenaran (`audit`)
```text
Tolong periksa semua file dan kebenaran project ini pakai `san_engine.py audit . --verbose` (fokus: [semua / folder tertentu]).
Laporkan dengan jujur:
- Apa yang PASS vs WARN vs FAIL (file, test, hygiene, drift `.ai-records/`)
- Bagian mana yang belum tercatat atau tidak sinkron dengan `WORK_LOG.md`
- Daftar perbaikan prioritas (dari paling bahaya ke ringan)
Jangan langsung ubah banyak file dulu — kasih hasil auditnya dulu.
```

---

## 5. Template Pemilih Mode Eksekusi (Tinggal Tempel di Bawah Prompt)

- **Mode Hemat & Aman (satu-satu):**
  `gas jalankan step by step` *(AI kerjakan 1 langkah -> verify+track -> berhenti -> kasih tahu model berikutnya).*
- **Mode Ngebut Sekali Jalan (langsung beres):**
  `jalankan sekaligus tanpa membuat kesalahan` *(AI rekomendasikan 1 model terbaik di awal -> kerjakan semua langkah sampai selesai).*

---

## 6. Contoh Nyata: Prompt Ngasal vs Prompt Pakai Template

### ❌ Prompt Ngasal (bikin AI bingung, boros token, sering salah arah)
> "bro ini login error terus benerin dong terus sekalian rapiin semuanya biar bagus"

### ✅ Prompt Pakai Template (hemat token, terarah, tercatat penuh)
```text
[DEBUG]
Masalahnya: Login gagal terus walau password benar, muncul pesan 401.
Bagian terkait: auth / API login & halaman login.

[HASIL YANG DIINGINKAN]
Login berhasil, session tersimpan, dan redirect ke dashboard. Jangan ubah desain UI lainnya.

[ATURAN SKILL AGENT]
- Pakai `san_engine.py brief` dulu.
- Sebelum edit, tulis 1 baris rekomendasi `Model | Thinking`.
- Setelah fix, jalankan `verify . --hygiene --track --mistake "penyebab 401 login"` + 4-Block Report & Rule Receipt.
```
