# AIOps Incident Investigation Agent (Stage C Prototype)

Offline, deterministic Python prototype for Video 01 (*I Built an AI Agent That Investigates Server Errors Automatically*).

## Safety & Scope
- Operates **100% offline** using deterministic rules (no external API calls).
- Reads **synthetic** local logs only.
- Never executes shell commands, restarts services, or applies automated remediation.

## Usage
```powershell
python D:\youtube-shorts-engine\prototypes\aiops-incident-agent\agent.py D:\youtube-shorts-engine\prototypes\aiops-incident-agent\samples\synthetic_app.log --out-dir D:\youtube-shorts-engine\prototypes\aiops-incident-agent\out
```

## Run Tests
```powershell
python -m unittest discover -s D:\youtube-shorts-engine\prototypes\aiops-incident-agent\tests -v
```
