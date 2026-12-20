# PANDUAN LENGKAP PENGGUNAAN — SKILL-AGENT-NOW

Panduan ini menjawab secara langsung cara memasang, mengaktifkan, dan memakai **SKILL-AGENT-NOW** di seluruh AI Agent (baik aplikasi desktop/IDE/CLI maupun AI berbasis web).

---

## 1. Pertanyaan Paling Penting: Harus Ambil dari GitHub Setiap Bikin Project Baru, atau Cukup SEKALI INSTALL Saja?

### Jawaban Singkat: **CUKUP SEKALI INSTALL SAJA (`--global`)!**

Kamu **TIDAK PERLU** `git clone` atau download ulang dari GitHub setiap kali ingin mengerjakan project baru.

Mengapa cukup sekali install?
1. Saat kamu menjalankan installer dengan flag **`--global`** satu kali di laptop/PC kamu, script otomatis memasang `skill-agent-now` ke **folder global semua aplikasi AI Agent** sekaligus:
   - **Antigravity / Gemini CLI** (`~/.gemini/config/skills/` & `~/.gemini/GEMINI.md`)
   - **Universal AgentSkills** (`~/.agents/skills/skill-agent-now/`)
   - **Claude Code** (`~/.claude/skills/` & `~/.claude/CLAUDE.md`)
   - **OpenAI Codex** (`~/.codex/skills/` & `~/.codex/AGENTS.md`)
   - **OpenCode** (`~/.config/opencode/skills/` & `~/.config/opencode/AGENTS.md`)
   - **Cursor** (`~/.cursor/skills/`)
   - **Windsurf** (`~/.codeium/windsurf/skills/`)
   - **GitHub Copilot** (`~/.copilot/skills/`)
   - **Cline** (`~/Documents/Cline/Skills/` bila terpasang)
   - **Pusat Memori Global** (`~/.skill-agent-now/`)
2. Daftar model AI dari screenshot kamu juga disimpan secara global di `~/.skill-agent-now/MODELS_REGISTRY.md`. Jadi ketika kamu membuat folder project baru ke-2, ke-3, sampai ke-100, AI **sudah langsung hafal** daftar model yang kamu punya tanpa perlu minta screenshot ulang!

### Kapan Saya Perlu Memasang ke Dalam Folder Project (`--project`)? *(Opsional)*
Kamu hanya perlu menjalankan sinkronisasi `--project` apabila:
- **Kerja Tim di GitHub**: Kamu ingin teman setim yang nge-*clone* repo project kamu ikut memakai aturan `SKILL-AGENT-NOW` otomatis meskipun laptop mereka belum install global.
- **Memakai IDE yang Hanya Membaca File Lokal Folder** (misalnya Kiro `.kiro/steering/`, Trae `.trae/rules/`, Roo/Kilo `.roo/rules/`, atau Aider `CONVENTIONS.md`).

Dan bahkan untuk mode `--project`, kamu **tetap tidak perlu ambil dari GitHub lagi** — cukup panggil dari file yang sudah terpasang di laptopmu:
```bash
python "~/.skill-agent-now/scripts/install_universal.py" --project . --init-records
```

---

## 2. Cara Install Pertama Kali (Hanya 1 Menit)

### A. Untuk Semua AI Coding Agent di Laptop/PC (Antigravity, Codex, OpenCode, Claude Code, Cursor, Windsurf, Cline, Copilot, dll.)

Buka terminal (PowerShell / CMD / Terminal macOS / Linux), jalankan **sekali saja**:

```bash
git clone https://github.com/gatramalvino02/SKILL-AGENT-NOW.git
cd SKILL-AGENT-NOW
python scripts/install_universal.py --global --doctor
```

*(Alternatif bila kamu memakai ekosistem `npx skills`)*:
```bash
npx skills add gatramalvino02/SKILL-AGENT-NOW -g
```

Selesai! Sekarang buka folder project baru manapun di AI agent favoritmu, skill sudah langsung aktif.

### B. Untuk AI Agent Berbasis Web / Chat / Cloud Sandbox (ChatGPT, Claude Web, Gemini Web, DeepSeek, Grok, Bolt.new, Lovable, Replit, v0, OpenWebUI)

Karena AI web berjalan di browser tanpa akses folder global laptopmu:
1. Buka file **`PORTABLE_CAPSULE.md`**.
2. Copy teks dari `--- BEGIN SKILL-AGENT-NOW CAPSULE ---` sampai `--- END SKILL-AGENT-NOW CAPSULE ---`.
3. Tempelkan **sekali saja** ke menu **Custom Instructions / System Prompt / Project Instructions / Gems** di akun AI web kamu.
4. Setiap mulai chat baru, AI web tersebut otomatis mematuhi seluruh aturan `SKILL-AGENT-NOW`!

---

## 3. Alur Pemakaian Sehari-hari (Dari Awal Sampai Project Selesai)

### Tahap 1 — Onboarding Pertama Kali (Kirim Screenshot Daftar Model)
Saat pertama kali kamu memakai skill ini dan menyuruh agent membaca instruksi skill, misalnya ketik:
> `"Baca dan aktifkan instruksi skill-agent-now"`

Karena `MODELS_REGISTRY.md` belum terisi, AI akan otomatis membalas:
> *"Silakan kirimkan **screenshot** daftar model AI (beserta opsi thinking/reasoning jika ada) yang tersedia di aplikasi/agent kamu saat ini..."*

**Yang perlu kamu lakukan:**
- Kirimkan **1–2 screenshot** dropdown pilihan model & pilihan level *Thinking/Reasoning* di aplikasi AI yang kamu pakai (atau ketik daftarnya kalau chat tidak mendukung upload gambar).
- AI otomatis membagi model kamu ke kasta **`LIGHT`** (hemat kuota), **`BALANCED`** (kerja harian), dan **`HEAVY`** (otak arsitek / eksekusi sekali jalan), lalu menyimpannya ke `.ai-records/MODELS_REGISTRY.md` & global `~/.skill-agent-now/MODELS_REGISTRY.md`.

---

### Tahap 2 — Mulai Project Baru (Bebas Pakai Prompt Minim / Singkat!)
Kamu tidak perlu pusing menulis prompt panjang lebar. Contoh kamu cuma mengetik:
> `"Gua mau bikin website booking barbershop"` atau `"Bikinin backend sistem inventory gudang"`

Maka AI **dilarang berhalusinasi liar** dan akan otomatis melakukan 3 hal singkat:
1. **Optimasi Prompt**: Menampilkan versi prompt yang sudah dipertajam + konsep solusi terbaik.
2. **Rekomendasi & Pilihan Stack Lengkap**:
   - Memberikan **1 Paket Stack Rekomendasi Terbaik** (jadi kalau kamu setuju tinggal balas *"pakai rekomendasi lu"*).
   - Menanyakan konfirmasi singkat pilihan: **Bahasa/Runtime** (TS/JS, Python, Go, Rust, dll.), **Framework** (Next.js, React, FastAPI, Flutter, dll.), **Database/Storage** (PostgreSQL, Supabase, SQLite, MySQL, Redis, dll.), **Integrasi penting**, dan **Mau Deploy ke mana** (Vercel, Cloudflare, Railway, VPS Docker, Play Store, dll.).
3. **Otomatis Membuat `BLUEPRINT.md`**:
   Setelah konsep & stack disepakati, AI langsung menulis file `.ai-records/BLUEPRINT.md` yang berisi:
   - Arsitektur & stack final
   - Pengembangan dari ide awal kamu menjadi spesifikasi matang
   - Daftar `Step 1..N` lengkap dengan label kasta model (`[LIGHT]`, `[BALANCED]`, `[HEAVY]`)
   - **Ide Tambahan Otomatis dari AI** (*Quick-Win Polish* & *Phase-2 Expansion*) supaya kamu punya gambaran nyata pengembangan fitur ke depannya tanpa bingung.

---

### Tahap 3 — Pilih 1 dari 2 Cabang Eksekusi Sesuai Gaya Kerjamu!

Setelah `BLUEPRINT.md` jadi (atau saat ingin mengeksekusi tugas), kamu punya **2 kalimat komando sakti**:

#### Cabang 1: Mode Hemat Kuota Maksimal (Step-by-Step + Panduan Ganti Model)
Ketik prompt:
> **`gas jalankan step by step`**

**Apa yang dilakukan AI?**
- AI hanya mengerjakan **1 step** terlebih dahulu, memverifikasi hasilnya di latar belakang dengan token super irit, dan mencatatnya ke `.ai-records/WORK_LOG.md`.
- Setelah Step 1 beres, AI **berhenti sejenak** dan mengarahkanmu secara spesifik berdasarkan model dari screenshot kamu:
  > *"Step 1 selesai [x]. Untuk Step 2 (Desain Schema & Auth — Tier: HEAVY), silakan ganti ke **Model: `<Nama Model Heavy Kamu>`** dan set **Thinking: `High`**, lalu ketik `lanjut`."*
- Begitu seterusnya berulang di setiap step sampai seluruh `BLUEPRINT.md` tercentang `[x]`! Model mahal hanya dipakai di step berat, sedangkan step ringan memakai model hemat.

#### Cabang 2: Mode Tancap Gas Sekaligus (Zero Interruption)
Ketik prompt:
> **`jalankan sekaligus tanpa membuat kesalahan`**

**Apa yang dilakukan AI?**
- Di awal, AI langsung merekomendasikan **1 model terkuat + setting Thinking terbaik** dari koleksi modelmu yang sanggup menuntaskan seluruh blueprint sekaligus dengan minim risiko salah.
- Begitu kamu memakai model tersebut / mengonfirmasi jalan, AI **mengeksekusi seluruh Step 1 sampai selesai sekaligus** tanpa berhenti dan tanpa cerewet menyuruh ganti model lagi di tengah jalan!

---

### Tahap 4 — Laporan Akhir Singkat, Padat, Before-After & Transparan
Setiap selesai mengerjakan tugas, AI wajib memberikan laporan **4 Blok Ringkas**:
1. **Apa yang Dikerjakan & Konsep Intinya** (file apa yang diubah & penjelasan konsepnya secara padat supaya kamu 100% paham apa yang terjadi).
2. **Before -> After** (kondisi sebelum vs sesudah dikerjakan + bukti hasil test/verifikasi).
3. **Sudah Dilakukan vs Batasan Agent** (transparansi penuh tentang apa yang sudah beres otomatis dan apa batasan yang tidak bisa disentuh agent, misalnya API key produksi pihak ketiga atau setting dashboard domain eksternal).
4. **Langkah Lanjutan**.

---

## 4. Cara Menggabungkan dengan Skill Agent Lain (Walau Beda Folder / File)

`SKILL-AGENT-NOW` dirancang sebagai **Meta-Kernel** sehingga tidak akan bentrok dengan skill lain (misalnya skill UI/UX, skill framework Next.js/Laravel, `.cursor/rules` lain, atau `CLAUDE.md` bawaan kantor).

- **Otomatis**: Saat `san_engine.py init` atau `sync-skills` berjalan, ia memindai seluruh skill lain di `.agents/skills/`, `.claude/skills/`, `.codex/skills/`, `.opencode/skills/`, `.cursor/rules/`, `.windsurf/rules/`, `.clinerules/`, dan folder global, lalu menyinkronkannya ke `.ai-records/LINKED_SKILLS.md`.
- **Manual (Jika Skill Lain Berada di Folder Bebas di Luar Project, misal `D:\Koleksi-Skill\ui-pro`)**:
  Jalankan sekali perintah ini (atau suruh AI menjalankannya):
  ```bash
  python "~/.skill-agent-now/scripts/san_engine.py" link-skill "D:\Koleksi-Skill\ui-pro" --cwd .
  ```
  Maka kedua skill langsung tersinkronisasi! Skill eksternal mengatur *gaya koding spesifik domainnya*, sementara `SKILL-AGENT-NOW` menjaga *penghematan token, anti-halusinasi, critical thinking, record otomatis, dan kepatuhan 100% pada prompt kamu*.

---

## 5. Cara Kerja Penghematan Token Latar Belakang (Near-Zero Token Background)

Mengapa menjalankan testing/build di AI biasa sangat boros token? Karena ratusan baris log `npm test` / `pytest` / `tsc` yang lulus ikut masuk ke chat AI.

Di `SKILL-AGENT-NOW`, AI menjalankan test/build secara **paralel bersamaan** lewat `san_engine.py verify .` atau `run-parallel`:
- Seluruh log mentah disimpan ke disk lokal (`.ai-records/logs/last_run.log` = **0 token AI!**).
- Jika semua test lulus, yang dikirim ke otak AI **hanya 1 baris (~12 token!)**:
  `PASS [3/3 tasks | 1.8s | saved ~4200 tokens -> .ai-records/logs/last_run.log]`
- Jika ada yang error, hanya baris inti penyebab error (`<= 15 baris`) yang dikirim ke AI.
- Kamu bahkan bisa mengecek total token yang berhasil dihemat kapan saja dengan perintah:
  ```bash
  python "~/.skill-agent-now/scripts/san_engine.py" stats --cwd .
  ```

---

## 6. Cara Update Skill di Masa Depan

Kalau suatu saat kamu memperbarui repo GitHub `SKILL-AGENT-NOW` dan ingin memperbarui instalasi global di laptopmu, cukup jalankan 2 baris ini di folder repo `SKILL-AGENT-NOW`:

```bash
git pull
python scripts/install_universal.py --global
```
*(Tenang saja: file `MODELS_REGISTRY.md` milikmu yang sudah tersimpan secara global tetap aman dan tidak akan terhapus saat update!)*
