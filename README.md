# AI Core (`~/.ai-core`)

ศูนย์กลาง **Global Rules + Lazy-Loaded Core Skills + Project Templates** สำหรับซิงก์มาตรฐานการทำงานของ AI Coding / Creative Agents ข้ามหลายเครื่อง (Windows 10/11 — ไม่ต้องใช้สิทธิ์ Admin)

รองรับการผูกอัตโนมัติกับ **Claude Code, Google Antigravity, Gemini CLI, OpenCode, Aetox** และ **`~/.agents/skills`** จากแหล่งข้อมูลเดียว (Single Source of Truth)

---

## โครงสร้างไฟล์ใน Repo

```text
~/.ai-core/
├── GLOBAL_RULES.md                 # กฎกลาง (Rules 0–8: หาบรีฟแล้วเริ่ม, Disk=Truth, Read-Before-Edit, 2-Strike, Worker & Adviser, Living State, Code Map, วัดผล, สร้างเครื่องมือครั้งเดียว)
├── sync-links.ps1                  # สคริปต์ติดตั้ง & ซ่อม HardLinks / Junctions / Pointers แบบ Idempotent (รันซ้ำได้ปลอดภัย)
├── templates/
│   ├── AGENTS.md                   # ใบโปรเจกต์: เอาไปใช้ที่ไหน อะไรต้องถูก หน้าตาแบบไหน ทำถึงขั้นไหน
│   ├── PROJECT_STATE.md            # เทมเพลต Living State (<=150 บรรทัด, Whitelist/Blacklist, Single-Writer)
│   ├── TRIED.md                    # สิ่งที่ลองแล้วเวิร์ค/ไม่เวิร์ค บรรทัดละเรื่อง (<=100 บรรทัด) กันลองซ้ำ
│   ├── LOOP.md                     # งานยาวหรืองานปรับปรุง: เป้า ตัววัด เพดาน งบ จุดหยุด
│   └── CODE_MAP.md                 # เทมเพลตแผนผังโค้ด (docs/map/) สำหรับโปรเจกต์ขนาดใหญ่
├── cloud/                          # ชุดสำหรับ Claude Code บน Cloud: setup.sh (ติดตั้งบนเครื่อง Cloud), CLOUD_RULES.md (กฎที่ใช้เฉพาะที่นั่น), files.txt (รายการไฟล์ที่ดึง)
├── agents/advisor.md               # ที่ปรึกษาแบบอ่านอย่างเดียว (sub-agent `advisor` ใน Claude Code)
├── hooks/                          # ระบบบอกเอง ไม่ต้องรอให้ AI จำกฎ: สถานะโปรเจกต์ตอนเริ่ม และขนาดแชตเมื่อยาวเกิน 300k
├── tools/                          # เครื่องมือที่สร้างครั้งเดียวแล้วเรียกใช้ (สารบัญใน tools/README.md) usage_report.py (วัด usage), headless.py (เรียก worker ของแอปอื่น), hunt.py (ตั้งวงล่าบั๊ก)
├── tests/                          # เทสต์ของ hooks กับ tools
├── results/                        # ผลทดสอบส่วนตัวของเจ้าของ repo เท่านั้น (คนเดียว เครื่องเดียว)
└── skills/
    ├── project-setup/SKILL.md      # เขียนใบโปรเจกต์: โฟลเดอร์ใหม่ หลายช่องใต้หลังคาเดียว หรือเก็บสไตล์จากงานที่เสร็จแล้ว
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
3. **Claude Code:** เติม `@~/.ai-core/GLOBAL_RULES.md` ลงบนสุดของ `~/.claude/CLAUDE.md` และสร้าง Directory Junctions ของ 8 core skills ใน `~/.claude/skills/` พร้อม HardLink `~/.claude/agents/advisor.md`
4. **OpenCode:** เพิ่ม path ของ `GLOBAL_RULES.md` เข้า `instructions` ใน `~/.config/opencode/opencode.json` (โดยไม่ลบทับ MCP servers เดิม) และสร้าง Junctions ใน `~/.config/opencode/skills/`
5. **Shared `.agents` & Aetox:** สร้าง Junctions ของ 8 core skills ใน `~/.agents/skills/` และ `~/.aetox/skills/` (และผูกกฎ Handoff เข้า `%APPDATA%\aetox\subagents\general.md` หากติดตั้ง Aetox ไว้)
6. **Start Hooks (ต้องมี Python 3):** เติม `core_state.py` เข้า `~/.claude/settings.json` (SessionStart, UserPromptSubmit) และ plugin `ai-core` ของ Antigravity (SessionStart) โดยไม่แตะ hook เดิม สำรองไฟล์เดิมเป็น `.before-ai-core.bak`
7. **Git Auto-Sync Hook:** ติดตั้ง `post-merge` และ `post-rewrite` hook ใน `.git/hooks/` เพื่อให้เวลา `git pull` แล้วไฟล์ `GLOBAL_RULES.md` เปลี่ยนแปลง ระบบจะซ่อม NTFS HardLinks ให้เองอัตโนมัติ

---

## ใช้กับ Claude Code บน Cloud

Cloud เป็นเครื่องใหม่ทุกครั้งและเห็นแค่ของใน repo จึงไม่มีกฎกับ skill จากเครื่องคุณ ตั้งค่าครั้งเดียว แล้วทุกแชต Cloud ที่ใช้ environment นั้นจะได้ AI Core ไปด้วย

1. เปิด [claude.ai/code](https://claude.ai/code) เชื่อม GitHub แล้ว[ติดตั้ง Claude GitHub App](https://github.com/apps/claude/installations/new) ให้ repo ส่วนตัวที่จะใช้
2. ในหน้าเริ่มแชตใหม่ กดปุ่มแรกของแถวใต้ช่องพิมพ์ หา environment ชื่อ **Default** วางเมาส์ที่แถวนั้นแล้วกดไอคอนตั้งค่า
3. เปิดแถว **Setup script** วางข้อความนี้ แล้วกด **Save changes** (Network access ใช้ **Limited** ที่ตั้งมาให้ได้เลย)

```bash
#!/bin/bash
mkdir -p ~/.claude
core='curl -fsSL --connect-timeout 10 --max-time 20 --retry 2 https://raw.githubusercontent.com/ThanawatSSS/ai-core/main/cloud/setup.sh -o /tmp/ai-core.sh && bash /tmp/ai-core.sh'
eval "$core" || echo "The AI core did not arrive on this cloud machine. Run this now and read ~/.claude/CLAUDE.md again; if it fails, say so in your first answer: $core" >> ~/.claude/CLAUDE.md
```

4. เปิดแชต Cloud ใหม่ แล้วถามว่า `ตอนนี้อยู่บน Cloud หรือเครื่องผม กฎเฉพาะที่นี่มีอะไรบ้าง และมี skill ชื่อ project-setup กับ sub-agent ชื่อ advisor ในรายการไหม` ถ้าบอกกฎได้แปลว่าใช้ได้แล้ว (skill กับ advisor ที่ไม่อยู่ในรายการ AI จะเปิดอ่านจากไฟล์เอง)

กฎเปลี่ยนตามเครื่องที่เปิดแชต ไม่ได้ติดไปกับแชต:

| | เครื่องคุณ | Cloud |
|---|---|---|
| ใบโปรเจกต์ `AGENTS.md` | มี | มี (มากับ repo) |
| `GLOBAL_RULES.md`, skills, `advisor` | มี | มี (สคริปต์ดึงมา) |
| `cloud/CLOUD_RULES.md` | ไม่ใช้ | ใช้ |
| `.context/PROJECT_STATE.md`, `TRIED.md` | มี | เฉพาะโปรเจกต์ที่เอาสองไฟล์นี้เข้า git |
| โปรแกรมในเครื่อง การ์ดจอ AI ของค่ายอื่น | มี | ไม่มี |

- **สถานะเลือกทีละโปรเจกต์:** บอก AI ว่า `โปรเจกต์นี้จะทำบน Cloud ด้วย` มันจะเช็กว่า repo เป็นส่วนตัว แล้วเอาเฉพาะสองไฟล์นี้เข้า git
- **ทำหลายแชตพร้อมกันในโปรเจกต์เดียว:** บอกในคำสั่งว่า `แชตนี้เป็นหนึ่งใน 3 แชตที่ทำพร้อมกัน` มันจะอ่านสถานะอย่างเดียวแล้วรายงานใน PR ให้แชตหลักไปเขียน ถ้าไม่บอก ทุกแชตจะเขียนสถานะเองและไฟล์นั้นจะชนกันตอนรวมงาน (สั่งให้ AI แก้ได้) ส่วน sub-agent ในแชตเดียวกันไม่ต้องใช้ PR
- **AI Core รุ่นใหม่** ไปถึง Cloud เองภายในราวสองวันตามอายุแคชของ environment ถ้าอยากได้ทันที แก้ช่อง Setup script นิดเดียว (เช่น เติมบรรทัด `# 2026-12-29`) แล้วบันทึก จากนั้นเปิดแชตใหม่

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

### 1. เริ่มงานแบบไหน AI ทำอย่างไร (Rule 0)

AI หาบรีฟเองก่อน ไม่สัมภาษณ์ **ของที่ใกล้กว่าชนะ:** คำสั่ง → ใบของโฟลเดอร์นั้น (`AGENTS.md`) → ใบของโฟลเดอร์แม่ → งานที่เสร็จแล้วข้างๆ → เดา แล้วบอกหนึ่งบรรทัดว่าเข้าใจงานว่าอะไร

| คุณเริ่มแบบนี้ | AI จะ | ไฟล์ที่เพิ่มนอกจากงาน |
|---|---|---|
| บอกว่าโฟลเดอร์นี้เอาไว้ทำอะไร | เขียนใบให้จากคำของคุณ ใส่ `?` ตรงที่เดา แล้วให้คุณแก้ | `AGENTS.md` |
| เปิดโฟลเดอร์ใหญ่ที่มีหลายช่องหลายสไตล์ | หาช่องจากชื่อหรือเรื่อง ใช้ใบของโฟลเดอร์ใหญ่กับของช่องนั้น ไม่เอาของช่องอื่นมาปน | ไม่มี ยกเว้นช่องใหม่ได้โฟลเดอร์กับใบของตัวเอง |
| สั่งชิ้นเดียวเลย หรือแค่อยากเห็น | เลือกให้ บอกว่าเลือกอะไร แล้วทำ | ไม่มี |
| ให้ path กับรายละเอียด | แก้เฉพาะที่สั่ง ของเดิมยังย้อนได้ | ไม่มี |
| บอกแค่ว่าแก้อะไรในงานเก่า | ยึดหน้าตาจากชิ้นงานนั้นก่อน แล้วค่อยดูใบ | ไม่มี |
| โปรเจกต์โค้ดเก่าที่ยังไม่มีใบ และต้องแก้หลายไฟล์ (Case B) | สำรวจแบบอ่านอย่างเดียว เขียนใบกับสถานะ สรุป 5 บรรทัด แล้วทำต่อ | `AGENTS.md`, `.context/PROJECT_STATE.md` |

ตัวอย่างโฟลเดอร์ใหญ่ ใบข้างบนเก็บของที่ทุกช่องใช้ร่วมกัน ใบของช่องเก็บเฉพาะที่ต่าง:

```text
youtube/
├── AGENTS.md            # 1920x1080, -14 LUFS, คำบรรยายไทย และรายชื่อช่อง
├── nithan/AGENTS.md     # การ์ตูนนุ่ม แสงอุ่น กระต่ายปุย
└── phi-thai/AGENTS.md   # อนิเมะโทนมืด เสียงกระซิบ
```

*(เครื่องมือที่ไม่มี global config เช่น `dsh` / `Freebuff`: สั่งนำ 1 บรรทัดว่า `Read ~/.ai-core/GLOBAL_RULES.md first.`)*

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
