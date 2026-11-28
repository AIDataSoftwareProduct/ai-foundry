"""Tool-calling diagnostic for local llama-server. Zero deps."""
import json, urllib.request

EP = "http://127.0.0.1:8080/v1/chat/completions"

WEATHER = {"type": "function", "function": {
    "name": "get_weather", "description": "Get current weather for a city",
    "parameters": {"type": "object",
                   "properties": {"city": {"type": "string"}},
                   "required": ["city"]}}}
CALC = {"type": "function", "function": {
    "name": "calculator", "description": "Evaluate a math expression",
    "parameters": {"type": "object",
                   "properties": {"expr": {"type": "string"}},
                   "required": ["expr"]}}}


def ask(msg, tools, tool_choice="auto"):
    payload = {"model": "local", "messages": [{"role": "user", "content": msg}],
               "tools": tools, "tool_choice": tool_choice, "temperature": 0.2}
    req = urllib.request.Request(EP, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.loads(r.read())
    m = d["choices"][0]["message"]
    return m.get("tool_calls"), (m.get("content") or "")[:80]


tests = [
    ("T1 single tool, clear", "What's the weather in Tokyo?", [WEATHER], "auto"),
    ("T2 arg extraction", "Is it raining in New York City right now?", [WEATHER], "auto"),
    ("T3 pick right tool", "What is 47 times 89?", [WEATHER, CALC], "auto"),
    ("T4 no tool needed", "Write me a haiku about autumn.", [WEATHER, CALC], "auto"),
    ("T5 forced choice", "Hello there", [WEATHER], "required"),
]

for name, msg, tools, tc in tests:
    try:
        tcalls, content = ask(msg, tools, tc)
        if tcalls:
            fn = tcalls[0]["function"]
            print(f"[PASS] {name}: called {fn['name']}({fn['arguments']})")
        else:
            print(f"[NO-CALL] {name}: content={content!r}")
    except Exception as e:
        print(f"[ERROR] {name}: {e}")
