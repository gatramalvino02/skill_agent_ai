# Perbandingan Jujur: `skill_agent_ai` (Lama) vs `SKILL-AGENT-NOW v1.2` vs `v2.0` (Hasil Mix Terbaik)

Audit berbasis bukti langsung dari seluruh file di `skill_agent_ai-main.zip` dan `SKILL-AGENT-NOW v1.2`.

---

## 1. Tabel Perbandingan Lengkap

| Aspek / Fitur | `skill_agent_ai` (Lama) | `SKILL-AGENT-NOW v1.2` | `SKILL-AGENT-NOW v2.0` (Final Mix) |
| :--- | :--- | :--- | :--- |
| **Token Budget `SKILL.md` inti** | ~1.170 token *(sangat ramping, tapi memaksa `compile_skill.py` + `config.yaml`)* | ~1.615 token *(ringkas & langsung edit)* | **~1.900 token** *(LEAN OK, 0 langkah compile rumit)* |
| **Jumlah Modul Domain** | 19 file (`00..18` + `99`) — *terlalu pecah, rawan salah pilih* | 9 file (`00..08`) — *rapi & jelas* | **10 file (`00..08` + `99-custom-rules`)** — *padat & lengkap tanpa bloat* |
| **Cara Aktivasi Global** | Auto-boot agresif (menulis adapter diam-diam) | **ON-DEMAND** (`@skill-agent-now` / `/skill-agent-now` / `$skill-agent-now`) | **ON-DEMAND default** *(+ opsi `--always-on`)* |
| **Onboarding Project Sudah Jadi (Brownfield)** | `init_memory.py --scan` (peta file & index, belum gabung git forensics + `BLUEPRINT [x]`) | `san_engine.py onboard .` (AST/regex, route, DB, TODO, Git, cache fingerprint, anti-`.env`) | **Gabungan terbaik:** `onboard .` + **Deteksi Versi Major** (`next 15`, `react 19`, `tailwindcss 4`) |
| **Pencarian Cepat & Rotasi Memori** | **Ada** (`--find`, `--find-history`, `--prune`) | Belum ada | **Diambil & Ditingkatkan:** `find`, `find-history`, `prune` (`MISTAKES_ARCHIVE.md`) |
| **Hygiene Scanner (Secret/Debug/TODO/Empty Catch)** | **Ada** (`verify.py --hygiene` + redact `***`) | Belum ada | **Diambil:** `san_engine.py hygiene` & `verify --hygiene` (`***REDACTED***`) |
| **Surgical Diff-Budget Circuit Breaker** | **Ada** (`--diff-budget 3f/150L`) | Belum ada | **Diambil:** `san_engine.py diff-budget` & `verify --diff-budget` |
| **Cross-OS Process-Tree Timeout Kill + `CI=true`** | **Ada** (`taskkill /F /T /PID` / `killpg`) | `subprocess.run` saja (rawan child process nyangkut) | **Diambil:** `kill_process_tree` + `CI=true` + `NO_COLOR=1` |
| **1-Roundtrip Verify + Track** | **Ada** (`verify.py --tier --hygiene --track`) | Terpisah 2 command (`verify` + `record`) | **Diambil:** `verify --hygiene --diff-budget --track` (**1 command!**) |
| **Parallel & Detached Background Runner + Token Stats** | Sekuensial saja (`run_tier` loop) | **Ada** (`run-parallel`, `run-bg`, `bg-status`, `stats`) | **Dipertahankan & Ditingkatkan** (atomic writes + process-tree kill!) |
| **Dual Execution Branch** | `"jalankan sekaligus"` hanya bypass tanpa rekomendasi 1 model upfront | **Ada penuh:** `"gas jalankan step by step"` vs `"jalankan sekaligus tanpa membuat kesalahan"` | **Dipertahankan penuh** |
| **Format Laporan Akhir** | `ultra` (`Done \| Verified \| Next`) — *menghilangkan penjelasan konsep & `Before -> After`!* | **4 Blok Transparan** (*Konsep, Before->After, Batasan Agent, Next*) | **4 Blok Transparan** *(tetap ringkas + 6-Point Quality Gate)* |
| **Anti-Slop Web UI + WCAG + CWV + Mobile `375px`** | **Sangat kuat** (`05` 14-point audit + `07` mobile check + copy bans ID/EN) | Standar dasar | **Diambil penuh** ke `modules/01-web-frontend-ui.md` |
| **Backend `O(n²)`, Atomic Write, Zero-Bloat** | **Kuat** (`06-core-coding.md`) | Standar dasar | **Diambil penuh** ke `modules/02-backend-api-data.md` + `atomic_write_text` |
| **Anti-Cheat Test Gate, Untrusted Data Immunity, Sub-Agent Lock** | **Ada** | Belum eksplisit | **Diambil penuh** ke `SKILL.md` & `modules/00` / `06` |
| **Heavy-Model Zero-Overthinking** | **Ada** | Belum eksplisit | **Diambil penuh** ke `modules/00-cognitive-upgrade.md` |
| **Safe Multi-Skill Conflict Mediation (Jalan Tengah)** | Belum ada | **Ada** (`modules/08` + detektor bentrok + `resolve-conflict`) | **Dipertahankan penuh** |
| **AI Web / HP Capsule & Installer 1-Baris** | `UNIVERSAL_PROMPT.md` + `install.ps1`/`install.sh` | `PORTABLE_CAPSULE.md` kuat, belum ada `install.ps1`/`install.sh` | **Keduanya hadir:** `PORTABLE_CAPSULE.md` + `install.ps1` + `install.sh` + `install_universal.py` |
| **Slot Aturan Pribadi User (`99-custom-rules.md`)** | **Ada** | Belum ada | **Diambil:** `modules/99-custom-rules.md` |

---

## 2. Ringkasan Eksekusi: Apa yang Diambil vs Apa yang Dibuang

### Diambil dari `skill_agent_ai` (Yang Bikin Jauh Lebih Kuat)
1. **Keamanan & Anti-Kecerobohan:** `--hygiene` (secret redaction `***REDACTED***`, debug print, `TODO`, placeholder, empty `catch`), `--diff-budget` (`3f/150L`), Untrusted Data Immunity, Anti-Cheat Test Gate, dan **3-Strike Circuit Breaker + Rollback**.
2. **Stabilitas Engine:** Cross-OS `kill_process_tree`, `CI=true`/`NO_COLOR=1`, `atomic_write_text` (anti-korup), **1-Roundtrip `verify --hygiene --track`**, dan **Deteksi Versi Major Dependency** (`next 15`, `react 19`, `tailwindcss 4`, dll.).
3. **Penghematan Token Ekstra:** `find`, `find-history`, `prune` (`MISTAKES_ARCHIVE.md`), 10-word Mental Dry-Run, 3-Pass Grounding, Heavy-Model Zero-Overthinking, dan Sub-Agent Exclusive Write Lock.
4. **Kualitas Output Spesialis:** Anti-Slop Web UI + 4 Design Lanes + 14-point audit + mobile `375px` check (`01`), `O(n²)`/streaming/zero-bloat (`02`), Copywriting Bans ID/EN + Compute-Never-Eyeball + Automation/MCP (`07`), 6-Point Quality Gate (`06`), slot `99-custom-rules.md`, dan `install.ps1` / `install.sh`.

### Dibuang dari `skill_agent_ai` (Yang Bikin Ribet / Tidak Optimal)
1. **`compile_skill.py` + `config.yaml` wajib** — bikin repot kalau mau update/sinkronisasi.
2. **Pemecahan 19 file modul** — terlalu kecil-kecil & rawan agent salah pilih modul.
3. **Auto-boot agresif** yang menimpa adapter tanpa diminta user.
4. **Laporan `ultra` ekstrem (`Done | Verified | Next`)** yang memotong penjelasan konsep, `Before -> After`, dan transparansi batasan agent.
5. **Pengulangan logika verifikasi sekuensial** tanpa runner paralel/detached `run-bg` & telemetri `stats`.

### Dibuang / Diperbaiki dari `SKILL-AGENT-NOW v1.2`
1. `subprocess.run` tanpa process-tree kill di Windows/POSIX → diganti `kill_process_tree`.
2. `verify` & `record` terpisah 2 giliran → disatukan jadi 1-roundtrip `verify --hygiene --track`.
3. Tidak adanya cek secret/debug/placeholder otomatis & diff-budget → ditambah `hygiene` & `diff-budget`.
4. Tidak adanya pencarian cepat index memori & rotasi `MISTAKES_GUARD.md` → ditambah `find`, `find-history`, & `prune`.
