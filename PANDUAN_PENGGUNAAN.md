# Panduan Santai & Lengkap — SKILL-AGENT-NOW

> **Ringkasan 5 Detik:**
> 1. **Pasang SEKALI saja** di laptop (folder hasil download/`git clone` **boleh dihapus** setelah selesai).
> 2. **Cara pakai:** Panggil **`/skill-agent-now`** atau **`@skill-agent-now`** *(di Codex: `$skill-agent-now`)* **1 kali saja** di awal chat — **gak perlu ngetik apa-apa lagi!**
> 3. **Kalau project sudah jadi:** AI otomatis memindai seluruh isi folder, stack, route, database, dan riwayat git, lalu menyimpannya ke **`.ai-records/`** biar langsung nyambung dan gak bingung.
> 4. **Kalau folder masih kosong:** AI langsung tanya mau bikin apa (+ rekomendasi stack & `BLUEPRINT.md`).

---

## Bagian 1 — Cara Pasang (Pilih Sesuai Kondisimu)

### Kondisi 1: Windows (Punya Git & Python)
Buka **PowerShell**, lalu *copy-paste* 3 baris ini (atau jalankan `.\install.ps1`):
```powershell
git clone https://github.com/gatramalvino02/SKILL-AGENT-NOW.git
cd SKILL-AGENT-NOW
python scripts/install_universal.py --global --doctor
```
- Jika muncul **`GLOBAL INSTALL COMPLETE`** dan **`Activation Mode = ON-DEMAND`** → **BERES!**
- **Folder `SKILL-AGENT-NOW` hasil download itu boleh langsung dihapus** karena semua file sudah tersalin ke sistem laptopmu.
- Restart / buka **chat baru** di aplikasi AI kamu.

### Kondisi 2: Windows (Tidak Punya Git / Error `git not recognized`)
1. Buka repo GitHub **SKILL-AGENT-NOW** → klik tombol hijau **`Code`** → **`Download ZIP`**.
2. Ekstrak ZIP → buka foldernya → klik address bar folder → ketik `powershell` → Enter.
3. Jalankan:
```powershell
python scripts/install_universal.py --global --doctor
```
*(Error `python not recognized`? Install Python dari `python.org`, **wajib centang `Add Python to PATH`**, lalu ulangi langkah 3.)*

### Kondisi 3: Mac (macOS) atau Linux
```bash
git clone https://github.com/gatramalvino02/SKILL-AGENT-NOW.git
cd SKILL-AGENT-NOW
python3 scripts/install_universal.py --global --doctor
```

### Kondisi 4: Pakai Node.js (`npx`)
```bash
npx skills add gatramalvino02/SKILL-AGENT-NOW -g
```

### Kondisi 5: Cuma Pakai AI di Browser / HP (ChatGPT, Claude Web, Gemini Web, Bolt, Lovable, Replit, v0)
1. Buka file **`PORTABLE_CAPSULE.md`** di GitHub.
2. Copy blok dari `--- BEGIN SKILL-AGENT-NOW CAPSULE ---` sampai `--- END SKILL-AGENT-NOW CAPSULE ---`.
3. Tempel **sekali saja** ke *Custom Instructions / System Prompt / Project Instructions* (atau upload filenya di awal chat).

### Kondisi 6: Opsional — Ingin Mode *Always-On* (Aktif Terus Tanpa Dipanggil)
Secara **default**, skill ini **hanya aktif saat dipanggil** (`@skill-agent-now` / `/skill-agent-now`) biar gak bikin bingung. Tapi kalau kamu *memang pengen* aktif otomatis di semua chat tanpa dipanggil:
```bash
python scripts/install_universal.py --global --always-on --doctor
```
*(Mau balik ke mode dipanggil lagi? Cukup jalankan `python scripts/install_universal.py --global --doctor` — blok global auto-on akan otomatis dibersihkan dengan aman.)*

### Kondisi 7: Kerja Bareng Tim di Repo Git / IDE Lokal-Only (Kiro, Trae, Zed, Aider)
Masuk ke folder project timmu, lalu jalankan (tanpa perlu ke GitHub lagi):
```powershell
# Windows
python "$HOME\.skill-agent-now\scripts\install_universal.py" --project . --adapters all --init-records
```
```bash
# macOS / Linux
python3 ~/.skill-agent-now/scripts/install_universal.py --project . --adapters all --init-records
```

---

## Bagian 2 — Cara Memanggil (Gak Bikin Bingung!)

Cukup panggil **1 kali saja** di awal chat di dalam **folder project kamu**:

| Aplikasi AI | Cara Panggil |
| :--- | :--- |
| **Antigravity** | `/skill-agent-now` atau `@skill-agent-now` |
| **Claude Code / OpenCode** | `/skill-agent-now` |
| **OpenAI Codex** | `$skill-agent-now` |
| **Cursor / Windsurf** | `@skill-agent-now` *(atau `/skill-agent-now`)* |
| **Cline / Roo / Kilo / Copilot** | Ketik `"Aktifkan skill-agent-now"` (atau `@skill-agent-now`) |
| **AI Web (ChatGPT, dll.)** | Kirim `/skill-agent-now` *(setelah `PORTABLE_CAPSULE.md` dipasang)* |

**Catatan Penting:** Kamu cukup ketik **`/skill-agent-now`** atau **`@skill-agent-now`** **sendirian tanpa perlu ngetik prompt tambahan apa pun!**

---

## Bagian 3 — Apa yang Terjadi Saat Kamu Memanggil `@skill-agent-now` / `/skill-agent-now`? (Semua Kemungkinan)

### Kasus A: Project Kamu SUDAH JADI / Sudah Ada Isinya (Zero-Prompt Auto-Scan!)
Kamu tinggal buka folder project lamamu di VS Code/IDE → ketik **`/skill-agent-now`** (atau **`@skill-agent-now`**) → **Enter**. **Udah, gak perlu jelasin apa-apa!**

Skill ini otomatis menjalankan **`san_engine.py onboard .`** di latar belakang (**0 token log**!) dan langsung membuat **memori lengkap** di dalam folder `.ai-records/`:
- **`PROJECT_MEMORY.md`** → rangkuman stack, framework, perintah run/build/test, daftar route/API, tabel database, `TODO`/`FIXME`, riwayat commit Git (*apa aja yang sudah dikerjain*), dan struktur seluruh folder.
- **`CODEBASE_MAP.md`** → peta cepat tiap file → peran → jumlah baris → nama fungsi/class/export penting (jadi nanti AI langsung loncat ke file yang tepat tanpa baca ulang semua!).
- **`BLUEPRINT.md`** → daftar `[x]` apa yang **sudah selesai** + saran langkah selanjutnya & ide pengembangan (tidak akan menimpa `BLUEPRINT.md` kalau kamu sudah punya sendiri).
- **`ACTIVE_STATE.md` & `WORK_LOG.md`** → mencatat kondisi baseline & riwayat pekerjaan.
- **`HANDOFF_CAPSULE.md`** → ringkasan 20 baris kalau suatu hari kamu mau pindah ke aplikasi AI lain (misal Antigravity → Codex → OpenCode).
- **Cepat & Hemat (Smart Cache):** Kalau dipanggil lagi di project yang sama dan file belum berubah, engine otomatis pakai *cache* (`project_fingerprint.json`) jadi **gak buang waktu maupun token!** *(Mau paksa scan ulang total? Suruh AI jalankan `onboard . --force`.)*

Setelah itu AI langsung kasih laporan singkat: *"Oh project ini pakai stack X, sudah punya Y route & Z fitur, terakhir ngerjain commit ini, mau lanjut apa?"* — **gak ada lagi drama AI linglung!**

### Kasus B: Folder Kamu MASIH KOSONG (Project Baru)
Kamu buat folder kosong baru → buka di VS Code/IDE → ketik **`/skill-agent-now`** (atau langsung bareng ide: `"/skill-agent-now mau bikin web booking cafe"`).
- AI langsung tanya mau bikin apa *(atau kalau sudah disebut, langsung rapiin prompt pendekmu + kasih 1 paket rekomendasi stack + pilihan bahasa, framework, database, & target deploy)*.
- Setelah sepakat, AI bikin **`.ai-records/BLUEPRINT.md`** lengkap dengan **Ide Tambahan Otomatis**.

### Kasus C: Pertama Kali Banget Dipakai (Onboarding Screenshot Model)
Kalau daftar model belum tersimpan (`UNCONFIGURED`), AI akan minta **1 kali** screenshot daftar model AI + opsi *Thinking* di aplikasimu.
- Kirim screenshot-nya → AI otomatis bagi ke **`LIGHT`** (hemat), **`BALANCED`** (harian), dan **`HEAVY`** (terkuat), lalu menyimpannya **global**. Di project berikutnya **tidak perlu kirim screenshot lagi**.

### Kasus D: Saat Mulai Eksekusi Tugas — Pilih 2 Mode
1. **Hemat Kuota Maksimal:** Ketik **`gas jalankan step by step`**
   → AI kerjain 1 step, tes latar belakang (~0 token), berhenti, lalu ngarahin ganti model & *thinking* buat step berikutnya. Kamu ganti model → balas `lanjut`.
2. **Cepat Beres Sekaligus:** Ketik **`jalankan sekaligus tanpa membuat kesalahan`**
   → AI rekomendasikan 1 model terkuat **sekali di awal**, lalu beresin Step 1 sampai tamat tanpa berhenti nyuruh ganti model lagi.

### Kasus E: Pindah Aplikasi AI di Tengah Project (Kuota Habis)
Buka folder project yang sama di aplikasi AI lain (misal Antigravity → Codex/Cursor/OpenCode) → ketik **`/skill-agent-now`**. AI baru otomatis baca `HANDOFF_CAPSULE.md`, `PROJECT_MEMORY.md`, dan `CODEBASE_MAP.md` — **langsung nyambung!**

### Kasus F: Digabung (Mix) dengan Skill Lain & Kalau Aturan Bentrok
- Skill di folder standar otomatis terindeks ke **`.ai-records/LINKED_SKILLS.md`**.
- Skill di folder bebas luar project? Ketik: `"Hubungkan skill di D:\Folder-Skill-Lain dan sinkronkan"`.
- **Kalau aturannya saling bentrok**, AI otomatis pakai **Jalan Tengah Aman**:
  1. Keamanan / hapus / `git push` → aturan paling aman menang.
  2. Framework / pola kode → skill domain & isi `package.json` project-mu menang; `SKILL-AGENT-NOW` tetap jaga hemat token, `PREP-V`, dan catatan.
  3. Format laporan (panjang vs singkat) → poin penting skill lain diringkas padat di dalam laporan 4 blok `Before -> After`.
  4. Deadlock keras → tanya 1x cuma 2 baris + saran jalan tengah, lalu dikunci lewat `resolve-conflict`.

### Kasus G: Update Versi Terbaru dari GitHub
Jika folder clone masih ada, masuk ke sana lalu jalankan `git pull` + `python scripts/install_universal.py --global --doctor`. *(Kalau sudah dihapus, tinggal clone ulang & jalankan perintah instal — `MODELS_REGISTRY.md` global kamu **tetap aman gak terhapus!**)*

---

## Bagian 4 — Troubleshooting 10 Detik

| Masalah | Solusi |
| :--- | :--- |
| `python not recognized` | Install Python dari `python.org`, **centang `Add Python to PATH`**, restart PowerShell. Di Mac/Linux pakai `python3`. |
| `git not recognized` | Pakai **Kondisi 2 (Download ZIP)**. |
| Ketik `/skill-agent-now` belum muncul di daftar | Pastikan sudah **tutup & buka ulang** app AI setelah install `--global`. |
| Punya project lama, file `.env` aman? | **Aman 100%.** Scanner **tidak pernah membaca isi file `.env`**, `*.key`, `*.pem`, atau file rahasia lainnya (hanya nama kunci dari `.env.example`). |
| Folder project raksasa (`node_modules` / `dist`) bikin lama? | **Tidak.** `node_modules`, `.git`, `dist`, `build`, `venv`, `target`, file biner & lockfile **otomatis dilewati**. |

---

## Bagian 5 — Cheatsheet Perintah Opsional (Biasanya Diurus AI Sendiri)
```bash
# Cek status instalasi, mode aktif (ON-DEMAND / ALWAYS-ON) & ukuran token
python "~/.skill-agent-now/scripts/install_universal.py" --doctor

# Scan / onboard ulang project lama secara paksa
python "~/.skill-agent-now/scripts/san_engine.py" onboard . --force

# Verifikasi paralel + cek secret/debug/TODO + auto-record sekaligus (1 perintah!)
python "~/.skill-agent-now/scripts/san_engine.py" verify . --hygiene --track --summary "Deskripsi singkat"

# Cari cepat di peta project / riwayat kerja (tanpa baca semua file)
python "~/.skill-agent-now/scripts/san_engine.py" find "login"
python "~/.skill-agent-now/scripts/san_engine.py" find-history "error"

# Rapikan aturan MISTAKES_GUARD yang terlalu panjang
python "~/.skill-agent-now/scripts/san_engine.py" prune

# Cek total token yang berhasil dihemat
python "~/.skill-agent-now/scripts/san_engine.py" stats --cwd .
```
