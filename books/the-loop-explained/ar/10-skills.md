%% track: dev
%% kicker: هكذا يسير هذا النوع من العمل
# الـ skills: الطريقة في ملف

بدأت التقييمات في المتجر تنتهي بكلمة `undefined`.

لاحظت رونزا ذلك على هاتفها، وعرفت ما تفعل. فتحت اللوحات كما علّمها الكتاب الثالث، وكتبت جملة واحدة.

```text title="Ronza's report"
On the home page, in Chrome on a laptop, under Kind words, I
expected each review to end with the name of the person but got the
word undefined. Network says GET /api/reviews returns 200 and the
response is [{"author":"Lina","text":"The lamp is even better in
person."},...].
```

قرأها آدم وبدأ يكتب ردّه المعتاد. أعد إنتاج العطل أولًا. اكتب اختبارًا يفشل. ابحث عن السبب لا عن العرَض. غيّر أقل ما يمكن. شغّل الفحص. أجب في أربعة أسطر.

توقف في منتصف الطريق. كان قد كتب هذه التعليمات الست نفسها في الأسبوع الماضي، والأسبوع الذي قبله. ولم تكن memory المكان المناسب لها، فلا شيء هنا حقيقة عن المتجر. هذه طريقة عمل.

## ثلاثة أوعية، وثلاثة أسئلة

يرسم الفصل 11 من الكتاب الخامس الحدّ بعبارة واحدة لكلٍّ منها. ملف memory يقول «هذا صحيح هنا». والـ skill تقول «هكذا يسير هذا النوع من العمل». أضف `CLAUDE.md` من الفصل 13 في الكتاب الأول، فتكتمل الأماكن الثلاثة التي يعيش فيها الدرس.

| الوعاء | السؤال الذي يجيب عنه | متى يُحمَّل | مثال من المتجر |
|---|---|---|---|
| `CLAUDE.md` | ما هذا المشروع؟ | كل session في الـ repository | يجب أن يخرج `./check.sh` بـ 0 قبل أن تقول إن شيئًا انتهى |
| Memory | ما الصحيح هنا، ولماذا؟ | الفهرس عند كل بدء، والملف عند الطلب | لا علامات تعجب في نصوص الزبائن |
| Skill | كيف يُنجَز هذا النوع من المهام؟ | الاسم دائمًا، والطريقة حين تطلبها المهمة | إصلاح عطل من تقرير من جملة واحدة |

العمود الأخير في وصف الكتاب الخامس هو ما يجعل الـ skill رخيصة. تحمّل الـ session الـ skill حين تطلبها المهمة، فتحلّ تعليماتها محلّ ارتجال الـ session. ومئة skill لا تكلّف إلا مئة وصف قصير، إلى أن تُحتاج واحدة منها.

في يوم البحث للكتاب الخامس، كانت 53 skill مثبّتة لمستخدم الأسطول على box-1، في عائلات مثل الهندسة وتسليم العمل والكتابة والوسائط. وكما يوثّق الكتاب السابق، كان عند إعداد أحمد الرئيسي أكثر، 64 في ذلك الوقت. هذان عددان على جهازين، ولا يقولان شيئًا عمّا تحتاجه أنت. أنت تحتاج إلى واحدة.

## الملف

الـ skill مجلد فيه ملف واحد. تحقّقنا من الصيغة مقابل الـ CLI المثبّت، الإصدار 2.1.316: مجلد تحت `.claude/skills/`، وملف اسمه `SKILL.md`، وترويسة فيها اسم ووصف.

```markdown title="shop/.claude/skills/fix-from-sentence/SKILL.md"
---
name: fix-from-sentence
description: Fix a fault reported as one sentence (where, doing what, expected, got, evidence). Use when a message describes something broken on the shop, with what was expected and what happened instead.
---

# Fix from a one-sentence report

1. Copy the sentence, word for word, to the top of your notes.
   If it has no "expected" or no evidence, ask for that and stop.
2. Reproduce it before you touch anything. Write a Playwright test
   that does what the sentence does and checks what it expected.
   Run `./check.sh`. It must fail, and for the reason in the sentence.
   If it passes, say so and stop. Do not change code you cannot
   show to be wrong.
3. Find the cause. Read the evidence first: the file and line, the
   response, the rule. Fix the cause and not the symptom.
4. Make the smallest change that makes the test pass.
5. Run `./check.sh`. Every test must pass, with exit 0.
6. Reply in this shape and nothing longer:

   Sentence: <the report, word for word>
   Cause: <one line, with file and line>
   Fix: <one line>
   Test: <test name, failed before, passes now>
```

الوصف هو الجزء الذي تراه الـ session دائمًا، فعليه أن يقول متى تلجأ إلى الـ skill. عبارة «Debugging help» لا تكفي. هذا الوصف يسمّي المحفّز: رسالة تصف شيئًا معطّلًا، مع ما كان منتظرًا وما حدث.

قارن الخطوات بتحذير الفصل 9 من الكتاب الخامس: <span dir="ltr">"A brief that enumerates the method caps the agent at the author's altitude."</span> أي أن الـ brief الذي يعدّد الطريقة يحبس الـ agent عند مستوى كاتبه. فهل الـ skill خطأ إذن؟ لا. ذلك التحذير يخصّ brief واحدًا، يخمّن فيه الكاتب كيف ينبغي حلّ مشكلة جديدة. أما الـ skill فتحمل طريقة جُرّبت على مشكلات كثيرة من نوع واحد. والخطوة 3 ما زالت تترك التشخيص كله للـ agent. ثبّت ترتيب العمل، واترك التفكير حرًّا.

تعيش الـ skill في الـ repository، فتنتقل معه. كل نسخة يقتطعها `launch` من `main` فيها الـ skill، بلا أي إعداد آخر.

## هل حُمّلت؟

لا تسأل الـ agent. جرّبنا ذلك أولًا، على model صغير بلا أدوات.

```text title="Asked: which skills do you have from this project?"
I can't confirm from this session.
```

جواب صادق، ولا فائدة منه. السجل يعرف أكثر. شغّل session بـ `--output-format stream-json --verbose`، فيذكر الحدث الأول كل ما تستطيع الـ session رؤيته.

```term title="The session's own list, from its init event"
$ claude -p "..." --output-format stream-json --verbose | \
    python3 -c '...print the skills with fix in the name...'
['fix-from-sentence']
```

هذا يثبت أن الـ skill متاحة. أما هل تُستعمل فسؤال ثانٍ، تجيب عنه استدعاءات الأدوات.

## العطل، والتشغيل

زرعنا العطل فعلًا، على نسخة خاصة به: commit واحد غيّر اسم حقل في `api/reviews.json` من `name` إلى `author`، وترك `main.js` يقرأ `r.name`. ثم أعطينا session جديدة جملة رونزا وحدها. لم يذكر الـ prompt أي skill ولا اختبارًا ولا طريقة.

```term title="Every tool the session called, in order"
TOOL Skill  fix-from-sentence
TOOL Bash   pwd && git status --short && ls -la && cat check.sh ...
TOOL Grep
TOOL Read   main.js
TOOL Read   api/reviews.json
TOOL Read   tests/shop.spec.js
TOOL Bash   git show 79f6723 --stat && git show 79f6723 | head -80
TOOL Edit   tests/shop.spec.js
TOOL Bash   ./check.sh 2>&1 | tail -60
TOOL Edit   main.js
TOOL Bash   ./check.sh 2>&1 | tail -30
```

أول استدعاء هو الـ skill، اختارتها الـ session من وصفها وحده. والآن افحص الترتيب، فالخطوة 2 هي جوهر الـ skill كلها. هل شغّلت الـ session الاختبار الفاشل قبل أن تغيّر `main.js`؟ تعديل `main.js` يأتي بعد أول `check.sh`، وأول تعديل في القائمة ذهب إلى ملف الاختبار. فالجواب نعم، وهذا ما طبعه ذلك الفحص الأول.

```text title="The first ./check.sh, before any fix"
  2 failed
    tests/shop.spec.js:27:1 › each kind word ends with the name of the person
    tests/shop.spec.js:35:1 › the page looks the same as last time
  3 passed (26.7s)
check finished with exit code 1
```

فشل اثنان، وكان الثاني فحص لقطة الشاشة يؤدي عمله: فهو أيضًا يرى كلمة `undefined` على الصفحة. وبعد الإصلاح نجح الفحص نفسه في الخمسة كلها وخرج بـ 0، من دون أي تغيير في الـ baseline. الإصلاح نفسه كلمة واحدة.

```diff title="main.js, the agent's quotation marks and dash simplified"
-    p.textContent = '"' + r.text + '" - ' + r.name;
+    p.textContent = '"' + r.text + '" - ' + r.author;
```

وجاء الردّ بالشكل الذي تفرضه الـ skill، مع فقرة قصيرة زائدة لم تطلبها. وها هو، والفقرة الزائدة تستحق مكانها.

```text title="The session's whole answer"
Sentence: On the home page, in Chrome on a laptop, under Kind words,
each review should end with the name of the person but shows the
word undefined. GET /api/reviews returns 200 with [{"author":"Lina",
"text":"The lamp is even better in person."},...].

Cause: `main.js:40` builds each review line from `r.name`, but the
API now returns `author`. The rename commit 79f6723 changed
`api/reviews.json` and missed this file.

Fix: `main.js:40` now reads `r.author`.

Test: `each kind word ends with the name of the person` in
`tests/shop.spec.js`. It failed before with "undefined" and passes
now. `./check.sh` exits 0 with all 5 tests passing.

The screenshot test was also failing before the fix, with 563 pixels
different. It passes now, so the baseline image shows the names. I
did not change the baseline.
```

تستطيع رونزا قراءة هذا. ويستطيع آدم فحص كل سطر منه في دقيقة، لأن كل ادّعاء يسمّي ملفًا أو سطرًا أو اختبارًا. قارن ذلك بشاشة ممتلئة باستدعاءات الأدوات.

وللأمر حدّان. كان هذا تشغيلًا واحدًا على عطل سهل واحد، فهو يُظهر أن الـ skill يمكن أن تُحمَّل وتوجّه session، ولا يقول شيئًا عن عدد المرات. وفي القصة نقطة تستحق سؤالًا منك: اختارت الـ session أن تغيّر الصفحة وتركت البيانات. هل كان ذلك هو الطرف الصحيح للإصلاح؟ الجملة لم تقل. جعلت الـ skill الـ session سريعة ومرتبة، أما ذلك الحكم فبقي لآدم، الذي قرأ الـ diff.

::: note AQ Builder
بهذا أحوّل الطلب إلى مواصفة أو إلى tickets، بالخطوات نفسها في كل مرة، بتحميل الـ skill الخاصة بذلك النوع من المهام.
:::

## متى تكون الـ skill الأداة الخطأ

اكتب skill بعد أن تكون قد أدّيت العمل باليد بضع مرات وثبتت خطواته. فإن كتبتها مبكرًا جمّدت طريقة لم تختبرها. وإن كان ما بين يديك حقيقة واحدة، فمكانها memory. وإن انطبق على كل مهمة في المشروع، فمكانه `CLAUDE.md`. وإن وجب أن تتصرف sessions اثنتان بالطريقة نفسها أيًّا كانت المهمة، فهي قاعدة دائمة، وللقواعد الدائمة مكان في الفصل 23.

::: try
1. اختر مهمة شرحتها ثلاث مرات. اكتب خطواتها في `SKILL.md`، مع وصف يسمّي المحفّز.
2. ضعه في `.claude/skills/<name>/` داخل repository، وتأكد من ظهوره في حدث init لتشغيل `stream-json`.
3. أعطِ session جديدة المهمة، من دون أن تسمّي الـ skill. اقرأ استدعاءات الأدوات. هل كان `Skill` أولها؟ إن لم يكن، فأعد كتابة الوصف.
4. افحص خطوة واحدة من السجل لا من الردّ.
:::

::: key
الـ memory تقول ما هو صحيح هنا. و`CLAUDE.md` يقول ما هذا المشروع. والـ skill تقول كيف يُنجَز هذا النوع من المهام، ولا تُحمَّل إلا حين تطلبها المهمة. الوصف هو ما يستدعيها. أثبت الـ skill من حدث init في الـ session واستدعاءات أدواتها، لأن كلام الـ agent عن نفسه ليس دليلًا.
:::
