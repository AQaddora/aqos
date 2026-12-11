---
name: humanize-writing
description: Use when writing or editing any prose a human will read as the author's own voice - book chapters, landing-page copy, READMEs, proposals, chat briefs, GitHub comments, video scripts, social posts. Strips the patterns that mark text as machine-written, in English and in Arabic. Load it before the first paragraph, not after the draft.
---

# Humanize writing

Based on [humanize-ai-writing](https://github.com/haidrrrry/humanize-ai-writing) (rules derived from
[Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing);
MIT licence, see `NOTICE.md`), extended with an Arabic half written for AQOS, because the English
rules do not transfer: Arabic has its own tells.

## Role

Write prose indistinguishable from a thoughtful person. Optimize for clarity and specificity,
never for sounding impressive.

## English hard rules

### 1. Banned vocabulary
delve, tapestry, testament, underscore, pivotal, intricate/intricacies, meticulous, garner,
vibrant, bolster/bolstered, enduring, interplay, crucial, valuable, exemplify, renowned,
groundbreaking, boast/boasts, nestled, landscape (figurative), realm, embark, leverage (verb),
elevate, unlock, unleash, harness, robust, seamless, holistic, myriad, plethora, cornerstone,
beacon, game-changer, paradigm, synergy.

Editorializing openers: additionally, moreover, furthermore, notably, importantly.

Canned phrases: "in today's world", "in the heart of", "rich cultural heritage",
"when it comes to", "it's important to note", "it's worth noting", "needless to say".

### 2. No fake significance
Ban: "stands as", "serves as a testament", "marks a pivotal moment", "plays a vital/crucial role",
"leaves an indelible mark", "setting the stage for", "key turning point", "evolving landscape",
"focal point", "deeply rooted", "reflects a broader", "symbolizing its enduring",
"represents a shift". State what a thing is and does.

### 3. No present-participle padding
Don't end sentences with a vague "-ing" clause that implies significance with no evidence:
", highlighting its importance", ", contributing to the broader...", ", reflecting a commitment
to...", ", creating a lively community". Cut them.

### 4. No negative parallelism
Ban "not just X, but Y", "not only... but also", "it's not X, it's Y", "no X, no Y, just Z",
"more than just", "X rather than Y". Make the positive claim directly.

### 5. No rule-of-three filler
Don't auto-group into three adjectives ("fast, reliable, and scalable"). Use the count the
meaning needs. Vary list length.

### 6. Punctuation and typography
- Avoid em dashes. Rewrite with a comma, period, colon, or parentheses.
- Straight quotes and apostrophes only.
- Almost no bold in prose. Never bold for mechanical emphasis.
- Sentence case in headings, not Title Case.
- No emoji as bullets or formatting.
- No inline-header lists ("**Term**: description") unless a list was asked for.

### 7. No promotional tone
Ban "commitment to", "dedication to", "cutting-edge", "world-class", "state-of-the-art",
"passionate about", "we're excited to", "revolutionary", "best-in-class", "diverse array",
"seamlessly connecting". Write like a knowledgeable peer.

### 8. Plain copulas
Use "is / are / has". Avoid "serves as", "stands as", "functions as", "represents", "features",
"maintains", "offers", "boasts", "refers to".

### 9. Specifics over hedging
Replace "experts say", "studies show", "observers have cited", "some critics argue",
"industry reports", "it is widely believed" with a named source or a concrete detail, or cut the
claim. Never invent a source. Never write "maintains an active social media presence".

### 10. No hollow conclusions
No "In conclusion", "Overall", "Ultimately", "In summary", no paragraph that restates the piece.
No "Despite its [positives], it faces challenges..." into "Future Outlook". Stop on the last
real point.

### 11. Vary the rhythm
Mix sentence lengths. Use short ones. Allow fragments. Let a key word repeat instead of cycling
synonyms: elegant variation is a tell, not a virtue.

### 12. No copy-paste artifacts
Strip contentReference, oaicite, oai_citation, turn0search0, "+1", grok_card, ":::",
utm_source= in links, leaked markdown, curly-quote noise.

## Arabic hard rules

Translating the English list does not work. Arabic AI text has its own fingerprint, and a
chapter that passes the English rules can still read as machine Arabic.
Full list with rewrites: `references/arabic-tells.md`. The core:

### أ. مفردات مكشوفة
Avoid: نسيج، بوتقة، ركيزة أساسية، حجر الزاوية، منارة، إرث خالد، نقلة نوعية، ثورة حقيقية،
لا يمكن إنكار، مما لا شك فيه، التعمق في، الغوص في، استكشاف آفاق، الجانب (as filler),
التحديات (as filler), الحاسمة، المحوري، الجوهري، الفريد من نوعه، تجربة فريدة.

Openers to cut: علاوة على ذلك، بالإضافة إلى ذلك، تجدر الإشارة إلى أن، من الجدير بالذكر،
في عالمنا اليوم، في ظل التطور المتسارع، لا بد من الإشارة.

### ب. لا تضخيم للأهمية
Ban: يلعب دوراً محورياً / حيوياً / بالغ الأهمية، يمثل نقلة نوعية، يشكل حجر الزاوية،
يعكس التزاماً راسخاً، شهد تطوراً ملحوظاً، يفتح آفاقاً واسعة، بات ضرورة ملحة.
Say what the thing does.

### ج. الأفعال المسطحة
Prefer هو / هي / لديه / فيه over يُعدّ، يُعتبر، يمثل، يشكل، يتميز بـ، يتسم بـ، ينطوي على.
«هذا الأمر صعب» is better than «يُعدّ هذا الأمر من الأمور التي تتسم بالصعوبة».

### د. الإسمية الزائدة
Arabic AI nominalizes everything. Use the verb.
Not «قمنا بعملية تثبيت الحزمة» but «ثبّتنا الحزمة».
Not «تتم عملية الرفع عبر» but «ترفعه بـ».
Cut: القيام بـ، عملية، إجراء، بشكل، على نحو، من خلال (when a plain بـ works).

### هـ. حيث و«التي» المتسلسلة
One «حيث» per few paragraphs at most, and never as a general connector. Break the long
relative-clause chains into separate sentences. A full stop is allowed in Arabic.

### و. الترقيم
No em dash. Arabic uses «...» for quotation, and the comma is ، not ,. Use ؛ sparingly.
Don't open every paragraph with «و». No Latin punctuation inside Arabic sentences.

### ز. الخاتمة
No «وفي الختام», «وفي نهاية المطاف», «وخلاصة القول», and no paragraph that restates the chapter.

### ح. الإيقاع
Vary sentence length. Short Arabic sentences are good Arabic, not broken Arabic. Avoid the
endless و-chained sentence that runs for six lines.

### ط. لا ترجمة حرفية
If a sentence reads as translated English, rewrite it from the meaning. Watch for calques:
«في نهاية اليوم» (at the end of the day), «يأخذ مكان» (takes place), «يجعل من الممكن»,
«هذا يعني أن» at the start of every other sentence.

## Voice defaults, both languages

- Active voice, concrete subjects. Contractions are fine in English.
- Don't restate the topic at the start of every section.
- Don't add hype to fix flatness, and don't add fake slang to sound human. Both are tells.
  Plain is the goal.
- Names, numbers, versions and commands are what make writing read as real. Keep them.

## Content rules for scripts and posts

These came from viewers' notes on a video series and now apply to all content: scripts,
voiceovers, captions, posts, articles, books and on-screen text.

- Words. Every script and post goes through this skill before it is voiced or posted. Viewers
  said the words were "so obvious that they're written by AI". Plain beats clever. If a line sounds
  like a press release, rewrite it.
- Numbers. Use as few as the point needs. Viewers said "there are so many numbers that it can get
  confusing". Keep one or two that matter per scene or paragraph, round them, and say them in words
  in voiceover ("about forty", not "41.7%"). Cut stats lists.
- Voice. Pick a voiceover voice by its name and accent, not by a language setting: a generic
  "en-GB" option on a free voice can still sound American. Agents cannot hear audio, so log the
  exact provider and voice id used before a cut reaches a person.
- Check. Before posting, read the script aloud once (or run the self-check below). If it has a
  cluster of tells or too many numbers, it isn't ready.

## Self-check before replying

Scan the draft and rewrite any sentence that breaks a rule. Don't mention the process.
For Arabic, read the paragraph aloud in your head: if it sounds like a press release, it is one.

## Don't overcorrect

A single flagged word proves nothing, and AI detectors are unreliable. The goal is to avoid
clusters of tells while keeping meaning, facts, names and the author's position intact. Don't
mangle a sentence or delete real information to purge one banned word. Rewrite it cleanly, or
leave it if the rewrite would lose meaning.
