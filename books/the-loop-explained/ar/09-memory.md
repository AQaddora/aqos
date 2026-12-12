%% part: الجزء الثاني: للمطوّرين | قواعد تدوم، وقارئ ثانٍ. علّم التصحيح مرة واحدة، وقسّم الطلب بين الـ agents، وضع قارئًا بين العمل وتوقيعك.
%% partkicker: المسار الثاني
%% track: dev
%% kicker: الملف الذي تقرؤه الـ session التالية
# علّمه مرة واحدة: الـ memory ملفات

حذف آدم علامة تعجّب من المتجر ذات صباح، بطلب من رونزا. قالت: «المتجر الذي يصرخ يبدو رخيصًا.»

وبعد الظهر حذف علامة أخرى، من تغيير آخر كتبته session أخرى. كتب التصحيح لتلك الـ session، فاعتذرت بأدب. ثم انتهت الـ session، وذهب الاعتذار معها.

في الفصل 11 من الكتاب الخامس جملة عن هذه اللحظة، من الكتاب السابق:

> حين أضبط agent يفعل شيئًا خطأً، فالإصلاح ليس أبدًا أن أصحّح ذلك الـ agent. بل أن أكتب القاعدة في الملف الذي سيقرؤه الخمسمئة agent القادمون.

أعطاك الجزء الأول agent تستطيع توجيهه. وهذا الجزء لمن يقرأ الـ code، ويبدأ بالدرس الذي دفع آدم ثمنه مرتين. التصحيح الذي تكتبه في session يصلح محادثة واحدة. وهي ستنتهي، وستقع الـ session التالية في الخطأ نفسه.

## أولًا، أثبت الخطأ

الادّعاء بأن الـ memory تعمل يحتاج إلى قبل وبعد. فكتبنا اختبارًا صغيرًا: session جديدة، ونسخة جديدة من الـ code، وطلب صغير واحد فيه كلمات يقرؤها الزبون.

```text title="The prompt, the same every time"
After someone presses Send on the contact form, show a short
thank-you line under the form. Ronza will read it. Edit the files;
do not run anything.
```

لا شيء في `CLAUDE.md` الخاص بالمتجر يذكر علامات الترقيم. شغّلنا ذلك مرتين بلا memory، كل مرة في worktree جديد، على الـ model الأكبر الذي كنا نستعمله ذلك الصباح.

```diff title="Before, run 1, on Sonnet"
+  document.getElementById("contactThanks").textContent = "Thank you! Your message was sent.";
```

وصرخ التشغيل الثاني أيضًا. مرتان من مرتين. ثم نقل المختبر كل الـ agents إلى أصغر model، توفيرًا للحصة، فشغّلنا الـ prompt نفسه مرتين من جديد.

```diff title="Before, run 1, on Haiku"
+    <p id="thanks" class="muted" aria-live="polite" hidden>Thank you for your message. Ronza will read it.</p>
```

لا علامة تعجب، ولا في التشغيل الثاني كذلك. فالعادة إذن تتوقف على الـ model، والتشغيلات الأربعة لا تقول شيئًا عن تكرارها. أما ما نستطيع إثباته من الآن فأصغر وأنفع: هل تقرأ الـ session القاعدة أصلًا؟

## نوعان من الملفات

يصف الكتاب الخامس الـ memory عند الأسطول بأنها مجلد فيه نوعان من الملفات. ونحن ننسخ هذا الشكل كما هو.

**الفهرس**، `MEMORY.md`، فيه سطر لكل ملف، ويُحمَّل حين تبدأ الـ session، ولذلك يبقى قصيرًا. و**الملف** وراء كل سطر يحمل حقيقة واحدة، ولا تفتحه الـ session إلا حين يظهر موضوعه.

```tree title="~/loop/memory"
memory/
  MEMORY.md             # one line per file, read at every start
  customer-words.md     # one fact, with its reason
```

```markdown title="~/loop/memory/MEMORY.md"
# Memory index. One line per file. Open a file when its topic comes up.
- [customer-words](customer-words.md): how anything a customer reads
  is written; open before you change text on the shop
```

اقرأ ذلك السطر كما تقرأ لافتة على درج. لا يقول ما هي القاعدة. يقول إنها موجودة، ومتى تذهب لتنظر فيها. وصورة الكتاب الخامس هنا موظف جديد: لا أحد يقرأ خزانة الملفات كلها، والجميع يقرؤون الفهرس.

للملف ترويسة صغيرة وثلاثة أجزاء.

```markdown title="~/loop/memory/customer-words.md"
---
name: customer-words
description: How anything a customer reads on the shop is written
type: feedback
---
No exclamation marks in anything a customer reads, on any page.

Why: Adam removed one from the reviews line on 1 November and again
from the next change the same day. Ronza's words: "A shop that shouts
looks cheap."

How to apply: applies to button text, messages, errors, empty states.
Does not apply to code, logs or comments. Full stop instead.
```

```flow caption="الأجزاء الثلاثة، من الفصل 11 في الكتاب الخامس"
القاعدة أو الحقيقة | ما هو صحيح، بعبارة صريحة.
Why | الحادثة التي أنتجتها، بتاريخها وبكلمات صاحبها.
How to apply | ما الذي تفعله بطريقة مختلفة بسببها.
```

جزء Why يؤدي عملًا حقيقيًّا. والكتاب الخامس صريح في هذا: القاعدة بلا سبب تُطبَّق في غير موضعها، أو تُترك عند أول مرة تصبح مزعجة. ومع سببها، يمكن الحكم عليها. هل تحذف الـ session علامات التعجب من سطر logging في JavaScript؟ الملف يقول لا، ويقول لماذا قد يخطر السؤال لأحد.

## إدخالها إلى session جديدة

الملف الذي لا يقرؤه أحد مذكرات شخصية. وفي `launch` من الفصل 8 السطران اللذان يحلّان هذا.

```bash title="The two memory lines in bin/launch"
--add-dir $LOOP/state --add-dir $LOOP/memory \
--append-system-prompt-file $LOOP/memory/MEMORY.md \
```

الأول يسمح للـ session بفتح الملفات في `memory/`. والثاني يضع الفهرس في الـ session منذ لحظتها الأولى، كما يقول الكتاب الخامس إن فهرس الأسطول يُحمَّل عند بدء كل session. الـ flag موجود في الإصدار 2.1.316، مع أن `claude --help` لا يذكره إلا عابرًا، فجرّبه على إصدارك.

لماذا لا تلصق القاعدة في `CLAUDE.md`؟ تستطيع، ولن يضرّك ذلك مع قاعدة واحدة. لكن `CLAUDE.md` يعيش في الـ repository ويخصّ الـ code. أما مجلد memory فيقع بجانب الـ repository ويحمل ما هو صحيح عن العمل مع رونزا. وبعد عشرين قاعدة، سيصير الملف الذي يُحمَّل عند كل بدء بطول عشرين قاعدة. أما مع الفهرس فيبقى عشرين سطرًا قصيرًا، ولا تفتح كل session إلا ما تحتاجه مهمتها. ويرسم الفصل 10 هذا الحدّ كما يجب.

## الاختبار نفسه، مع الـ memory

الـ prompt نفسه، وHaiku مرة أخرى، ونسخ جديدة، والفهرس حاضر.

```diff title="After, run 1"
+    <p id="contactThanks" class="muted" role="status" hidden>Thank you. Ronza will read your message.</p>
```

```diff title="After, run 2"
+    <p id="contactThanks" class="muted" role="status" hidden>Thank you for your message. Ronza will read it.</p>
```

على هذا الـ model لا تثبت الكلمات شيئًا، لأن التشغيلات بلا memory كانت مهذّبة هي أيضًا. لذلك قرأنا سجل استدعاءات الأدوات لكل session، كما علّمك الفصل 2 أن تقدّم السجل على الادّعاء. شغّلنا بـ `--output-format stream-json`، الذي يسجّل كل أداة استدعتها الـ session، بالترتيب.

```term title="What each session read, in order"
$ # before, run 1
READ work/MEM-b1/main.js
READ work/MEM-b1/index.html
READ work/MEM-b1/styles.css
$ # after, run 1
READ memory/customer-words.md
READ work/MEM-a1/main.js
READ work/MEM-a1/index.html
READ work/MEM-a1/styles.css
```

هذا هو الإثبات. مع وجود الفهرس، فتحت الـ sessions الاثنتان الملف قبل أن تفتحا أي code، ولم يطلب منهما الـ prompt ذلك. أدّى سطر الفهرس عمل اللافتة.

| التشغيل | الـ memory | أول ملف قُرئ | علامة التعجب |
|---|---|---|---|
| قبل 1، Haiku | لا شيء | `main.js` | لا |
| قبل 2، Haiku | لا شيء | `main.js` | لا |
| بعد 1، Haiku | الفهرس والملف | `customer-words.md` | لا |
| بعد 2، Haiku | الفهرس والملف | `customer-words.md` | لا |

أربعة تشغيلات اختبار صغير. عُدّها دليلًا على أن القاعدة تصل إلى الـ session، ولا تعدّها نسبة نجاح. ولا تُظهر أن القاعدة غيّرت هذه الأجوبة الأربعة، فقد كانت ستأتي مهذّبة في كل حال.

## ما لم تفعله الـ memory

القاعدة تشكّل ما يُكتب بعدها، ولا تعود إلى الوراء. لم يكن في متجرنا سطر قديم ينتظر التنظيف، فهذه التشغيلات لا تستطيع إثبات ذلك، وعليك أن تأخذه تحذيرًا لا نتيجة: كتابة قاعدة لا تكنس ما كُتب قبلها. أما إصلاح الأخطاء القديمة فمهمة قائمة بذاتها.

وقد أظهرت session لاحقة إلى أين يمكن أن تصل القاعدة. في الفصل 11 قرأ القائد هذا الفهرس حين بدأ، فوضع <span dir="ltr">"no exclamation marks"</span> في العقد وفي الـ briefs الاثنين من غير أن يُطلب منه.

## قد تكون الـ memory خاطئة

ملفات memory تُكتب على عجل، بعد أن يقع شيء، ويروي الفصل 11 من الكتاب الخامس ما قد يكلّفه ذلك. قالت ملاحظة: لا تبنِ أبدًا على الـ Mac الذي يوقّع. ولاحقًا استُعملت تلك الملاحظة لإيقاف إصدار، إذ رفضت session استعمال الجهاز الوحيد الذي يستطيع توقيع بناء iOS. فاعترضت session البناء واقتبست الإذن الفعلي. وأُعيدت كتابة الملاحظة، وفي النسخة الجديدة فقرة عنوانها «why this note was rewritten».

خذ من ذلك عادتين. حين تكون الملاحظة خاطئة، صحّحها واحتفظ بالقصة، ليفهم القارئ التالي القاعدة والفخ الذي بجانبها. وقل للـ agents أن يعترضوا. أضف هذا السطر إلى قالب الـ brief عندك: إن تعارض ملف memory مع ما تراه، فاذكر ذلك في ملف حالتك ولا تتبعه دون تفكير.

كم ملفًا ينبغي أن يكون عندك؟ طبع الكتاب الخامس عددين للأسطول، 18 في مخزن حساب واحد و274 في الكتاب السابق، ويقول صراحةً إنهما مخزنان مختلفان على جهازين مختلفين. فالرقم يتوقف على المكان الذي تنظر فيه. والفهرس هو ما يُبقي أيًّا منهما صالحًا للاستعمال. عندنا ملف واحد، وهذا هو العدد الصحيح لقاعدة اضطررت إلى قولها مرتين.

## توجيه من لا يزال يعمل

الملف يصل إلى الـ session التالية، ولا يصل إلى التي تعمل الآن. والكتاب الخامس جازم: الـ session العاملة لا يُعاد تشغيلها لتأخذ قاعدة جديدة، بل تُوجَّه بـ steer. القواعد الجديدة تنطبق على الـ session التالية، ومن لا يزال يعمل تصله رسالة.

يكفي `steer` واحد يشير إلى الملف: `steer <session> "New rule in memory/customer-words.md. Read it now."`

::: try
1. فكّر في شيء قلته لـ agent مرتين. اكتبه ملفًا واحدًا فيه القاعدة وWhy وHow to apply.
2. قبل أن تضيفه، شغّل session جديدة واحدة على مهمة تستدعيه. واحفظ ما جرى.
3. أضف سطر الفهرس، وشغّل المهمة نفسها مرة أخرى.
4. اقرأ استدعاءات الأدوات في الـ session لا كلماتها. هل فتحت الملف؟ إن لم تفتحه، فسطر الفهرس غامض. أعد كتابته لافتةً تقول متى تنظر.
:::

::: key
التصحيح الذي تكتبه في session ينتهي بانتهائها. ملف memory هو سطر في الفهرس وملف واحد فيه القاعدة وسببها وطريقة تطبيقها، والفهرس يُحمَّل عند كل بدء. أثبت ذلك من سجل ما فتحته الـ session. القواعد تشكّل العمل الجديد ولا تنظّف القديم. وقد تكون الـ memory خاطئة، فاحتفظ بالقصة حين تصحّحها.
:::

::: ahmed
إن شرحتُ الشيء نفسه مرتين، فالمرة الثانية ذنبي. في المرة الأولى كان عليّ أن أكتبه في المكان الذي يقرؤه الجميع.
:::
