import json

hook_path = r"d:\Z_shared\Gravity needs\decide\.agents\hooks.json"
cmd_str = r'C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe "d:\Z_shared\Gravity needs\decide\phase0_spike\spike_hook.py"'

data = {
  "phase0-spike-hook": {
    "enabled": True,
    "PreInvocation": [
      {
        "type": "command",
        "command": cmd_str,
        "timeout": 15
      }
    ],
    "PreToolUse": [
      {
        "matcher": "read_file|view_file",
        "hooks": [
          {
            "type": "command",
            "command": cmd_str,
            "timeout": 10
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "read_file|view_file",
        "hooks": [
          {
            "type": "command",
            "command": cmd_str,
            "timeout": 10
          }
        ]
      }
    ]
  }
}

with open(hook_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

print("Saved hooks.json without quoting bug")
