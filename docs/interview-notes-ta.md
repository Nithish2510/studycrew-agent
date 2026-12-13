# Interview notes — Tamil

## 30-second introduction

“StudyCrew என்பது Python-ல் உருவாக்கிய local-first multi-agent study assistant. Planner agent learning goal-ஐ steps-ஆக மாற்றி, `search_knowledge` tool மூலம் local Markdown notes-ல் relevant content தேடும். Tutor அல்லது Quizmaster draft உருவாக்கும்; Reviewer citation சரியா என்று பார்த்து, தேவையென்றால் Reviser ஒரே முறை திருத்தும். Ollama local model adapter இருக்கு; provider இல்லாம pipeline-ஐ ஓட்ட deterministic demo mode-மும் இருக்கு.”

## கேட்கக்கூடிய கேள்விகள்

### ஏன் பல agents பயன்படுத்தினீர்கள்?

ஒவ்வொரு agent-க்கும் தெளிவான பொறுப்பு கொடுத்தேன்: திட்டமிடல், notes retrieval, பதில் உருவாக்கல், quality review. இதனால் execution trace புரியும்; ஒவ்வொரு கட்டத்தையும் தனித்தனியாக test செய்யலாம்.

### Agent tool use எப்படி கட்டுப்படுத்தப்படுகிறது?

Planner JSON-ல் tool calls கொடுக்கும். Router `search_knowledge` என்ற ஒரு tool-ஐ மட்டும் ஏற்கும்; அது தேர்ந்தெடுத்த local notes-ஐ read-only-ஆக search செய்யும். ஒரு run-ல் அதிகபட்சம் மூன்று search calls, reviewer revision அதிகபட்சம் ஒன்று.

### RAG இங்கே எப்படி வேலை செய்கிறது?

Notes சிறிய text chunks-ஆகப் பிரிக்கப்படும். BM25-style lexical ranking மூலம் top excerpts தேர்வு செய்து `[S1]` போன்ற IDs கொடுக்கப்படும். LLM பதிலில் அந்த IDs பயன்படுத்தப்படும்; முடிவில் path மற்றும் line numbers காட்டப்படும்.

### Reviewer என்ன verify செய்கிறது?

Reviewer response-ஐ மறுபடியும் மதிப்பிடும்; deterministic check citations கிடைத்த sources-ல் உள்ளனவா என்று பார்க்கும். இது factual correctness அல்லது entailment-ஐ நிரூபிக்காது; அதனால் cited note-ஐ மனிதர் சரிபார்க்க வேண்டும்.

### அடுத்ததாக என்ன மேம்படுத்துவீர்கள்?

Semantic retrieval, richer evaluation dataset, streaming output, provider abstraction tests, மற்றும் privacy-conscious session memory சேர்ப்பேன். ஒவ்வொன்றுக்கும் evaluation criteria முதலில் வரையறுப்பேன்.
