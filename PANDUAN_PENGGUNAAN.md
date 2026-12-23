# Panduan Penggunaan — Skill Agent

Panduan ini khusus untuk **instalasi & pemakaian sehari-hari**. Bukan penjelasan aturan internal skill.

---

## 1. Instalasi (Cukup 1 Kali)

### Windows
```powershell
git clone https://github.com/gatramalvino02/skill_agent_ai.git
cd skill_agent_ai
.\install.ps1
```
*(Tidak punya Git? Download ZIP dari GitHub, ekstrak, buka PowerShell di foldernya, lalu jalankan `python scripts/install_universal.py --global --doctor`.)*

### macOS / Linux
```bash
git clone https://github.com/gatramalvino02/skill_agent_ai.git
cd skill_agent_ai
chmod +x install.sh && ./install.sh
```

### Pakai Node.js (`npx`)
```bash
npx skills add gatramalvino02/skill_agent_ai -g
```

### AI di Browser (ChatGPT, Claude Web, Gemini Web, dll.)
Copy isi blok di dalam `PORTABLE_CAPSULE.md` ke **Custom Instructions / Project Instructions** sekali saja.

---

## 2. Alur Kerja (Flow) Skill Agent — Versi Vibe Coder

```text
1. Kamu kirim prompt
   ├─ Project baru / belum discan? ──▶ san_engine.py onboard . (0 token AI, bikin peta & roadmap)
   ├─ Sudah pernah discan?         ──▶ san_engine.py brief (1 call <=18 baris, super hemat token!)
   └─ Mau cek semua file/kebenaran?──▶ san_engine.py audit . --verbose (0 token AI -> AUDIT_REPORT.md)

2. Hook otomatis cek jenis tugas (DEBUG / BUILD / AUDIT / HEAVY / QA)
   ├─ Q&A biasa   ──▶ 0 token tambahan (langsung jawab, tidak boros)
   └─ Tugas kerja ──▶ AI WAJIB tulis rekomendasi `Model: <Nama> | Thinking: <Level>` SEBELUM edit!

3. AI baca hanya modul yang cocok (modules/0x-*.md) & file target yang diperlukan (bukan seluruh repo)

4. Setelah setiap perubahan (KECIL maupun BESAR):
   └─ Hook MEMAKSA: san_engine.py verify . --hygiene --track --summary "..." --before "..." --after "..."
      • Raw test log disimpan di disk (0 token AI)
      • Kalau perbaiki bug/kesalahan, tambah `--mistake "..."` (masuk MISTAKES_GUARD.md)
      • Update otomatis WORK_LOG.md, ACTIVE_STATE.md, HANDOFF_CAPSULE.md + daftar file berubah

5. Laporan akhir 4-Blok + Rule Receipt (supaya kamu tidak pernah buta soal apa yang diubah AI)
```

### Arti File di dalam `.ai-records/`
| File | Fungsi Singkat |
| :--- | :--- |
| `ACTIVE_STATE.md` | Status terakhir sesi saat ini (dibatasi <=35 baris biar hemat token) |
| `BLUEPRINT.md` | Roadmap step-by-step `[x]` / `[ ]` + tag model `[LIGHT/BALANCED/HEAVY]` |
| `CODEBASE_MAP.md` | Daftar file, role, simbol, route (peta lompat cepat) |
| `PROJECT_MEMORY.md` | Ringkasan arsitektur, stack, DB table, git history |
| `WORK_LOG.md` | **Track record penuh** setiap perubahan kecil & besar (+ file berubah + Before->After) |
| `MISTAKES_GUARD.md` | Daftar kesalahan/bug yang pernah terjadi biar AI tidak mengulangi |
| `MODELS_REGISTRY.md` | Daftar model AI kamu hasil screenshot onboarding |
| `HANDOFF_CAPSULE.md` | Ringkasan 10 baris kalau pindah agent / pindah chat |
| `LINKED_SKILLS.md` | Daftar skill lain + aturan jalan tengah kalau bentrok |
| `AUDIT_REPORT.md` | Hasil `san_engine.py audit .` (cek kebenaran, drift, hygiene, test) |

### Kenapa Sekarang Jauh Lebih Hemat Token?
- **`brief`** menggantikan baca 5 file `.ai-records/*.md` sekaligus setiap turn (cukup <=18 baris).
- **Hook `PreInvocation` diam (0 token)** untuk chat santai / Q&A pendek.
- **Pointer global diperkecil ~50%** sehingga tidak memakan konteks berulang di model besar (Gemini Carbon/Neon, Claude Opus).
- **`onboard` & `audit`** jalan pakai Python murni (**0 token LLM**).

---

## 3. Pemakaian Sehari-Hari

> **Bingung cara nge-prompt biar terarah & hemat token?** Buka dan copy-paste dari [`PROMPT_TEMPLATE.md`](PROMPT_TEMPLATE.md) (ada template harian, debug, fitur baru, `onboard`, dan `audit`).

**Setelah install, buka chat baru (atau restart aplikasi AI sekali).**

- **Langsung ketik tugasmu seperti biasa.** Skill Agent sudah **aktif otomatis (`ALWAYS-ON`)** di Antigravity, Claude Code, Codex, OpenCode, Cursor, Windsurf, dan Copilot — **tidak perlu ketik `/skill-agent` setiap chat baru.**
- **Kalau project pertama kali dibuka**, kalau AI butuh daftar model, kirim **1 screenshot** daftar model di aplikasimu. Tersimpan global, tidak ditanya lagi di project lain.
- **Kalau mau panggil/scan manual** (opsional), ketik:
  - Antigravity / Claude Code / OpenCode: `/skill-agent`
  - Codex: `$skill-agent`
  - Cursor / Windsurf: `@skill-agent`
- **Dua gaya eksekusi** (opsional kalau mau mengatur ritme):
  - `gas jalankan step by step` → 1 langkah per giliran, kasih tahu model berikutnya.
  - `jalankan sekaligus tanpa membuat kesalahan` → rekomendasikan 1 model terbaik di awal, lalu jalan terus sampai selesai.

---

## 3. Cara Cek Apakah Aturannya Beneran Jalan

Di akhir setiap tugas coding yang selesai, pastikan AI menampilkan baris ini:

```text
Rule Receipt: Mode=... | Modules=... | ModelCheck=... | Verify=... | Hygiene=... | Records=...
```

Kalau baris itu muncul dan `Verify=san_engine PASS`, berarti skill-nya aktif dan berjalan sesuai aturan. Kalau tidak muncul, berarti sesi chat masih lama — **buka chat baru**.

---

## 4. Perintah Opsional (Kalau Dibutuhkan)

| Kebutuhan | Perintah |
| :--- | :--- |
| Cek status install | `python ~/.skill-agent/scripts/install_universal.py --doctor` |
| Matikan mode otomatis (balik manual) | `python ~/.skill-agent/scripts/install_universal.py --global --on-demand --doctor` |
| Aktifkan mode otomatis lagi | `python ~/.skill-agent/scripts/install_universal.py --global --doctor` |
| Pasang ke folder project tim | `python ~/.skill-agent/scripts/install_universal.py --project . --adapters all --init-records` |
| Update ke versi terbaru | `git pull` di folder repo, lalu jalankan ulang `install.ps1` / `install.sh` |

*(Di Windows PowerShell, ganti `~/.skill-agent` dengan `"$HOME\.skill-agent"`.)*

---

## 5. Masalah Umum

| Masalah | Solusi |
| :--- | :--- |
| `python not recognized` | Install Python dari `python.org`, centang **`Add Python to PATH`**, buka ulang terminal. |
| AI terasa belum mengikuti aturan | Tutup & buka ulang aplikasi AI, lalu mulai **chat baru**. |
| `Skill` tidak muncul di daftar slash command | Pastikan nama yang diketik **`/skill-agent`** (pakai strip `-`, bukan `_`). |
| Ingin tidak ada file `.ai-records/` ikut ke Git | Tambahkan `.ai-records/` ke `.gitignore` project. |
