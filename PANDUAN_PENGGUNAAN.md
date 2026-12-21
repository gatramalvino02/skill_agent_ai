# Panduan Santai & Lengkap — SKILL-AGENT-NOW

> **Ringkasan 5 Detik:**
> 1. **Pasang SEKALI saja** di laptop/HP — tidak perlu download dari GitHub tiap bikin project baru.
> 2. **Tidak perlu** ngetik `/skill-agent-now` atau `@skill-agent-now` di setiap chat — otomatis jalan sendiri.
> 3. **Bingung mulai?** Cukup cari kondisimu di daftar bawah, lalu ikuti langkah singkatnya.

---

## Bagian 1 — Cara Pasang (Pilih Sesuai Kondisimu)

Pilih **salah satu** yang paling cocok dengan perangkatmu sekarang.

### Kondisi 1: Pakai Windows (Laptop / PC Biasa)
Buka **PowerShell** (klik Start -> ketik `PowerShell` -> Enter), lalu *copy-paste* 3 baris ini sekaligus:

```powershell
git clone https://github.com/gatramalvino02/SKILL-AGENT-NOW.git
cd SKILL-AGENT-NOW
python scripts/install_universal.py --global --doctor
```

- **Kalau muncul tulisan `GLOBAL INSTALL COMPLETE` dan `LEAN OK` -> BERES!**
- Tutup lalu buka ulang aplikasi AI kamu (atau buka *chat baru*).

### Kondisi 2: Pakai Windows, Tapi Tidak Punya Git / Error `git not recognized`
1. Buka link GitHub **SKILL-AGENT-NOW**, klik tombol hijau **`Code`** -> **`Download ZIP`**.
2. Ekstrak file ZIP itu (misal ke `C:\SKILL-AGENT-NOW`).
3. Buka folder hasil ekstrak -> klik address bar folder -> ketik `powershell` -> Enter.
4. Jalankan 1 baris ini:
```powershell
python scripts/install_universal.py --global --doctor
```
- **Kalau error `python not recognized`**: install Python dulu dari `python.org` (saat install **wajib centang `Add Python to PATH`**), lalu ulangi langkah 4.

### Kondisi 3: Pakai Mac (macOS) atau Linux
Buka **Terminal**, lalu jalankan:

```bash
git clone https://github.com/gatramalvino02/SKILL-AGENT-NOW.git
cd SKILL-AGENT-NOW
python3 scripts/install_universal.py --global --doctor
```
*(Kalau `python3` sukses, langsung tutup lalu buka chat baru di aplikasi AI kamu.)*

### Kondisi 4: Pakai Node.js (`npx`)
Kalau di laptopmu sudah terpasang Node.js, cukup 1 baris ini:

```bash
npx skills add gatramalvino02/SKILL-AGENT-NOW -g
```

### Kondisi 5: Cuma Pakai AI di Browser / HP (Tanpa Install Apa Pun!)
Untuk **ChatGPT, Claude Web, Gemini Web, DeepSeek, Grok, Bolt.new, Lovable, Replit, v0**:
1. Buka file **`PORTABLE_CAPSULE.md`** di GitHub.
2. Copy teks dari `--- BEGIN SKILL-AGENT-NOW CAPSULE ---` sampai `--- END SKILL-AGENT-NOW CAPSULE ---`.
3. Tempel **sekali saja** ke pengaturan akun AI kamu:
   - **ChatGPT**: *Settings -> Personalization -> Custom Instructions*
   - **Claude.ai**: *Profile -> Personal Preferences* (atau *Projects -> Instructions*)
   - **Gemini Web**: *Gems -> Buat Gem -> Instructions* (atau *Saved Info*)
   - **Bolt / Lovable / Replit / v0**: *Project Instructions / System Rules*
4. Simpan -> selesai!

### Kondisi 6: Kerja Bareng Tim di Repo Git / Pakai IDE Khusus (Kiro, Trae, Zed, Aider)
Kalau kamu mau teman setim (atau IDE lokal-only seperti Kiro/Trae/Zed/Aider) ikut otomatis patuh di **1 folder project tertentu**, masuk ke folder project itu lalu jalankan **1 baris** ini (tanpa download ulang dari GitHub):

```powershell
# Windows (PowerShell)
python "$HOME\.skill-agent-now\scripts\install_universal.py" --project . --adapters all --init-records
```
```bash
# macOS / Linux
python3 ~/.skill-agent-now/scripts/install_universal.py --project . --adapters all --init-records
```
- **Aman:** File aturan lamamu (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) **tidak akan dihapus**, hanya ditambahkan blok `SKILL-AGENT-NOW` di bawahnya.

---

## Bagian 2 — Perlu Ketik `/skill-agent-now` atau `@skill-agent-now` Terus?

**TIDAK PERLU.** Cukup ngobrol/kasih perintah kerja seperti biasa.

Aturan sudah aktif otomatis karena installer memasang file aturan *always-on* sekaligus. Panggil manual **1 kali saja** hanya kalau kamu melihat AI-nya belum sadar:

| Aplikasi AI | Otomatis Aktif? | Kalau Belum Sadar, Ketik 1x di Awal Chat |
| :--- | :---: | :--- |
| **Antigravity** | **Ya** | `"Baca dan aktifkan skill-agent-now"` |
| **Claude Code** | **Ya** | `/skill-agent-now` |
| **OpenAI Codex** | **Ya** | `$skill-agent-now` |
| **OpenCode** | **Ya** | `/skill-agent-now` |
| **Cursor** | **Ya** | `@skill-agent-now` *(atau `/skill-agent-now`)* |
| **Windsurf** | **Ya** | `@skill-agent-now` |
| **Cline / Roo / Kilo** | **Ya** | `"Baca dan aktifkan skill-agent-now"` |
| **GitHub Copilot** | **Ya** | `#file:AGENTS.md aktifkan aturan` |
| **Kiro / Trae / Zed / Aider** | **Ya** *(setelah Kondisi 6)* | Aider: `/read CONVENTIONS.md` |
| **AI Web (ChatGPT, dll.)** | **Ya** *(setelah Kondisi 5)* | Upload `PORTABLE_CAPSULE.md` di awal chat |

---

## Bagian 3 — Cara Pakai Sehari-Hari (Semua Kemungkinan)

Tinggal cari situasi yang lagi kamu alami -> tiru bagian **"Kamu ketik"**.

### 1. Pertama Kali Banget Setelah Install
- **Kamu ketik:** `"Baca instruksi skill-agent-now dan mulai onboarding model"`
- **Yang terjadi:** AI minta **screenshot daftar model AI** (+ pilihan *Thinking Low/Medium/High* kalau ada). Kirim screenshot-nya *(atau ketik daftarnya kalau AI gak bisa baca gambar)*.
- **Hasilnya:** AI otomatis membagi model kamu ke **`LIGHT`** (hemat), **`BALANCED`** (harian), dan **`HEAVY`** (terkuat), lalu menyimpannya **permanen**. Di project baru berikutnya **tidak perlu kirim screenshot lagi**.

### 2. Mau Bikin Project Baru, Tapi Bingung / Prompt Pendek
- **Kamu ketik:** `"Gua mau bikin web booking barbershop"` *(singkat banget gak masalah!)*
- **Yang terjadi:** AI **tidak langsung ngasal ngoding**, tapi otomatis:
  1. Merapikan prompt kamu biar tajam.
  2. Ngasih **1 paket stack rekomendasi** + pilihan singkat *(bahasa, framework, database, integrasi, mau deploy ke mana)*.
  3. Kalau kamu bingung milih, cukup balas: **`"pakai rekomendasi lu"`**.
  4. AI langsung bikin file **`.ai-records/BLUEPRINT.md`** lengkap dengan rencana Step 1..N + **Ide Tambahan Otomatis** biar makin mantap.

### 3. Sudah Punya Project Lama (Mau Tambah Fitur / Benerin Bug)
- **Kamu ketik:** `"Tambah fitur export Excel di halaman laporan"` atau `"Fix error login 500"`
- **Yang terjadi:** AI otomatis baca file yang relevan saja (hemat token), cek dulu biar gak asal nebak, ngerjain, ngetes di latar belakang tanpa nyampah log di chat, lalu kasih ringkasan **`Before -> After` + batasan agent**.

### 4. Mau SUPER HEMAT Kuota (Step-by-Step + Arahan Ganti Model)
- **Kamu ketik:** **`gas jalankan step by step`**
- **Yang terjadi:**
  - AI cuma kerjain **Step 1**, cek hasilnya, lalu **berhenti**.
  - AI ngasih instruksi jelas: *"Untuk Step 2, ganti model ke **[Nama Model]** Thinking **[High/Medium/Low]**, lalu ketik `lanjut`."*
  - Kamu ganti model -> ketik **`lanjut`** -> ulangi terus sampai beres!

### 5. Mau Cepet Beres SEKALIGUS Tanpa Ditanya-Tanya
- **Kamu ketik:** **`jalankan sekaligus tanpa membuat kesalahan`**
- **Yang terjadi:**
  - Di awal, AI cukup **1 kali** menyarankan 1 model terkuat milikmu.
  - Setelah kamu pakai / konfirmasi jalan, AI **beresin Step 1 sampai tamat sekaligus** tanpa ganggu nyuruh ganti model lagi.

### 6. Kuota Habis di 1 App, Mau Pindah ke App AI Lain
Misal pagi pakai **Antigravity / Claude Code**, siangnya kuota habis mau lanjut di **Codex / OpenCode / Cursor** pada folder project yang sama:
- **Kamu ketik (di app baru):** `"Lanjutkan dari .ai-records/HANDOFF_CAPSULE.md dan BLUEPRINT.md"`
- **Yang terjadi:** AI baru langsung nyambung di step terakhir tanpa kamu harus cerita ulang dari awal!

### 7. Mau Digabung (Mix) dengan Skill Lain & Takut Bentrok
Misal kamu punya skill UI, skill Next.js, aturan tim (`CLAUDE.md`/`.cursor/rules`), atau folder skill di drive lain (`D:\Skill-Lain\...`):
- **Kalau skill-nya di folder project/global standar:** otomatis terdeteksi & disinkronkan sendiri, kamu gak perlu ngapa-ngapain.
- **Kalau skill-nya di folder bebas luar project:** cukup ketik ke AI:
  > `"Hubungkan skill di folder D:\Skill-Lain\nama-skill dan sinkronkan dengan skill-agent-now"`
- **Kalau aturannya saling bentrok, apa yang terjadi?**
  AI otomatis ambil **Jalan Tengah yang Aman**:
  1. **Soal keamanan / hapus / `git push`:** aturan paling aman selalu menang (gak bakal hapus/push diam-diam).
  2. **Soal framework / kodingan spesifik:** skill domain & isi `package.json` project-mu yang diikuti, sedangkan `SKILL-AGENT-NOW` tetap jaga hemat token, anti-halusinasi, testing, & catatan.
  3. **Soal gaya jawaban (panjang vs singkat):** semua poin penting skill lain tetap ditulis padat di dalam laporan 4 blok (tanpa basa-basi & tanpa cetak ulang kode lama).
  4. **Kalau benar-benar buntu (2 aturan berlawanan keras):** AI tanya **1 kali** cuma 2 baris + saran jalan tengah, lalu menyimpan keputusanmu agar semua aplikasi AI lain ikut patuh selamanya.

### 8. Cuma Mau Tanya-Jawab / Konsultasi / Non-Coding
- **Kamu ketik:** pertanyaan bebas seperti biasa (misal `"mending pakai Supabase atau PostgreSQL VPS?"` atau `"bikinin SOP marketing"`).
- **Yang terjadi:** AI tidak baca-baca file project yang gak perlu (0 pemborosan token) dan langsung jawab padat dengan opsi + 1 rekomendasi terbaik.

### 9. Tiba-Tiba Di 1 Chat AI Kelihatan Lupa / Gak Nurut Aturan
- **Kamu ketik:** `"Patuhi SKILL-AGENT-NOW: hemat token, cek Before->After, dan catat ke .ai-records/"`
- **Yang terjadi:** AI langsung kembali ke jalur disiplin.

### 10. Aplikasi AI Kamu Rilis Model Baru / Kamu Ganti Langganan
- **Kamu ketik:** `"Update daftar model saya dengan screenshot terbaru ini"` *(sambil kirim screenshot baru)*.
- **Yang terjadi:** `MODELS_REGISTRY.md` lokal & global langsung diperbarui.

### 11. Mau Update SKILL-AGENT-NOW ke Versi Terbaru
Buka terminal di folder hasil `git clone` `SKILL-AGENT-NOW` dulu, lalu jalankan:
```bash
git pull
python scripts/install_universal.py --global --doctor
```
*(Daftar model dari screenshot kamu **tidak akan terhapus**.)*

---

## Bagian 4 — Kalau Ada Masalah (Troubleshooting Cepat)

| Masalah | Solusi 10 Detik |
| :--- | :--- |
| `python is not recognized` (Windows) | Install Python dari `python.org`, **centang `Add Python to PATH`**, lalu restart PowerShell. Di macOS/Linux pakai `python3`. |
| `git is not recognized` | Pakai **Kondisi 2 (Download ZIP)** — tidak butuh Git sama sekali. |
| Sudah install, tapi AI tetap gak kenal skill | Pastikan kamu **buka chat baru / restart aplikasi AI** setelah install `--global`. |
| Di project baru AI masih minta screenshot model | Cek apakah langkah 1 (simpan screenshot) sudah dijalankan lewat `--global`. Jika cuma chat web, browser memang gak punya akses disk laptop — tempel daftar model sekali di *Custom Instructions*. |
| Error `No such file or directory` saat jalankan perintah `--project` | Kamu belum pernah menjalankan `--global` (Kondisi 1–3). Jalankan `--global` sekali dulu. |

---

## Bagian 5 — Tenang, Kamu Gak Perlu Hafal Perintah Teknis!

File-file di dalam `.ai-records/` (`ACTIVE_STATE.md`, `BLUEPRINT.md`, `WORK_LOG.md`, `MISTAKES_GUARD.md`, `LINKED_SKILLS.md`, `HANDOFF_CAPSULE.md`, `logs/last_run.log`) **diurus otomatis oleh AI-nya**, bukan oleh kamu.

*(Opsional — hanya untuk yang suka cek manual lewat terminal)*:
```bash
# Cek kondisi instalasi & hemat token
python "~/.skill-agent-now/scripts/install_universal.py" --doctor

# Lihat total token yang sudah berhasil dihemat di project ini
python "~/.skill-agent-now/scripts/san_engine.py" stats --cwd .

# Tes/lint/build paralel versi irit token secara manual
python "~/.skill-agent-now/scripts/san_engine.py" verify .

# Paksa hubungkan skill dari folder luar secara manual
python "~/.skill-agent-now/scripts/san_engine.py" link-skill "D:\Folder-Skill-Lain" --cwd .

# Kunci keputusan jalan tengah antar 2 skill secara manual
python "~/.skill-agent-now/scripts/san_engine.py" resolve-conflict --cwd . --skills "skill-A vs skill-B" --decision "Aturan jalan tengah"
```
