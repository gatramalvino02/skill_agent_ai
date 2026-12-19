<p align="center">
  <img src="assets/banner.png" alt="Skill Agent Banner" width="100%" />
</p>

<h1 align="center">Skill Agent (<code>skill-agent</code>)</h1>

<p align="center">
  <strong>SOP &amp; toolkit Python lintas-agent untuk coding AI yang hemat token, minim halusinasi, anti-AI slop, dan punya memori jangka panjang otomatis.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-Stdlib%20Only-10B981?style=flat-square" alt="Python Stdlib Only" />
  <img src="https://img.shields.io/badge/Kernel-%E2%89%A4%204.8%20KB-F59E0B?style=flat-square" alt="Kernel Size" />
  <img src="https://img.shields.io/badge/Adapters-6%20IDEs%20%2B%20Web%20Chat-0F172A?style=flat-square" alt="Adapters" />
  <img src="https://img.shields.io/badge/Memory-Auto%20Tracked-3B82F6?style=flat-square" alt="Auto Tracked Memory" />
</p>

---

## Kenapa Pakai Skill Agent?

Banyak prompt/rule agent justru bikin **kuota cepat habis** dan **hasil ngoding melebar** karena AI disuruh membaca terlalu banyak file dan melakukan ritual berulang. `skill-agent` membalik pendekatan itu:

- **Screenshot-First Auto Onboarding**: Saat pertama kali dipanggil dan profil model belum ada, AI cukup minta **1 screenshot** daftar model &amp; aplikasi host kamu (Antigravity, Codex, OpenCode, Cursor, Claude Code). AI otomatis mengekstrak, mengurutkan dari ringan ke berat, dan menyimpannya ke `MODEL_PROFILES.md`.
- **Kernel Tipis &amp; Anti-Overthinking (`SKILL.md` `<= 4.8 KB`)**: Aturan inti dan `config.yaml` ter-compile ringkas. Model berat / *High-Thinking* langsung mengeksekusi tanpa membuang reasoning token untuk memikirkan SOP.
- **3-Level Boot &amp; 1-Shot Verify + Auto-Track**:
  - Tanya-jawab (`L0`): `0` baca file proyek.
  - Edit kecil (`L1` / `SURGICAL`): lompat langsung ke irisan target.
  - Build fitur (`L2`): baca paralel ringkasan `.ai-memory/` dan jalankan `verify.py --tier ... --hygiene --track` dalam **1 perintah gabungan** (hemat round-trip).
- **Memori Jangka Panjang Otomatis (`.ai-memory/`)**: Setiap perubahan otomatis dicatat ke `TRACK_RECORD.md` (`file:Lstart-Lend`) dan `CURRENT_STATE.md` oleh agent di belakang layar—tanpa kamu perlu mengetik command terminal manual. Riwayat bisa dicari cepat dengan `--find-history`.
- **Isolasi Domain Ketat**:
  - **Web UI (`modules/05-web-ui.md`)**: Strict anti-AI-slop (melarang template SaaS klise, neon, dan stats palsu), animasi terarah tetap diperbolehkan, wajib WCAG 2.2 AA &amp; Core Web Vitals.
  - **Core Coding (`modules/06-core-coding.md`)**: Zero code bloat—hanya menulis kode efisien yang dibutuhkan kontrak, tanpa wrapper atau abstraksi basa-basi.

---

## Alur Kerja

```mermaid
flowchart LR
    A["Prompt User"] --> B{"Profil Model Ada?"}
    B -- "Belum" --> C["Minta 1 Screenshot Model + App"]
    C --> D["Auto-Simpan MODEL_PROFILES.md"]
    D --> E["Intent Inference / Clarity Coach"]
    B -- "Sudah" --> E
    E --> F{"Smart Gate"}
    F -- "SURGICAL (&lt;30L)" --> G["Eksekusi Langsung"]
    F -- "SEDANG / BERAT" --> H["Pre-Flight Check"]
    H -- "gas / lanjut" --> I["Jalankan 1 Tahap, Stop di Sekat"]
    H -- "jalankan sekaligus" --> J["Jalankan Semua Blueprint"]
    G --> K["1-Shot Verify + Hygiene + Auto-Track"]
    I --> K
    J --> K
    K --> L["Patch-Only Reply (Done | Verified | Next)"]
```

---

## Mulai Cepat (1 Perintah)

Jalankan sekali di root folder proyek target:

```powershell
# Windows (PowerShell)
python path/ke/skill_agent_ai/scripts/setup_skill.py .
```

```bash
# Linux / macOS
./install.sh .
```

**Opsi tambahan:**
- `--adapters all`: pasang semua 6 adapter (`AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `.cursor/rules/skill-agent.mdc`, `.windsurfrules`, `.github/copilot-instructions.md`) secara aman di dalam blok `<!-- skill-agent:start --> ... <!-- skill-agent:end -->`.
- `--install-git-hook`: pasang pre-commit hook `verify.py . --hygiene`.
- `--global-only`: sinkronkan ke `~/.agents/skills/skill-agent/` tanpa menyentuh repo aktif.

Untuk **web chat / LLM lokal** tanpa akses file proyek, copy isi [`adapters/UNIVERSAL_PROMPT.md`](adapters/UNIVERSAL_PROMPT.md) ke Custom Instructions / System Prompt.

---

## Struktur Memori &amp; Pintasan Chat

### Pintasan Chat

| Perintah | Fungsi |
| :--- | :--- |
| `/fast` | Edit cepat tanpa jeda Pre-Flight Check. |
| `/deep` | Susun `BLUEPRINT.md` + `DECISIONS.md` sebelum build besar. |
| `/scan` | Segarkan peta proyek (`.ai-memory/CODEBASE_MAP.md`). |
| `/test` | Test cepat (`--tier 1`); `/test full` untuk full test/build (`--tier 2`). |
| `/audit` | Audit keamanan (`11`), quality gate (`18`), dan `--hygiene`. |
| `/models` | Perbarui daftar model dari screenshot atau teks ke `MODEL_PROFILES.md`. |
| `/handoff` | Simpan progres sesi ke `CURRENT_STATE.md` + track perubahan via git. |

### Memori Otomatis (`.ai-memory/`)

| File | Fungsi |
| :--- | :--- |
| `CODEBASE_MAP.md` | Peta file, jumlah baris `(NL)`, dan simbol agar AI langsung lompat ke target. |
| `CURRENT_STATE.md` | Ringkasan aktif (`<= 30` baris): status, progres Blueprint, dan 3 ubahan terakhir. |
| `RULES_LOCK.md` | Daftar model aktif hasil onboarding + aturan tetap proyek. |
| `MISTAKES.md` | Aturan dari koreksi/bug lalu (maksimal 30 aturan aktif). |
| `BLUEPRINT.md` | Checklist `[ ] Step 1..N` dengan `Tier` untuk build bertahap. |
| `DECISIONS.md` | Log keputusan arsitektur/stack. |
| `TRACK_RECORD.md` | Riwayat permanen ubahan per baris (`file:Lstart-Lend`), dicari cepat via `--find-history`. |

> Panduan lengkap pemakaian harian &amp; CLI internal ada di [`docs/PANDUAN_PENGGUNAAN.md`](docs/PANDUAN_PENGGUNAAN.md).
