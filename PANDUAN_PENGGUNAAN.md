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

## 2. Pemakaian Sehari-Hari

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
