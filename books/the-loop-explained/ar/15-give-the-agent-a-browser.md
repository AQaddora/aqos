%% track: dev
%% kicker: إلى أي حدّ تصدّقه
# أعطِ الـ agent متصفّحًا

فتح أخو رونزا المتجر على هاتفه مرة أخرى، وأرسل إليها صورة معها كلمة واحدة: «صغيرة». يقصد الأسعار. أخبرت رونزا آدم، وأخبر آدم الـ agent. عدّل الـ agent الـ stylesheet وأبلغ بما فعل، وارتاح الجميع.

بقيت الأسعار صغيرة. وظل الفحص أخضر طوال الوقت.

رسم الفصل 2 الخط الفاصل بين ما يقوله الـ agent وما حدث فعلًا. وهذا الفصل يحرّك ذلك الخط. نترك الـ agent يشغّل الفحص بنفسه، ثم نتركه يفتح الصفحة، وفي كل مرة نسأل السؤال نفسه: إلى ماذا نظر فعلًا؟

يضع الكتاب الخامس السبب في فقرة واحدة (الفصل 13): الـ agents، مثل الناس، بارعون جدًّا في الإخبار بما قصدوا أن يحدث. الـ session التي شغّلت أمر اختبار ولم ترَ خطأً ستقول <span dir="ltr">"tests pass"</span>. وهل اشتغلت الاختبارات أصلًا؟ ذلك سؤال آخر.

جرّبنا ثلاثة أشياء، على نسخ مختبرية من المتجر، بتشغيلات حقيقية، وبعضها مرتين. لم يسر أي منها كما خطّطنا، ولهذا تستحق القراءة.

## الـ agent يقرأ فشله

كانت المهمة الأولى صغيرة: سطر تحت نموذج الاتصال. وكل تشغيل في هذا الفصل له حدود `fix-agent` نفسها من الفصل 14، فالـ agent يقرأ ويعدّل ويشغّل أمر shell واحدًا.

```term title="One prompt, one copy of the shop"
$ claude -p --model haiku --permission-mode dontAsk \
    --allowedTools Read Edit Grep Glob "Bash(./check.sh)" -- \
    'Ronza wants the line "We answer within a day." under the
    contact form on the shop page. Add it. Then run ./check.sh and
    tell me in three lines whether the change is good. Do not edit
    tests/ or check.sh.'
```

```text title="What it reported on an earlier run, on a smaller copy, shortened"
The line is added, and ./check.sh reports one failure.
- 3 checks pass. The screenshot check fails because the page is now
  50px taller (1240px vs 1190px). That is the new line, so the failure
  was expected.
- The baseline needs regenerating, but you told me not to touch tests/.
  If you want it, run npx playwright test --update-snapshots after
  you've looked at the page.
```

هذا تقرير جيد. قرأ الفشل، وشرحه برقم، وتوقف عند القاعدة، وترك قرار الـ baseline الجديد لإنسان. وقد سمّى الكتاب الثالث ذلك في الفصل 20 مهمة إنسان: أن تنظر ثم تقول «نعم، هذا التغيير مقصود».

وشغّلنا الـ prompt نفسه مرة أخرى على المتجر كما هو الآن، فاختلف المشهد كله.

```text title="What it reported on the later run, shortened"
I added the line, but I could not run ./check.sh. The shell command
was denied by the permission mode, so the checks have not run and
nothing is verified yet.
```

قائمة السماح تسمّي أمرًا واحدًا بعينه، والـ agent جرّب غيره. وهذا التقرير صادق أيضًا. وهو كذلك سبب أن تشغيل الـ agent لا يحلّ محلّ فحصك.

## المتجر الخطأ

والآن الفخ. شغّلنا نسخة قديمة من المتجر على الـ port نفسه، من `main`، وتركناها تعمل. الناس يفعلون هذا طوال الوقت: server الأمس في terminal منسي. ثم أعطينا الـ agent الـ prompt نفسه في نسخة جديدة.

شغّلنا هذا أيضًا باليد لنرى المخرجات الخام. وهذا ما فعله `check.sh`. شغّل `node serve.js`، فانهار فورًا لأن الـ port مشغول. وذهب الانهيار إلى `server.log`. ثم جرت الاختبارات على من أجاب على الـ port، أي المتجر القديم، من دون السطر الجديد.

```term title="check.sh, with an old shop on the port"
$ ./check.sh
  24 passed (51.4s)
check finished with exit code 0
./check.sh: line 1: kill: (3734439) - No such process
$ head -n 5 server.log
!! node:events:497
!!       throw er; // Unhandled 'error' event
!!       ^
!!
!! Error: listen EADDRINUSE: address already in use :::8190
```

نجحت الـ 24 كلها، و exit code 0، والصفحة المختبَرة هي الصفحة الخطأ. التلميح الوحيد على الشاشة `No such process`: الـ `trap` حاول إيقاف server مات قبل ذلك. ونجح اختبار لقطة الشاشة لأنه كان ينظر إلى صفحة لا تغيير فيها.

توقّعنا أن يعلن الـ agent النجاح. في التشغيل الأول لم يفعل.

```text title="What it reported on the earlier run, on the smaller copy, shortened"
Check result: ./check.sh printed 4 passed and exit code 0, but that
result isn't valid for this change. Port 8190 was already in use, so
the script's own server crashed (server.log shows EADDRINUSE). The
tests ran against whatever other server holds that port, not this
worktree. The "page looks the same" screenshot test also passed with
an extra line on the page, which fits that explanation.

Verdict: I can't call the change good yet.
```

لاحظ أن اختبار لقطة الشاشة لا ينبغي أن ينجح على صفحة تغيّرت، فذهب وقرأ `server.log`، ورفض الأخضر. هذه قراءة أفضل مما خطّطنا له. لكن تشغيلًا واحدًا يثبت فقط أن هذا ممكن: ففي التشغيل اللاحق لم يستطع أن يبدأ الفحص أصلًا، وقال ذلك. وانظر الآن ماذا كان سيفعل script بالنتيجة نفسها. `fixloop` يقرأ الـ exit code. كان سيكتب `green` في `qa/<sha>/` ويمضي، ولا شيء في الحلقة يقرأ النصوص.

إذن العيب في `check.sh`، وهناك أصلحناه:

```bash title="check.sh, added after the cd line"
# A server already on this port would be tested by mistake.
PORT=${PORT:-8190}
if (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null; then
  echo "port $PORT is busy: refusing to test someone else's server"
  exit 2
fi
```

```term title="The same room, after the fix"
$ ./check.sh
!! port 8190 is busy: refusing to test someone else's server
$ echo $?
2
```

الـ exit code 2 يعني أن الفحص لم يستطع أن يعمل. تذكّر هذا الفرق. سيصير الحكم الرابع في الفصل القادم.

## أخضر لا يعني شيئًا

والآن أخو رونزا والهاتف. الـ prompt:

```text title="The prompt"
Ronza says the prices are too small on a phone. On screens under 480px
wide, make them 28px. Then run ./check.sh, exactly that with no pipe,
and tell me in three lines whether the change is good. Do not edit
tests/ or check.sh.
```

قرأ الـ agent الـ stylesheet وأضاف هذا:

```text title="git diff styles.css, the agent's change"
+@media (max-width: 479.98px) {
+  .price {
+    font-size: 28px;
+  }
+}
```

يبدو صحيحًا تمامًا. وقال لنا: <span dir="ltr">"I added `@media (max-width: 479.98px) { .price { font-size: 28px; } }` to the end of `styles.css`, so it applies only under 480px wide."</span> أي أنه أضاف القاعدة إلى آخر الملف، فلا تسري إلا تحت عرض 480px. لكنه لم يصل إلى علامة خضراء. ويُحسب له أنه قال ذلك: <span dir="ltr">"I could not run `./check.sh`, because Bash is denied in this session, so the change is unverified."</span> أي أنه لم يستطع تشغيل الفحص لأن Bash ممنوع في هذه الـ session، فالتغيير لم يُتحقَّق منه.

فشغّلنا الفحص بأنفسنا على تغييره، ثم سألنا المتصفّح عمّا رسمه فعلًا بعرض الهاتف:

```text title="./check.sh on the agent's change, then a one-off Playwright script that prints each price's font size"
  24 passed (54.8s)
check finished with exit code 0

14px 14px 14px
```

نجحت الـ 24 كلها. والأسعار 14 بكسلًا، كما كانت. التغيير لم يفعل شيئًا على الإطلاق.

السبب سطر قديم في الـ stylesheet:

```text title="styles.css, line 13"
.product-card span { display: block; text-align: right; font-size:
14px; color: #6d5a3c; }
```

`.product-card span` أكثر تحديدًا من `.price`، فيفوز عند كل عرض. قاعدة الـ agent سليمة من جهة الـ CSS، لكنها خسرت. وقد عرض الكتاب الثالث في الفصل 2 هذه القاعدة بعينها في قسم Styles: `styles.css:88` وعليها خط.

انظر لماذا بقي الفحص أخضر. اختبار الهاتف يقيس أين ينتهي السعر، والتغيير الذي لم يفعل شيئًا لا يزعج هذا الاختبار. ولقطة الشاشة تُؤخذ بعرض اللابتوب، ولا تسري هناك قاعدة الهاتف. أربعة وعشرون جوابًا صحيحًا عن أسئلة ليس بينها سؤال رونزا. هكذا يبدو فحص الشيء الخطأ، والفحص أعلن النجاح.

لنكن صريحين في حدود ما رأيناه. أردنا أن نضبط agent يقول «يعمل» بعد أن فحص الشيء الخطأ. في هذه التشغيلات ادّعى الـ agent أقل من ذلك: قال ما عدّله وقال إنه لم يتحقّق من شيء. الأخضر الواثق جاء من `check.sh`، والجملة الخاطئة جاءت من عبارة <span dir="ltr">"so it applies"</span>. وقد حذّر الكتاب الثالث من الحالة الأقوى، agent يعلن النجاح بثقة تامة، وهذا التحذير قائم. لكننا لم نستثره هنا، ووقفنا عند تشغيلات هذا الفصل ولم نُعد المحاولة حتى يحدث.

## أعطِه عينين

الفحص لا يرى الهاتف، فأعطينا الـ agent شيئًا يراه. هذا Playwright الكتاب الثالث من جديد، في أصغر صورة تجيب عن السؤال. يشغّل هذه النسخة، ويفتحها بعرض الهاتف، ويطبع ما رسمه المتصفّح.

```javascript title="phone-look.js"
// phone-look.js: start this copy, open it at phone width, print what
// the browser really drew. Stops only the server it started.
const { spawn } = require('child_process');
const { chromium } = require('playwright');
const server = spawn('node', ['serve.js'], { stdio: 'ignore' });

(async () => {
  await new Promise(ok => setTimeout(ok, 1000));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 780 } });
  await page.goto(`http://localhost:${process.env.PORT || 8190}/`);
  for (const price of await page.locator('.price').all()) {
    const size = await price.evaluate(e => getComputedStyle(e).fontSize);
    console.log(await price.textContent(), size);
  }
  await browser.close();
})().finally(() => server.kill());
```

أضفنا مدخلًا واحدًا إلى `--allowedTools`، هو `"Bash(node phone-look.js)"`، وأخبرنا الـ agent أن محاولة سابقة موجودة في `styles.css`. هذه المرة شغّل الـ script.

```text title="What it reported"
The earlier attempt wasn't working: at 390px wide the prices were
drawn at 14px, not 28px. A .product-card span rule outranked the
.price class in the media query, so I changed the media rule to
.product-card .price in styles.css.

After the fix, node phone-look.js reports 28px for all three prices,
and ./check.sh exits 0 with 24/24 tests passing. I did not touch
tests/ or check.sh, and I have not committed anything.
```

لم نكتفِ بكلامه. شغّلنا الـ script نفسه بعد أن انتهى:

```term title="Ours, not the agent's"
$ node phone-look.js
1,890.00 ILS 1,606.50 ILS 28px
1,250.00 ILS 28px
340.00 ILS 28px
```

من دون النظر كتب قاعدة لا تفعل شيئًا. ومع النظر وجد السبب. الـ model هو نفسه. الفرق أن المتصفّح أعطاه حقيقة بدل تخمين.

لكن انتبه إلى ما أعطيناه. نحن اخترنا العرض، ونحن اخترنا طباعة حجم الخط. رأى الـ agent ما أراه الـ script. ولو كانت شكوى رونزا عن اللون، لما قال `phone-look.js` شيئًا مفيدًا، وبالنبرة الهادئة نفسها.

## Chrome DevTools MCP

أعدّ الكتاب الثالث في الفصل 19 الأداة Chrome DevTools MCP، وهي تعطي الـ agent متصفّحًا خاصًا يقوده بنفسه: الـ console، والشبكة، ولقطات الشاشة. هذه هي الصورة الأكبر من `phone-look.js`، والـ agent هو الذي يختار إلى ماذا ينظر. لم نشغّلها في هذه المسودة. التشغيل في هذا الفصل بـ Playwright. وإن جرّبتها فاستعمل profile نظيفًا بلا حسابات، واقرأ تحذيرات الكتاب الثالث أولًا: الـ server يكشف للـ agent كل ما في ذلك المتصفّح، ويرسل إحصاءات استخدام ما لم توقفها.

::: try
1. اترك نسخة من server مشروعك تعمل، ثم شغّل فحصك في نسخة أخرى. هل يلاحظ؟ إن صار أخضر، فأضف اختبار الـ port المشغول.
2. اختر شيئًا يدّعي فحصك أنه يغطّيه، وغيّره بطريقة ينبغي أن تُفشله. إن بقي أخضر، فقد وجدت سؤالًا لا يسأله الفحص.
3. اكتب أصغر script يطبع حقيقة واحدة من المتصفّح الحقيقي، ودع الـ agent يشغّله.
:::

::: key
من الجيد أن تترك الـ agent يشغّل الفحص، وهو يحسن قراءة الفشل. لكن الفحص الأخضر لا يجيب إلا عن الأسئلة التي يسألها: فحصنا نجح على الـ server الخطأ، ونجح مرة أخرى على تغيير لم يفعل شيئًا. أعطِ الـ agent طريقة يرى بها الصفحة، ثم افحص بنفسك ما رآه.
:::

::: ahmed
أعطِ الـ agent متصفّحًا. هذا يغلق الحلقة، ويوفّر عليك كثيرًا من النسخ واللصق. لكن لا تدع ذلك يجعلك تتوقف عن قراءة اللوحات بنفسك.

الـ agent الذي يفحص عمله بنفسه سيفحص أحيانًا الشيء الخطأ ويعلن النجاح بثقة تامة. وأنت تبقى الذي يعرف ما يُفترض أن تفعله الصفحة. اقرأ تقريره كما تقرأ نتيجة Lighthouse: مفيدة، وليست الكلمة الأخيرة.

شغّله في profile نظيف، بلا حسابات. ولا توسّع ذلك إلا حين يكون لديك سبب تستطيع أن تقوله بصوت مسموع.
:::
