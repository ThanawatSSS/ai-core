# AI Core (`~/.ai-core`)

ศูนย์กลาง **Global Rules + Lazy-Loaded Core Skills + Project Templates** สำหรับซิงก์มาตรฐานการทำงานของ AI Coding / Creative Agents ข้ามหลายเครื่อง (Windows 10/11 — ไม่ต้องใช้สิทธิ์ Admin)

รองรับการผูกอัตโนมัติกับ **Claude Code, Google Antigravity, Gemini CLI, OpenCode, Aetox** และ **`~/.agents/skills`** จากแหล่งข้อมูลเดียว (Single Source of Truth)

---

## โครงสร้างไฟล์ใน Repo

```text
~/.ai-core/
├── GLOBAL_RULES.md                 # กฎกลาง (Rules 0–8: Scope Gate, Disk=Truth, Read-Before-Edit, 2-Strike, Worker & Adviser, Living State, Code Map, วัดผล, สร้างเครื่องมือครั้งเดียว)
├── sync-links.ps1                  # สคริปต์ติดตั้ง & ซ่อม HardLinks / Junctions / Pointers แบบ Idempotent (รันซ้ำได้ปลอดภัย)
├── templates/
│   ├── AGENTS.md                   # เทมเพลตกฎระดับโปรเจกต์ (รองรับทั้ง Software, Video/Motion Graphics, 3D)
│   ├── PROJECT_STATE.md            # เทมเพลต Living State (<=150 บรรทัด, Whitelist/Blacklist, Single-Writer)
│   ├── TRIED.md                    # สิ่งที่ลองแล้วเวิร์ค/ไม่เวิร์ค บรรทัดละเรื่อง (<=100 บรรทัด) กันลองซ้ำ
│   ├── LOOP.md                     # งานยาวหรืองานปรับปรุง: เป้า ตัววัด เพดาน งบ จุดหยุด
│   └── CODE_MAP.md                 # เทมเพลตแผนผังโค้ด (docs/map/) สำหรับโปรเจกต์ขนาดใหญ่
├── agents/advisor.md               # ที่ปรึกษาแบบอ่านอย่างเดียว (sub-agent `advisor` ใน Claude Code)
├── hooks/                          # ระบบบอกเอง ไม่ต้องรอให้ AI จำกฎ: สถานะโปรเจกต์ตอนเริ่ม และขนาดแชตเมื่อยาวเกิน 300k
├── tools/                          # เครื่องมือที่สร้างครั้งเดียวแล้วเรียกใช้ (สารบัญใน tools/README.md) usage_report.py (วัด usage), headless.py (เรียก worker ของแอปอื่น), hunt.py (ตั้งวงล่าบั๊ก)
├── tests/                          # เทสต์ของ hooks กับ tools
├── results/                        # ผลทดสอบส่วนตัวของเจ้าของ repo เท่านั้น (คนเดียว เครื่องเดียว)
└── skills/
    ├── measured-loop/SKILL.md      # วงจรวัดผล: แก้ทีละอย่าง วัด เก็บหรือย้อน หยุดเมื่อถึงเป้า เพดาน หรืองบ
    ├── bug-hunt/SKILL.md           # ล่าบั๊กด้วยโมเดลเล็กหลายตัว: จุดเริ่มต่างกัน บอร์ดเดียวกัน ตรวจซ้ำให้กัน ข้อขัดแย้งส่งโมเดลใหญ่
    ├── frontend-craft/SKILL.md     # วางแผน สร้าง และพิสูจน์หน้าจอ เป็นหลักตัดสินใจ ไม่กำหนดหน้าตา
    ├── deep-scout/SKILL.md         # สำรวจโค้ด/imports/callers/git log แบบ Read-Only (Brownfield & Read-Before-Edit)
    ├── state-handoff/SKILL.md      # ซิงก์ .context/PROJECT_STATE.md และทำ Clean Session Break เมื่อถึงเวลาเหมาะ
    ├── subagent-orchestrator/SKILL.md # Mode 2: คุม Sub-Agent ภายใน (Single-Writer + รายงานกลับ <=20 บรรทัด)
    └── cross-agent-delegate/SKILL.md  # Mode 1: สร้าง Worker Prompt และรับ [HANDOFF REPORT] ข้ามเครื่องมือ AI
```

---

## วิธีติดตั้งบน PC เครื่องใหม่ (Quick Setup)

เปิด **PowerShell** (หน้าต่างปกติ **ไม่ต้อง** Run as Administrator) แล้วรัน 2 คำสั่งนี้:

```powershell
git clone https://github.com/ThanawatSSS/ai-core.git "$env:USERPROFILE\.ai-core"
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.ai-core\sync-links.ps1"
```

> **กรณีมีโฟลเดอร์ `~/.ai-core` อยู่ก่อนแล้วบนเครื่องนั้น:**
> ```powershell
> Move-Item "$env:USERPROFILE\.ai-core" "$env:USERPROFILE\.ai-core.bak"
> git clone https://github.com/ThanawatSSS/ai-core.git "$env:USERPROFILE\.ai-core"
> powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.ai-core\sync-links.ps1"
> ```

### สิ่งที่ `sync-links.ps1` จัดการให้อัตโนมัติ (แบบไม่ทับ Config เดิม)
1. **Antigravity:** สร้าง native plugin `~/.gemini/config/plugins/ai-core/` พร้อม NTFS HardLink `rules/AGENTS.md` → `GLOBAL_RULES.md` และผูก `~/.gemini/config/skills.json` เข้ากับ `~/.ai-core/skills`
2. **Gemini CLI:** สร้าง HardLink `~/.gemini/GLOBAL_RULES.md` และเติม `@./GLOBAL_RULES.md` ลงบนสุดของ `~/.gemini/GEMINI.md` (สำรองไฟล์เดิมเป็น `.bak` หากมีการแก้)
3. **Claude Code:** เติม `@~/.ai-core/GLOBAL_RULES.md` ลงบนสุดของ `~/.claude/CLAUDE.md` และสร้าง Directory Junctions ของ 7 core skills ใน `~/.claude/skills/` พร้อม HardLink `~/.claude/agents/advisor.md`
4. **OpenCode:** เพิ่ม path ของ `GLOBAL_RULES.md` เข้า `instructions` ใน `~/.config/opencode/opencode.json` (โดยไม่ลบทับ MCP servers เดิม) และสร้าง Junctions ใน `~/.config/opencode/skills/`
5. **Shared `.agents` & Aetox:** สร้าง Junctions ของ 7 core skills ใน `~/.agents/skills/` และ `~/.aetox/skills/` (และผูกกฎ Handoff เข้า `%APPDATA%\aetox\subagents\general.md` หากติดตั้ง Aetox ไว้)
6. **Start Hooks (ต้องมี Python 3):** เติม `core_state.py` เข้า `~/.claude/settings.json` (SessionStart, UserPromptSubmit) และ plugin `ai-core` ของ Antigravity (SessionStart) โดยไม่แตะ hook เดิม สำรองไฟล์เดิมเป็น `.before-ai-core.bak`
7. **Git Auto-Sync Hook:** ติดตั้ง `post-merge` และ `post-rewrite` hook ใน `.git/hooks/` เพื่อให้เวลา `git pull` แล้วไฟล์ `GLOBAL_RULES.md` เปลี่ยนแปลง ระบบจะซ่อม NTFS HardLinks ให้เองอัตโนมัติ

---

## วิธีอัปเดตกฎหรือสกิลข้ามเครื่อง (Pull / Push)

### ดึงอัปเดตล่าสุดลงเครื่อง (`git pull`)
```powershell
cd "$env:USERPROFILE\.ai-core"
git pull
```
*(Git hook ที่ติดตั้งไว้จะรัน `sync-links.ps1` ซ่อม HardLinks/Junctions ให้อัตโนมัติทันทีหลัง pull หรือจะรัน `.\sync-links.ps1` ซ้ำเองเพื่อเช็กสถานะ `[OK]` ก็ได้)*

### แก้ไขกฎบนเครื่องใดเครื่องหนึ่งแล้วส่งขึ้น GitHub (`git push`)
แก้ไขที่ไฟล์ `~/.ai-core/GLOBAL_RULES.md` หรือใน `~/.ai-core/skills/` จุดเดียว แล้วรัน:
```powershell
cd "$env:USERPROFILE\.ai-core"
powershell -ExecutionPolicy Bypass -File .\sync-links.ps1
git add -A
git commit -m "Update global rules / skills"
git push
```

---

## สรุปวิธีใช้งานจริง (Daily Workflow Cheat Sheet)

### 1. พฤติกรรมอัตโนมัติตามลักษณะงาน (Rule 0)
- **Case 0 — No Folder / งานจุกจิก / ถาม-ตอบ / สคริปต์สั้น / แก้ 1 ไฟล์:** สั่งงานตามปกติได้เลย Agent จะ **ไม่สร้าง** `AGENTS.md` หรือ `.context/PROJECT_STATE.md` ให้รกโฟลเดอร์
- **Case A — Greenfield (เริ่มโปรเจกต์ใหม่จาก 0 ทั้งโค้ด / Video / 3D):** เปิดโฟลเดอร์โปรเจกต์แล้วสั่งงาน Agent จะวาง `./AGENTS.md` และ `./.context/PROJECT_STATE.md` จาก `templates/` ให้เอง
- **Case B — Brownfield (โปรเจกต์เก่าที่ยังไม่มีระบบ):** เปิดโฟลเดอร์แล้วสั่งงาน Agent จะสำรวจโครงสร้างแบบ Read-Only, สร้าง `AGENTS.md` + `.context/PROJECT_STATE.md`, ซ่อน `.context/` ใน `.git/info/exclude`, สรุป 5 บรรทัด แล้วจึงเริ่มแก้โค้ด
- *(สำหรับเครื่องมือที่ไม่มี global config เช่น `dsh` / `Freebuff`: ในงานใหม่ให้สั่งนำ 1 บรรทัดว่า `Read ~/.ai-core/GLOBAL_RULES.md first.`)*

### 2. วัดผลและคุม Usage

- **ดูว่าโทเคนไปไหน:** `python ~/.ai-core/tools/usage_report.py --days 7` (อ่านเฉพาะตัวเลขจาก log บนเครื่อง ราคาเป็นราคา API ไว้เทียบกัน ไม่ใช่บิล)
- **ตัวอย่างผลที่วัดได้:** [`results/`](results/README.md) เป็นผลทดสอบส่วนตัวของเจ้าของ repo คนเดียว เครื่องเดียว
- **สั่งงานแบบวัดผล:**
  ```text
  ใช้ measured-loop ปรับ [อะไร] ให้ได้ [ตัวเลขเป้า] งบไม่เกิน [รอบ / ชั่วโมง / เหรียญ]
  ```
- **ถามที่ปรึกษา:** `ให้ advisor ดูแผนนี้ก่อนลงมือ`
- **ล่าบั๊ก:** `ใช้ bug-hunt กับ [อะไร] ใช้ [กี่] ตัว`

### 3. ประโยคสั่งงานตามโหมด (Modes 1–3)

- **เปิดแชตใหม่เมื่องานมีขั้นตอนชัดแล้ว งานวน หรือบริบทเก่าทำให้พลาด (Clean Break):**
  ```text
  Sync .context/PROJECT_STATE.md แล้วทำ Clean Break ให้หน่อย
  ```
- **เริ่มแชตใหม่ในโปรเจกต์เดิมโดยไม่ต้องเล่าบริบทซ้ำ (1-Line Resume):**
  ```text
  Read AGENTS.md and .context/PROJECT_STATE.md, then continue from Section 5 (Next Exact Step).
  ```
- **Mode 2 — สั่งแตก Sub-Agent ภายในเพื่อกัน Main Chat บวม:**
  ```text
  ใช้ subagent-orchestrator แยก sub-agent ไป [สำรวจ / แก้บั๊ก / รันเทสต์ส่วน X] แล้วส่งกลับมาแค่ [HANDOFF REPORT]
  ```
- **Mode 1 — สั่งข้ามเครื่องมือ (เช่น Claude เป็น Main โยนงานให้ Antigravity / OpenCode):**
  ```text
  ใช้ cross-agent-delegate เขียน Worker Prompt ให้ [ชื่อเครื่องมือ] ทำเรื่อง [...]
  ```
