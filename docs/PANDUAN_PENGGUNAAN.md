# Panduan Simpel Skill Agent (`skill-agent`)

Panduan ringkas cara pasang, alur kerja harian, dan perintah yang paling sering dipakai.

---

## 1. Pasang Sekali di Proyek (30 Detik)

Buka terminal di root folder proyek target, lalu jalankan:

```powershell
# Windows (PowerShell) — pasang memori proyek + deteksi adapter otomatis
python path/ke/skill_agent_ai/scripts/setup_skill.py .

# Opsional: pasang semua 6 adapter AI + git hook cek hygiene sebelum commit
python path/ke/skill_agent_ai/scripts/setup_skill.py . --adapters all --install-git-hook
```

```bash
# Linux / macOS
./install.sh . --adapters all --install-git-hook
```

**Kalau mau update dari sumber baru:**
- Jalankan ulang `setup_skill.py` (atau tambah `--global-only` untuk update global `~/.agents/skills/skill-agent/`).
- Aturan pribadimu di `modules/99-custom-rules.md`, setting di `config.yaml`, daftar model di `MODEL_PROFILES.md`, dan catatan di luar tag `<!-- skill-agent:start --> ... <!-- skill-agent:end -->` otomatis aman.

Untuk web chat / model lokal tanpa workspace tools, copy isi [`adapters/UNIVERSAL_PROMPT.md`](../adapters/UNIVERSAL_PROMPT.md) ke Custom Instructions.

---

## 2. Alur Kerja Harian di Chat (Nggak Ribet)

Saat kamu ngasih tugas ke AI:
1. **Baru pertama kali dipanggil?** -> AI otomatis menyiapkan `.ai-memory/` di belakang layar dan cukup minta **1 screenshot** daftar model + aplikasi host kamu (Antigravity, Codex, OpenCode, Cursor, Claude Code). Model otomatis diurutkan dan disimpan ke `MODEL_PROFILES.md`.
2. **Prompt masih berantakan/kabur?** -> AI menyaring noise, menebak maksud terjelas, dan hanya berhenti (`<= 4` baris) kalau memang masih ambigu.
3. **Pre-Flight Check (`lanjut` vs `jalankan sekaligus`)**:
   - Edit kecil `<30` baris (`RINGAN`) langsung jalan tanpa jeda.
   - Tugas `SEDANG`/`BERAT` tampilkan **Pre-Flight Check** singkat:
     - Balas **`gas`** / **`lanjut`** -> jalankan **1 tahap/sekat** saja lalu berhenti.
     - Balas **`jalankan sekaligus`** -> jalankan **semua step Blueprint sampai tuntas** tanpa berhenti lagi.
4. **Selesai ngoding** -> AI otomatis menjalankan `verify.py . --tier ... --hygiene --track` dalam **1 perintah** sehingga `TRACK_RECORD.md` dan `CURRENT_STATE.md` terupdate otomatis tanpa kamu perlu buka terminal.

### Mengatur Daftar Model (`/models`)
Ketik `/models` di chat atau simpan lewat terminal:
```bash
python .agents/skills/skill-agent/scripts/init_memory.py . --save-profile --light "Flash (Off)" --balanced "Sonnet (Low)" --heavy "Opus (High)" --all-models "Flash, Sonnet, Opus"
```

---

## 3. Memori Proyek (`.ai-memory/`)

| File | Fungsi Singkat |
| :--- | :--- |
| `CODEBASE_MAP.md` | Peta file + jumlah baris `(NL)` + nama fungsi/simbol (AI lompat langsung tanpa baca penuh). |
| `CURRENT_STATE.md` | Ringkasan aktif (`<= 30` baris): status, progres Blueprint, pendekatan gagal, 3 ubahan terakhir. |
| `RULES_LOCK.md` | Daftar model aktif & aturan tetap proyek. |
| `MISTAKES.md` | Catatan aturan dari bug/koreksi lalu (maksimal 30 aturan aktif). |
| `BLUEPRINT.md` | Checklist langkah `[ ] Step 1..N` sebelum membangun fitur besar. |
| `DECISIONS.md` | Catatan keputusan arsitektur/stack agar tidak dibahas ulang. |
| `TRACK_RECORD.md` | Riwayat permanen ubahan per baris (`file:Lstart-Lend`). Tidak dibaca saat boot rutin. |

---

## 4. Referensi Cepat CLI (Saat Dibutuhkan)

```bash
# Compile ulang setelah ubah config.yaml atau modules/99-custom-rules.md
python .agents/skills/skill-agent/scripts/compile_skill.py
python .agents/skills/skill-agent/scripts/compile_skill.py --check

# Scan ulang struktur proyek / cari simbol / cari riwayat perubahan (0 token AI)
python .agents/skills/skill-agent/scripts/init_memory.py . --scan --refresh-map
python .agents/skills/skill-agent/scripts/init_memory.py . --find auth
python .agents/skills/skill-agent/scripts/init_memory.py . --find-history auth

# Gabungan verify + hygiene + auto-track dalam 1 perintah
python .agents/skills/skill-agent/scripts/verify.py . --tier 1 --hygiene --track --change "Ringkasan ubahan" --reason "Alasan"

# Catat ubahan dari git, rapikan state, arsipkan blueprint, atau bikin paket konteks web chat
python .agents/skills/skill-agent/scripts/init_memory.py . --from-git --change "Ringkasan ubahan" --reason "Alasan" --verify "PASS"
python .agents/skills/skill-agent/scripts/init_memory.py . --prune
python .agents/skills/skill-agent/scripts/init_memory.py . --archive-blueprint
python .agents/skills/skill-agent/scripts/init_memory.py . --pack src/app.py

# Jalankan test / audit kebersihan kode / cek batas edit kecil
python .agents/skills/skill-agent/scripts/verify.py . --tier 0
python .agents/skills/skill-agent/scripts/verify.py . --tier 1 --target tests/test_auth.py
python .agents/skills/skill-agent/scripts/verify.py . --tier 2
python .agents/skills/skill-agent/scripts/verify.py . --hygiene
python .agents/skills/skill-agent/scripts/verify.py . --diff-budget --max-files 3 --max-lines 150
```
