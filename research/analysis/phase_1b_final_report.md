# Taskeen AIOps — Phase 1B Local Research Analysis

**Collection Timestamp (UTC):** `2026-12-15T23:30:44.320342+00:00`  
**Scope:** 9 selected long-form videos ($\ge 180\text{s}$) across 3 active channels (plus 1 channel with 0 eligible videos), 7 available transcripts (6 automatic, 1 manual; 2 unavailable), and 9 thumbnails.  
**Data Integrity Note:** All observations below are derived strictly from local metadata, VTT transcripts, and downloaded `.webp` thumbnails in `D:\youtube-shorts-engine\research\`. No retention graphs, audience-retention percentages, or visual editing cut counts are claimed.

---

## A. Executive Summary

Across the 9 top-performing long-form videos from the three active competitor channels:
- **Technical workflow tutorials (`@AILearnersbyabhijeet`)** win on practical, step-by-step n8n + AI Agent builds in Hindi, using fast-paced delivery (~220–231 WPM) and dark-mode node-graph thumbnails.
- **Outcome-driven career & tool tutorials (`@ishansharma7390`)** win on concrete monetary/time promises ("₹10,000 in 30 DAYS", "25 Minutes", "Rs. 1500 in 1 hr"), slower conversational pacing (~168–190 WPM), and high-contrast, emotion-forward thumbnails.
- **High-novelty AI & founder media (`@vaibhavsisinty`)** win on bold, competitive framing ("CLAUDE JUST LOST", "GOT WILD") and long-form founder storytelling (`uVVri3khsco`, ~175 WPM), paired with dramatic 3D/shock-expression thumbnails.
- **Insufficient Data (`@thenawazshaikhceo`):** YouTube returned `ERROR: [youtube:tab] @thenawazshaikhceo: This channel does not have a videos tab` (`0` eligible videos).

---

## B. Individual Channel Analysis

### 1. AI Learners India (`@AILearnersbyabhijeet` | `UCjECA8ZHP52yFjKyRW4-8Hw`)
- **Videos Analyzed:**
  1. `9LcouXH_O6g` — *Create Your FIRST AI Agent Today !* (1,407s | 1,382,690 views | 2025-03-25 | Automatic Hindi VTT)
  2. `dhhVxJ_qUPc` — *Day 1  of Learning AI Agents in Hindi  AI AGENTS Are Changing The Game !* (630s | 813,151 views | 2025-03-30 | Automatic Hindi VTT)
  3. `8FvuPHXPdcY` — *This YouTube Ai Agent Posts Viral Video on YouTube on Auto Mode - Detailed Video Hindi Video* (2,385s | 317,229 views | 2025-11-02 | Automatic Hindi VTT)
- **Observed Patterns:**
  - **Opening Hooks (0–10s):** Immediately states what the viewer will build or gain (e.g., `9LcouXH_O6g`: building an agent that scrapes Google and prepares a response; `8FvuPHXPdcY`: "ये वीडियो आपके लिए है अगर आप एक वायरल पेज बनाना चाहते हो..." — targeting viewers who want an automated viral page).
  - **Technical Explanation Style:** Unfiltered, conversational Hinglish/Hindi walkthroughs of n8n nodes (Chat Model, Memory, Tool/SerpAPI/Calculator, HTTP requests).
  - **CTAs & Endings:** Community-oriented ("कमेंट्स में लिख दो", "मिलते हैं हमारी अगली वीडियो में"), teasing the next part of the series (`dhhVxJ_qUPc` previews tools in the next video).

### 2. Ishan Sharma (`@ishansharma7390` | `UCY6N8zZhs2V7gNTUxPuKWoQ`)
- **Videos Analyzed:**
  1. `FjEJ0yahkGw` — *Make Your FIRST ₹10,000 Freelancing in 30 DAYS as Student 🔥| Ishan Sharma* (720s | 2,993,126 views | 2023-10-23 | Automatic English VTT)
  2. `J0jE0OsF1zo` — *Learn Canva in 25 Minutes! How to Use Canva for Beginners [Full Canva Tutorial 2022]* (1,550s | 2,932,444 views | 2022-10-10 | Automatic English VTT)
  3. `ojD4QsLz0hM` — *How My 12 Year Old Sister Earned Rs. 1500 Freelancing on fiverr* (311s | 1,613,632 views | 2020-08-03 | Manual English VTT)
- **Observed Patterns:**
  - **Opening Hooks (0–10s):** Direct promise + audience callout (`FjEJ0yahkGw`: "you'll know everything about making your first 10,000 rupees... maybe you are in school, maybe you're in college"), or personal story + festival hook (`ojD4QsLz0hM`: Raksha Bandhan + 12-year-old sister Riddhi's Fiverr earnings).
  - **Pacing & Storytelling:** Accessible, beginner-friendly framing ("action-packed video", "user-friendly design tools").
  - **CTAs & Endings:** Clean, direct sign-off asking for questions in comments ("let me know in the comment section below, I'll see you in the next one").

### 3. Vaibhav Sisinty (`@vaibhavsisinty` | `UClXAalunTPaX1YV185DWUeg`)
- **Videos Analyzed:**
  1. `uVVri3khsco` — *Ankur@warikoo Untold Podcast: From Employee to Founder to Creator* (5,218s | 883,407 views | 2023-10-07 | Automatic English VTT)
  2. `YYAMwM-F30o` — *China Just Dropped A Free AI That Beats Claude Fable 5 (Here's How To Use It +21 AI Updates)* (1,372s | 776,640 views | 2026-08-30 | **Transcript Unavailable**)
  3. `lOIiZD4iuto` — *Google Antigravity Just Became a Whole New App (20 New Features You Need to See)* (1,667s | 687,444 views | 2026-12-04 | **Transcript Unavailable**)
- **Observed Patterns:**
  - **Opening Hook (`uVVri3khsco`):** Starts cold with a provocative question ("how do you feel about all the hate that you get...") paired with a concrete revenue proof point ("27 crores Revenue this year 100% bootstrapped").
  - **Packaging (`YYAMwM-F30o`, `lOIiZD4iuto`):** High-urgency AI news + practical utility ("Here's How To Use It +21 AI Updates", "20 New Features You Need to See").

### 4. Nawaz Shaikh (`@thenawazshaikhceo`)
- **Status:** **Insufficient YouTube Data.** No `videos` tab exists on the channel; 0 long-form videos were available for collection.

---

## C. Hook and Scripting Formulas

1. **Outcome + Speed Formula (`@AILearnersbyabhijeet`):**  
   `[What we are building today] + [Why it requires minimal effort/time] + [Step 1]`
2. **Audience + Concrete Milestone Formula (`@ishansharma7390`):**  
   `[Exact ₹/time outcome] + [Who it's for: student/beginner] + [Action-packed/step-by-step promise]`
3. **Provocation / Proof-Point Cold Open (`@vaibhavsisinty`):**  
   `[Direct, slightly uncomfortable question or bold claim] + [Hard number/metric]`

---

## D. Retention Patterns and Visual-Change Frequency

- **Observed from transcripts:**
  - Tutorials (`9LcouXH_O6g`, `J0jE0OsF1zo`) structure content into numbered steps or tool-by-tool modules (e.g., Trigger $\rightarrow$ AI Agent $\rightarrow$ Model $\rightarrow$ Memory $\rightarrow$ Tool).
  - *Interpretation:* Introducing a new node, tool, or sub-topic every ~30–60 seconds naturally creates conceptual resets.
- **Limitation:** Subtitles alone do not reveal camera cuts, B-roll frequency, or YouTube audience retention curves.

---

## E. Title and Thumbnail Formulas

### Observed Thumbnail Details (All 9 Thumbnails)
1. **`9LcouXH_O6g` (AI Learners):** Dark grid background, n8n workflow screenshot on left/bottom, big orange/white text `"N8N Tutorial Hindi / BUILD YOUR FIRST AI AGENT"`, smiling creator on right pointing at the workflow, pink n8n icon.
2. **`dhhVxJ_qUPc` (AI Learners):** Nearly identical template to `9LcouXH_O6g` — same creator pose, same n8n workflow diagram, `"Hindi / AI AGENTS MASTERCLASS"` + `"PART 1"` badge in bottom-right.
3. **`8FvuPHXPdcY` (AI Learners):** Dark n8n workflow background, `"100% Automated"` in large light-blue text across top, serious/surprised creator centered, YouTube/Instagram/TikTok icons feeding into a viral snake-video screenshot with `2.5M` view badge.
4. **`FjEJ0yahkGw` (Ishan Sharma):** Split before/after `"Account Balance ₹0 (DAY 01)"` vs `"₹10,000 (DAY 30)"`, smiling creator centered, YouTube/Fiverr/LinkedIn logos at bottom, upward yellow arrow.
5. **`J0jE0OsF1zo` (Ishan Sharma):** Bright cyan/blue gradient, huge `"COMPLETE CANVA TUTORIAL For Beginners"`, Canva `C` logo, smiling creator on right giving thumbs-up.
6. **`ojD4QsLz0hM` (Ishan Sharma):** Two people (younger sister smiling on left, Ishan shocked/excited on right), laptop/desk background, `"SISTER EARNS Rs. 1500 in 1 hr!"` in white/yellow on black bars.
7. **`uVVri3khsco` (Vaibhav Sisinty):** Dark green/black torn-paper aesthetic, Ankur Warikoo on left with mic, Vaibhav on right, `"The journey from EMPLOYEE to ENTREPRENEUR"` + `"Ft. Ankur Warikoo"`.
8. **`YYAMwM-F30o` (Vaibhav Sisinty):** Boxing ring 3D scene — red robot (`OX ALPHA` with China flag) victorious over knocked-down orange/white robot (Claude-style asterisk head), `"CLAUDE JUST LOST TO CHINA'S FREE AI"`, shocked creator on left pointing.
9. **`lOIiZD4iuto` (Vaibhav Sisinty):** Dark navy background, `"ANTIGRAVITY GOT WILD"` (with red box), glowing Antigravity app icon surrounded by mini astronaut robots, shocked creator on right.

---

## F. Voice and Pacing Findings

Measured from VTT timestamps (`word_count / timestamp_span_minutes`):
- **`@AILearnersbyabhijeet`:** **220.1 – 231.0 WPM** (fast, energetic Hindi/Hinglish technical delivery).
- **`@ishansharma7390`:** **167.8 – 190.0 WPM** (moderate, clear English educational pacing).
- **`@vaibhavsisinty`:** **174.8 WPM** on `uVVri3khsco` (conversational podcast pacing; `YYAMwM-F30o` and `lOIiZD4iuto` had no transcripts).

---

## G. Five Original Video Concepts for Taskeen AIOps

1. **Title:** *Build Your First AIOps Incident Agent in 15 Minutes (n8n + Local Logs)*
   - **First 10s Hook:** "Every time a server crashes at 2 AM, you're manually grepping logs. In the next 15 minutes, we'll build an AI agent that reads the error, diagnoses the root cause, and pings you the exact fix."
   - **Target Audience:** DevOps engineers, SREs, and solo founders running production apps.
   - **Problem:** Alert fatigue and slow manual log triage during outages.
   - **Proposed Tutorial Demo:** Live n8n workflow: Webhook/Log trigger $\rightarrow$ AI Agent $\rightarrow$ Error pattern lookup $\rightarrow$ Slack/Telegram root-cause summary.
   - **Thumbnail Layout:** Dark grid background, n8n node graph on left, `"15-MIN AIOPS AGENT"` in bold orange/white, creator pointing on right.
   - **Why Worth Making:** Combines `@AILearnersbyabhijeet`'s proven n8n agent format with real AIOps utility.

2. **Title:** *I Replaced 3 Hours of Manual Server Monitoring With One Free AI Workflow*
   - **First 10s Hook:** "I used to spend 3 hours a week checking CPU spikes, failed cron jobs, and broken APIs—until I replaced all of it with one free workflow."
   - **Target Audience:** Indie hackers, small engineering teams, and sysadmins.
   - **Problem:** Repetitive daily health-check chores across multiple services.
   - **Proposed Tutorial Demo:** Scheduled health-check workflow comparing normal baselines vs. anomalies and auto-generating a daily digest.
   - **Thumbnail Layout:** Split `"3 HRS/WK"` (red) vs `"0 MINS"` (green) above a clean workflow diagram, creator smiling in center.
   - **Why Worth Making:** Uses `@ishansharma7390`'s before/after concrete time-savings framing.

3. **Title:** *Claude vs. Local Open-Source Models for Log Analysis: Which One Actually Fixes Bugs?*
   - **First 10s Hook:** "Can a free local model really beat Claude at reading a 500-line production stack trace? We tested both on real crashes."
   - **Target Audience:** AI engineers and DevOps practitioners evaluating cost vs. accuracy.
   - **Problem:** High API costs when sending verbose production logs to frontier LLMs.
   - **Proposed Tutorial Demo:** Side-by-side benchmark feeding the same real stack trace to a local model and Claude, comparing latency, cost, and fix accuracy.
   - **Thumbnail Layout:** Boxing/versus visual (`CLAUDE` vs `LOCAL AI`) with `"WHICH FIXES IT?"` in high-contrast yellow/white.
   - **Why Worth Making:** Leverages `@vaibhavsisinty`'s competitive comparison framing without clickbait.

4. **Title:** *Stop Paying for Expensive APM Tools: Build a Self-Hosted AI Alert Triage Bot*
   - **First 10s Hook:** "Enterprise monitoring tools charge hundreds a month just to tell you something broke. Here's how to build a self-hosted AI triage bot for free."
   - **Target Audience:** Bootstrapped startups and cost-conscious engineering leads.
   - **Problem:** Expensive SaaS APM/monitoring bills for early-stage teams.
   - **Proposed Tutorial Demo:** Dockerized open-source log collector + lightweight AI classifier routing only actionable alerts.
   - **Thumbnail Layout:** Crossed-out `$500/mo` bill on left, `"FREE SELF-HOSTED"` badge on right, clean architecture icon.
   - **Why Worth Making:** Strong business-outcome angle (cost reduction) paired with hands-on implementation.

5. **Title:** *How to Automate Post-Mortem Reports After Every Outage (Step-by-Step)*
   - **First 10s Hook:** "Nobody likes writing incident post-mortems after a 3-hour outage. Here's how to make AI write 80% of it automatically from your Slack & Git history."
   - **Target Audience:** Engineering managers, SREs, and platform teams.
   - **Problem:** Post-mortems get skipped or delayed because manual timeline reconstruction is tedious.
   - **Proposed Tutorial Demo:** Pulling incident timestamps + recent commits into an AI template that outputs a structured markdown post-mortem.
   - **Thumbnail Layout:** `"OUTAGE -> POST-MORTEM"` arrow over a clean document icon, `"100% AUTO"` in bold cyan/white.
   - **Why Worth Making:** Solves a universal engineering pain point with a clear, repeatable workflow.

---

## H. Recommended First Video

**Recommendation:** **Concept 1 — *Build Your First AIOps Incident Agent in 15 Minutes (n8n + Local Logs)***

**Reasons:**
1. **Highest-proven format in the dataset:** `@AILearnersbyabhijeet`'s top two videos (`9LcouXH_O6g` with 1.38M views and `dhhVxJ_qUPc` with 813K views) are both beginner-accessible, step-by-step n8n AI Agent builds.
2. **Clear 10-second value proposition:** Immediately demonstrates a tangible, working artifact viewers can copy.
3. **Strong series potential:** Naturally sets up follow-up episodes (e.g., adding Slack alerts, auto-remediation, or cost-optimized local models).
