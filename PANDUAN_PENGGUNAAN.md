# PANDUAN LENGKAP INSTALASI & PENGGUNAAN — SKILL-AGENT-NOW

Panduan ini disusun **detail, langsung ke inti, dan tidak bertele-tele** agar kamu paham 100% cara instalasi, cara pemanggilan di setiap aplikasi AI, cara menjalankan 2 mode kerja, hingga cara menggabungkannya secara aman dengan skill lain tanpa bentrok.

---

## Daftar Isi Cepat
1. [Sekali Install Global vs Per-Project: Apakah Harus Ambil dari GitHub Terus?](#1-sekali-install-global-vs-per-project-apakah-harus-ambil-dari-github-terus)
2. [Cara Install Lengkap dari Nol (Windows, macOS, Linux & AI Web)](#2-cara-install-lengkap-dari-nol-windows-macos-linux--ai-web)
3. [Apakah Harus Ketik `/skill-agent-now` atau `@skill-agent-now` Terus-Menerus?](#3-apakah-harus-ketik-skill-agent-now-atau-skill-agent-now-terus-menerus)
4. [Cara Pakai Harian dari Awal Sampai Selesai (Step-by-Step)](#4-cara-pakai-harian-dari-awal-sampai-selesai-step-by-step)
5. [Cara Menggabungkan dengan Skill Lain & Mencari Jalan Tengah Saat Bentrok](#5-cara-menggabungkan-dengan-skill-lain--mencari-jalan-tengah-saat-bentrok)
6. [Cara Update, Pindah Aplikasi AI & Cheatsheet Perintah](#6-cara-update-pindah-aplikasi-ai--cheatsheet-perintah)

---

## 1. Sekali Install Global vs Per-Project: Apakah Harus Ambil dari GitHub Terus?

**Jawaban Tegas: CUKUP SEKALI INSTALL GLOBAL (`--global`) di PC/Laptop kamu.**
Kamu **TIDAK PERLU** `git clone` atau download ulang dari GitHub setiap kali membuat project baru.

| Metode Install | Kapan Dipakai? | Perlu Ulang Saat Bikin Project Baru? |
| :--- | :--- | :--- |
| **`--global` (Rekomendasi Utama)** | Dipasang **1 kali** di laptop/PC pribadi untuk menyuntikkan skill + daftar model AI kamu ke folder global semua aplikasi AI sekaligus. | **TIDAK.** Semua project baru otomatis langsung kebagian. |
| **`--project` (Opsional)** | Dipasang ke dalam folder repo project tertentu kalau **kerja bareng tim di Git** (agar AI teman setim ikut patuh) atau memakai IDE yang hanya membaca aturan lokal folder (Kiro/Trae/Zed/Aider). | **TIDAK perlu ke GitHub lagi** — cukup panggil dari file global yang sudah ada di laptopmu. |
| **`PORTABLE_CAPSULE.md` (Khusus AI Web)** | Dipasang **1 kali** di menu *Custom Instructions / System Prompt* ChatGPT, Claude Web, Gemini Web, DeepSeek, dll. | **TIDAK.** Otomatis aktif di setiap chat baru. |

---

## 2. Cara Install Lengkap dari Nol (Windows, macOS, Linux & AI Web)

### 2.1 Cek Prasyarat (Hanya Butuh Python 3.8+ dan Git)
`SKILL-AGENT-NOW` memakai *standard library* bawaan Python (**0 `pip install`**, tidak butuh library tambahan apa pun).
Buka terminal (**PowerShell / CMD** di Windows, atau **Terminal** di macOS/Linux), cek dengan:

```bash
git --version
python --version
```
*(Catatan macOS/Linux: jika perintah `python` tidak ditemukan, gunakan `python3` di seluruh perintah di bawah. Jika belum punya Git, kamu juga bisa klik tombol **Code -> Download ZIP** di halaman GitHub, ekstrak ZIP-nya, lalu buka terminal di folder tersebut).*

---

### 2.2 Cara 1 — Install Global Sekali untuk Semua Aplikasi AI (`--global`)

Jalankan perintah berikut **satu kali saja**:

**Di Windows (PowerShell / CMD):**
```powershell
git clone https://github.com/gatramalvino02/SKILL-AGENT-NOW.git
cd SKILL-AGENT-NOW
python scripts/install_universal.py --global --doctor
```

**Di macOS / Linux (Terminal):**
```bash
git clone https://github.com/gatramalvino02/SKILL-AGENT-NOW.git
cd SKILL-AGENT-NOW
python3 scripts/install_universal.py --global --doctor
```

**Alternatif via Ekosistem `npx skills` (Node.js):**
```bash
npx skills add gatramalvino02/SKILL-AGENT-NOW -g
```

**Tanda Instalasi Berhasil:**
Terminal akan menampilkan daftar lokasi global yang tersinkronisasi (`GLOBAL INSTALL COMPLETE`) diikuti:
```text
DOCTOR: SKILL.md size = ... (~1950 tokens) -> LEAN OK
DOCTOR: Global installs present = 9 (...)
```

**Apa saja yang otomatis dipasang oleh `--global`?**
1. Pusat memori global: `~/.skill-agent-now/`
2. Standar universal AgentSkills: `~/.agents/skills/skill-agent-now/`
3. **Antigravity / Gemini CLI**: `~/.gemini/config/skills/skill-agent-now/` + blok aturan otomatis di `~/.gemini/GEMINI.md`
4. **Claude Code**: `~/.claude/skills/skill-agent-now/` + blok aturan otomatis di `~/.claude/CLAUDE.md`
5. **OpenAI Codex**: `~/.codex/skills/skill-agent-now/` + blok aturan otomatis di `~/.codex/AGENTS.md`
6. **OpenCode**: `~/.config/opencode/skills/skill-agent-now/` + blok aturan otomatis di `~/.config/opencode/AGENTS.md`
7. **Cursor**: `~/.cursor/skills/skill-agent-now/`
8. **Windsurf**: `~/.codeium/windsurf/skills/skill-agent-now/`
9. **GitHub Copilot**: `~/.copilot/skills/skill-agent-now/`
10. **Cline** (jika folder Cline ada): `~/Documents/Cline/Skills/skill-agent-now/`

> **PENTING SETELAH INSTALL:** Buka **sesi chat baru** (atau *Reload Window* pada IDE seperti Cursor/VS Code/Windsurf/Antigravity) agar aplikasi AI langsung membaca konfigurasi global yang baru dipasang.

---

### 2.3 Cara 2 — Install ke Dalam Folder Project Tertentu (`--project`) *(Opsional)*

Gunakan ini jika kamu ingin menanamkan file aturan langsung ke dalam folder project (misalnya untuk di-*push* ke Git tim, atau agar aturan `.cursor/rules`, `.windsurf/rules`, `.clinerules`, `.kiro/steering`, `.trae/rules` tercipta secara lokal di folder tersebut).

Masuk ke folder project kamu, lalu jalankan dari instalasi globalmu (tanpa perlu download dari GitHub lagi):

**Windows (PowerShell):**
```powershell
cd "D:\Project-Kamu"
python "$HOME\.skill-agent-now\scripts\install_universal.py" --project . --adapters all --init-records
```

**macOS / Linux:**
```bash
cd ~/Project-Kamu
python3 ~/.skill-agent-now/scripts/install_universal.py --project . --adapters all --init-records
```

- Jika hanya ingin memasang adapter untuk aplikasi tertentu saja (biar folder project tetap minimalis), ganti `--adapters all` dengan nama aplikasinya, contoh:
  `--adapters agents,cursor,claude,gemini`
- Installer ini **100% aman (Non-Destruktif)**: jika di project kamu sudah ada file `CLAUDE.md`, `AGENTS.md`, atau `GEMINI.md` lama, installer **tidak akan menghapus isinya**, melainkan hanya menyisipkan blok `<!-- BEGIN SKILL-AGENT-NOW -->` di bagian bawah.

---

### 2.4 Cara 3 — Install di AI Berbasis Web / Cloud (ChatGPT, Claude Web, Gemini Web, DeepSeek, Bolt, Lovable, Replit, v0)

1. Buka file **`PORTABLE_CAPSULE.md`** di repo ini.
2. Salin (*copy*) seluruh teks mulai dari `--- BEGIN SKILL-AGENT-NOW CAPSULE ---` sampai `--- END SKILL-AGENT-NOW CAPSULE ---`.
3. Tempel (*paste*) **satu kali** ke pengaturan akun AI web kamu:
   - **ChatGPT**: *Settings -> Personalization -> Custom Instructions* (atau *Project Instructions*)
   - **Claude.ai Web**: *Profile -> Personal Preferences* atau *Projects -> Set Project Instructions*
   - **Gemini Web**: *Gems -> Buat Gem baru -> Instructions* (atau *Saved Info*)
   - **Bolt.new / Lovable / Replit / v0**: Tempel di *Project Knowledge / System Rules / `AGENTS.md`*
4. Simpan. Semua chat baru otomatis patuh aturan tanpa perlu copy-paste ulang!

---

## 3. Apakah Harus Ketik `/skill-agent-now` atau `@skill-agent-now` Terus-Menerus?

### Jawaban Singkat: **TIDAK PERLU!**

Karena `install_universal.py` memasang **2 lapis sekaligus** (*Skill On-Demand* + *Always-On Steering File* seperti `GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, `.mdc`), maka **aturan `SKILL-AGENT-NOW` sudah aktif OTOMATIS di setiap prompt** tanpa kamu harus mengetik `/skill-agent-now` atau `@skill-agent-now` berulang-ulang.

Lihat tabel perilaku akurat di setiap aplikasi AI berikut:

| Aplikasi AI Agent | Apakah Otomatis Aktif Tanpa Diketik? | Cara Panggil Manual (Hanya Jika Ingin Memicu Secara Eksplisit) |
| :--- | :--- | :--- |
| **Antigravity** | **YA, Otomatis** (via `~/.gemini/GEMINI.md`, `AGENTS.md` & global skills). | Ketik biasa 1x di awal onboarding: `"Baca dan aktifkan skill-agent-now"`. |
| **Claude Code** | **YA, Otomatis** (via `~/.claude/CLAUDE.md` atau `CLAUDE.md` project). | Ketik `/skill-agent-now` **1x saja** di awal sesi (hanya jika kamu tidak memakai `CLAUDE.md`). |
| **OpenAI Codex** | **YA, Otomatis** (via `~/.codex/AGENTS.md` atau `AGENTS.md` project). | Di Codex CLI, sintaks panggil manual skill adalah `$skill-agent-now` (cukup 1x bila perlu). |
| **OpenCode** | **YA, Otomatis** (via `~/.config/opencode/AGENTS.md` atau `AGENTS.md`). | Ketik `/skill-agent-now` 1x jika hanya memakai mode skill manual. |
| **Cursor** | **YA, Otomatis** jika folder punya `AGENTS.md` / `.cursor/rules/skill-agent-now.mdc` (`alwaysApply: true`). | Jika folder baru belum dipasang `--project`, panggil `/skill-agent-now` atau `@skill-agent-now` **1x di pesan pertama** chat tersebut. |
| **Windsurf** | **YA, Otomatis** via `.windsurf/rules/skill-agent-now.md` (`trigger: always_on`) / `AGENTS.md`. | Mention `@skill-agent-now` **1x di pesan pertama** jika folder belum ada file rules lokal. |
| **Cline / Roo / Kilo** | **YA, Otomatis** via `.clinerules/`, `.roo/rules/`, `.kilocode/rules/` atau Global Skills Cline. | Tidak perlu ketik slash/mention. |
| **GitHub Copilot** | **YA, Otomatis** via `.github/copilot-instructions.md` & `~/.copilot/skills/`. | Mention `#file:AGENTS.md` 1x jika di folder kosong tanpa instruksi lokal. |
| **Kiro / Trae / Zed / Aider** | **YA, Otomatis** setelah menjalankan `--project .` di folder tersebut. | Untuk Aider manual: `/read CONVENTIONS.md` 1x. |
| **AI Web (ChatGPT, Claude, Gemini)** | **YA, Otomatis** di setiap chat baru setelah ditempel di *Custom Instructions*. | Upload `PORTABLE_CAPSULE.md` 1x di awal chat jika tidak memakai *Custom Instructions*. |

> **Intinya:** Kamu cukup bicara/ketik perintah kerjaan secara normal (misal: `"Bikinin API login JWT"` atau `"gas jalankan step by step"`). Kamu **tidak perlu** menaruh `/skill-agent-now` atau `@skill-agent-now` di setiap pesan!

---

## 4. Cara Pakai Harian dari Awal Sampai Selesai (Step-by-Step)

### Langkah 1 — Onboarding Pertama Kali (Kirim Screenshot Daftar Model AI)
Hanya dilakukan **1 kali saat pertama kali memakai skill ini** di sebuah aplikasi AI:
1. Buka chat baru di aplikasi AI kamu, lalu ketik:
   > `"Baca instruksi skill-agent-now dan mulai onboarding model"`
2. AI akan meminta **screenshot daftar model AI** (beserta pilihan *Thinking / Reasoning* seperti *Low / Medium / High* jika ada) yang tersedia di aplikasimu.
3. Kirim screenshot dropdown pilihan modelmu (atau ketik daftarnya jika chat tidak mendukung gambar).
4. AI otomatis mengelompokkan modelmu menjadi:
   - **`LIGHT`** (cepat & super hemat kuota untuk tugas ringan/boilerplate)
   - **`BALANCED`** (kerja harian fitur/UI/API)
   - **`HEAVY`** (otak arsitektur, debug sulit, & eksekusi sekali jalan)
5. Daftar ini disimpan permanen ke `.ai-records/MODELS_REGISTRY.md` dan **disinkronkan ke global `~/.skill-agent-now/MODELS_REGISTRY.md`** — sehingga saat pindah ke project baru berikutnya, AI **langsung ingat semua modelmu tanpa minta screenshot lagi!**
   *(Tips: kalau suatu hari aplikasi AI kamu rilis model baru, cukup kirim screenshot baru dan ketik `"Update MODELS_REGISTRY saya dengan model baru ini"`).*

---

### Langkah 2 — Mulai Project atau Tugas (Bebas Pakai Prompt Singkat / Minim)
Misalnya kamu memulai project baru dengan prompt sangat singkat:
> `"Gua mau bikin aplikasi web kasir cafe"`

AI tidak akan langsung mengarang ribuan baris kode yang salah arah, melainkan otomatis melakukan **3 hal singkat**:
1. **Prompt Optimizer**: Merapikan maksudmu menjadi spesifikasi tajam + solusi arsitektur terbaik.
2. **Rekomendasi Default Stack + Pilihan Singkat**:
   - Memberikan **1 Paket Stack Rekomendasi Terbaik** (kalau kamu setuju, cukup balas: `"oke pakai rekomendasi lu"`).
   - Menampilkan opsi singkat bila kamu ingin kustomisasi: *Bahasa/Runtime*, *Framework*, *Database/Storage*, *Auth/Integrasi*, dan *Target Deploy* (Vercel, Cloudflare, Railway, VPS Docker, Play Store, dll. — berlaku untuk Web, Backend, Mobile, Desktop, CLI, AI/Data, maupun Bot).
3. **Membuat File `.ai-records/BLUEPRINT.md` Otomatis**:
   Setelah konsep disepakati, AI menulis `BLUEPRINT.md` berisi:
   - Stack & arsitektur final
   - Pengembangan ide awal menjadi fitur konkret
   - Roadmap `[ ] Step 1..N` dengan label kasta model (`[LIGHT]`, `[BALANCED]`, `[HEAVY]`)
   - **Ide Tambahan Otomatis dari AI** (*Quick-Win Polish* & *Phase-2 Expansion*) sebagai peta pengembangan nyata supaya kamu tidak bingung arah project ke depannya.

---

### Langkah 3 — Pilih Salah Satu dari 2 Cabang Komando Eksekusi

#### Cabang A: Ingin Super Hemat Kuota Model Mahal (Step-by-Step)
Ketik persis kalimat ini:
> **`gas jalankan step by step`**

**Cara kerjanya:**
- AI mengerjakan **Step 1 saja**, memverifikasinya secara senyap di latar belakang (~0 token log), mencentang `[x] Step 1` di `BLUEPRINT.md`, dan mencatat ke `WORK_LOG.md`.
- Lalu AI **berhenti** dan memberi instruksi ganti model berdasarkan koleksi modelmu:
  > *"Step 1 selesai [x]. Untuk **Step 2 (Schema Database & Auth — Tier: HEAVY)**, silakan ganti model di aplikasimu ke **`<Nama Model Heavy Kamu>`** dengan **Thinking: `High`**, lalu balas `lanjut`."*
- Setelah kamu ganti model dan membalas `lanjut`, AI mengerjakan Step 2, lalu di Step 3 (misal tugas ringan `[LIGHT]`) AI menyuruhmu turun kembali ke model murah/cepat. Begitu terus sampai tamat!

#### Cabang B: Ingin Langsung Beres Semua Sekaligus Tanpa Ditanya-tanya Lagi
Ketik persis kalimat ini:
> **`jalankan sekaligus tanpa membuat kesalahan`**

**Cara kerjanya:**
- Di awal, AI mengecek `MODELS_REGISTRY.md` dan merekomendasikan **1 model terkuat + Thinking level optimal** milikmu untuk mengeksekusi keseluruhan project.
- Begitu kamu memakai model tersebut (atau membalas konfirmasi jalan), AI langsung **mengeksekusi Step 1 sampai Step terakhir sekaligus tanpa henti**, tanpa menyuruh ganti-ganti model lagi di tiap step!

---

### Langkah 4 — Verifikasi Latar Belakang ~0 Token & Laporan Akhir 4 Blok
- Saat AI menjalankan testing, build, atau linter di latar belakang lewat `san_engine.py verify .` atau `run-parallel`, seluruh proses berjalan **paralel bersamaan**. Log mentah disimpan di `.ai-records/logs/last_run.log` (**0 token masuk ke AI**), sementara AI hanya menerima **1 baris ringkas (~12 token)** bila lulus!
- Setiap selesai mengerjakan tugas, AI wajib menutup dengan **Laporan 4 Blok Singkat & Transparan**:
  1. **Ringkasan & Konsep Inti** (file apa yang diubah & konsep teknisnya secara padat agar kamu paham penuh apa yang terjadi).
  2. **Before -> After** (perbandingan kondisi sebelum vs sesudah + status verifikasi/test).
  3. **Sudah Dilakukan vs Batasan Agent** (apa yang sudah tuntas otomatis vs hal di luar jangkauan agent seperti API key dashboard produksi pihak ketiga).
  4. **Langkah Lanjutan**.

---

## 5. Cara Menggabungkan dengan Skill Lain & Mencari Jalan Tengah Saat Bentrok

`SKILL-AGENT-NOW` dirancang agar **aman digabung (di-*mix*) dengan skill agent apa pun** — baik skill bawaan aplikasi (seperti plugin UI, MCP, Gemini API, DevTools di Antigravity), skill dari repo orang lain (`vercel-labs/agent-skills`, `superpowers`, `gstack`), maupun aturan `.cursor/rules` / `CLAUDE.md` milik timmu, meskipun berada di **folder atau harddisk yang berbeda**.

### 5.1 Cara Menyinkronkan Skill Lain (Otomatis & Lintas Folder)
1. **Sinkronisasi Otomatis (Folder Standar)**:
   Saat project diinisialisasi (`san_engine.py init` atau `sync-skills`), engine otomatis memindai semua skill di `.agents/skills/`, `.claude/skills/`, `.codex/skills/`, `.opencode/skills/`, `.cursor/rules/`, `.windsurf/rules/`, `.clinerules/`, serta folder global, lalu mendaftarkannya ke **`.ai-records/LINKED_SKILLS.md`**.
2. **Menghubungkan Skill dari Folder Bebas / Luar Project**:
   Jika kamu menyimpan koleksi skill lain di folder terpisah (misalnya `D:\Koleksi-Skill\nextjs-clean-arch` atau `~/my-skills/laravel-pro`), cukup jalankan 1 perintah (atau suruh AI menjalankannya):
   ```bash
   python "~/.skill-agent-now/scripts/san_engine.py" link-skill "D:\Koleksi-Skill\nextjs-clean-arch" --cwd .
   ```
   Engine otomatis membaca skill tersebut, mendeteksi apakah ada aturan yang berpotensi tumpang-tindih, dan menuliskan panduan harmonisasinya di `.ai-records/LINKED_SKILLS.md` sehingga **semua aplikasi AI** (Antigravity, Codex, OpenCode, Claude, Cursor, Windsurf, Cline) langsung kompak membacanya!

---

### 5.2 Bagaimana Jika Aturan `SKILL-AGENT-NOW` Bentrok dengan Skill Lain? (Protokol Jalan Tengah Otomatis)

`SKILL-AGENT-NOW` memiliki fitur **Conflict Mediation (Protokol Jalan Tengah)** di `SKILL.md` (Rule 8) & `modules/08-skill-sync-and-conflict.md`. AI **dilarang bingung, error, atau mengabaikan salah satu skill secara diam-diam**, melainkan wajib mengambil jalan tengah yang aman dengan 4 aturan berikut:

| Jenis Bentrok Antar-Skill | Contoh Kasus Bentrok | Jalan Tengah Aman yang Diambil AI Otomatis |
| :--- | :--- | :--- |
| **1. Pembagian Peran Dasar** | Kamu memakai `SKILL-AGENT-NOW` + `Skill Framework Next.js / UI Design`. | **Saling Melengkapi**: Skill Next.js/UI mengatur *APA pola kode & komponen yang ditulis*, sedangkan `SKILL-AGENT-NOW` mengatur *BAGAIMANA menghemat token, cek anti-halusinasi (`PREP-V`), mencatat `.ai-records/`, dan merutekan model*. |
| **2. Bentrok Keamanan / Git** | Skill Lain menyuruh *"Auto-commit dan auto-push ke GitHub setiap selesai edit file"*, tapi aturan keamanan melarang aksi berisiko tanpa izin. | **Aturan Paling Aman Menang**: AI tetap menjaga kerapian staging/branch sesuai skill tersebut, tetapi **wajib menahan `git push` / hapus data** sampai kamu mengonfirmasi. Tidak ada risiko kode rusak ter-*push* diam-diam. |
| **3. Bentrok Gaya Jawaban (Panjang vs Singkat)** | Skill Audit/Review mewajibkan *"Tampilkan tabel temuan keamanan lengkap"*, sedangkan `SKILL-AGENT-NOW` mewajibkan *"Penjelasan super singkat"*. | **Sintesis Padat**: AI tetap menampilkan **100% poin/tabel wajib** dari skill audit tersebut di dalam format **4 Blok `Before -> After`**, namun membuang semua basa-basi dan melarang cetak ulang kode yang tidak berubah. Informasi tetap utuh, token tetap irit! |
| **4. Bentrok Urutan Kerja (Misal TDD vs Blueprint)** | Skill TDD mewajibkan *"Tulis test gagal dulu baru tulis kode (Red-Green-Refactor)"*, sedangkan `SKILL-AGENT-NOW` memakai `BLUEPRINT.md`. | **Digabung di Dalam Step**: Siklus *Red-Green-Refactor* dimasukkan ke dalam tiap step `BLUEPRINT.md`, dan eksekusi test-nya dijalankan lewat `san_engine.py verify` supaya test TDD yang dijalankan berkali-kali tetap memakan ~0 token log! |
| **5. Bentrok Teknis Keras (Deadlock Sejajar)** | Skill A mewajibkan *Tailwind + Vitest*, sedangkan Skill B di project kosong mewajibkan *CSS Modules + Jest*. | **Cek Repo -> Tanya 2 Baris -> Kunci Permanen**: Pertama AI mengecek `package.json` project (yang sudah terpasang di project selalu menang). Jika project benar-benar masih kosong, AI berhenti **1 kali saja**, menampilkan 2 baris perbandingan + rekomendasi jalan tengah, lalu menyimpan pilihanmu ke `.ai-records/LINKED_SKILLS.md` lewat `resolve-conflict` agar tidak pernah bertanya lagi. |

Kamu (atau AI) juga bisa mengunci aturan jalan tengah kapan saja lewat terminal:
```bash
python "~/.skill-agent-now/scripts/san_engine.py" resolve-conflict --cwd . --skills "tdd-skill vs skill-agent-now" --decision "Jalankan Red-Green TDD di tiap step Blueprint dengan kompresi log san_engine"
```

---

## 6. Cara Update, Pindah Aplikasi AI & Cheatsheet Perintah

### 6.1 Pindah Aplikasi AI di Tengah Pengerjaan Project (Zero Lupa Konteks!)
Misalnya pagi ini kuota **Antigravity / Claude Code** kamu habis di Step 3, lalu siang ini kamu lanjut membuka folder project yang sama memakai **Codex / OpenCode / Cursor**:
- AI baru cukup membaca **`.ai-records/HANDOFF_CAPSULE.md`** (~20 baris!) + **`BLUEPRINT.md`**.
- Dalam hitungan detik dan hampir tanpa memakan token, AI di aplikasi baru langsung tahu persis apa yang sudah selesai di Step 1–3, apa batasan sebelumnya, dan langsung melanjutkan Step 4 tanpa perlu kamu jelaskan ulang dari awal!

### 6.2 Cara Update `SKILL-AGENT-NOW` Jika Ada Pembaruan di GitHub
Buka folder hasil clone `SKILL-AGENT-NOW` kamu, lalu jalankan:
```bash
git pull
python scripts/install_universal.py --global --doctor
```
*(File daftar model `MODELS_REGISTRY.md` milikmu yang sudah tersimpan di `~/.skill-agent-now/` otomatis dipertahankan dan tidak akan terhapus).*

### 6.3 Ringkasan File di Dalam `.ai-records/` (Memori Otomatis Project)
Saat AI bekerja di sebuah project, folder `.ai-records/` otomatis dibuat untuk menyimpan:
- `MODELS_REGISTRY.md` -> Ingatan daftar model AI dari screenshot kamu (`LIGHT` / `BALANCED` / `HEAVY`).
- `BLUEPRINT.md` -> Rencana arsitektur, `Step 1..N`, & **Ide Tambahan Otomatis dari AI**.
- `ACTIVE_STATE.md` -> Status terkini project (dibatasi `<= 35` baris agar super hemat token saat dibaca).
- `WORK_LOG.md` -> Catatan riwayat kronologis lengkap semua perubahan `Before -> After` & batasan agent.
- `MISTAKES_GUARD.md` -> Daftar aturan imunisasi kesalahan agar model kecil/biasa tidak pernah mengulangi bug yang sama.
- `LINKED_SKILLS.md` -> Daftar sinkronisasi skill lain & keputusan jalan tengah bila ada aturan yang bersinggungan.
- `HANDOFF_CAPSULE.md` -> Kapsul estafet 20 baris untuk pindah-pindah aplikasi AI tanpa kehilangan konteks.
- `logs/last_run.log` -> Tempat pembuangan log mentah testing/build di disk lokal supaya tidak memakan token AI.

### 6.4 Cheatsheet Perintah CLI (`san_engine.py`)
```bash
# Cek kesehatan instalasi & ukuran token skill
python "~/.skill-agent-now/scripts/install_universal.py" --doctor

# Inisialisasi memori .ai-records/ & sinkronisasi skill lain di folder project
python "~/.skill-agent-now/scripts/san_engine.py" init --cwd .

# Jalankan verifikasi paralel hemat token (lint + compile + test sekaligus)
python "~/.skill-agent-now/scripts/san_engine.py" verify .

# Hubungkan dengan skill lain dari folder mana pun di komputer
python "~/.skill-agent-now/scripts/san_engine.py" link-skill "/path/ke/skill-lain" --cwd .

# Kunci keputusan jalan tengah jika menggabungkan 2 skill yang bertabrakan
python "~/.skill-agent-now/scripts/san_engine.py" resolve-conflict --cwd . --skills "skill-A vs skill-B" --decision "Aturan jalan tengah"

# Lihat statistik berapa banyak token yang sudah berhasil dihemat
python "~/.skill-agent-now/scripts/san_engine.py" stats --cwd .
```
