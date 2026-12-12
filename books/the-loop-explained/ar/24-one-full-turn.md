%% track: devops
%% kicker: الآلة كلها، مرة واحدة
# دورة كاملة، ومن هنا يبدأ الكتاب الخامس

أرسلت رونزا جملة واحدة من هاتفها.

«من فضلك ضع ساعات العمل تحت نموذج التواصل: من الأحد إلى الخميس، من 9 إلى 5، ومغلق يومي الجمعة والسبت.»

قبل ثلاثة وعشرين فصلًا، كانت هذه الجملة ستذهب إلى نافذة محادثة، وتعود إليها كلمة «done». أما هذه المرة فنسخها آدم إلى brief، كلمة بكلمة، وبدأ المحطة الأولى.

يتتبّع هذا الفصل تلك الجملة في الحلقة كلها، محطة بعد محطة. هي المهمة T9، وكل ما هو مطبوع هنا جاء من تشغيل حقيقي لـ scripts الكتاب الحقيقية على نسخة مختبر من `~/loop`.

ولنكن واضحين في ما كان عليه ذلك التشغيل. بدأ إنسان كل محطة يدويًّا، بأمر واحد لكل محطة، وبالترتيب، لأن جهاز المختبر عندنا لا يُسمح عليه بتشغيل أي cron. وعلى الـ server عندك سيدور `qa-watch` و`deploy-poll` وحدهما، ونحن لم نشغّلهما على هذا النحو. توقّف الـ agent عند ثلاثة طلبات إذن، فقال script صغير من عندنا Yes نيابةً عن آدم. ورونزا شخصية مختلقة، فموافقتها كانت موافقتنا. ومحطة واحدة لم تصل إلى GitHub، وسنقول أيها.

## المهمة

الـ brief من الأجزاء الأربعة نفسها في الفصل 3. والقواعد من الفصلين 8 و23 هي التي شكّلت أسطره الأخيرة.

```markdown title="state/S-RONZA-HOURS-BRIEF.md"
# Brief: S-RONZA-HOURS

## What Ronza wants (her words)
Please put our opening hours under the contact form: Sunday to
Thursday, 9 to 5, closed Friday and Saturday.

## What is known
- The contact form is at the end of main in index.html.
- ./check.sh runs the checks. A change to the page makes the
  screenshot check fail until a person accepts it.

## Standing rules
- Work on this branch. Never merge. Stop at a pushed branch.
- Do not start a server. Do not refresh the baseline. Never kill by
  name.

## What I want back
- A branch pushed.
- Exactly this, as a command, when you finish:
  report result "<what changed, with the commit id>"
```

```term title="The first station"
$ report plan "T9: Ronza's opening hours, one sentence, whole loop"
$ launch S-RONZA-HOURS state/S-RONZA-HOURS-BRIEF.md
submitted after 1 Enter
S-RONZA-HOURS started in ~/loop/work/HOURS
```

## الـ agent

بعد نحو دقيقة توقّفت الـ session، وهذه المرة كان سطر نتيجة ينتظر على الـ lane. نجحت قاعدة الفصل 23. هذا هو السطر، ويستحق أن تقرأه إلى آخره.

```term title="logs/lane.log, wrapped"
13:03 result [S-RONZA-HOURS] Opening hours added under the contact
      form on branch task/hours, commit 0723d38 (pushed). Sunday to
      Thursday, 9 to 5, closed Friday and Saturday. New test
      tests/hours.spec.js passes. check.sh exits 1: only check 4
      (screenshot) fails, as expected for a page change; baseline
      not refreshed, needs a person to accept.
```

يقول السطر إن الفحص أحمر، ويقول لماذا، وعلى من الدور. كان الـ diff ثلاثة ملفات: أربعة أسطر HTML، وسطر CSS واحد، واختبار جديد لم يطلبه أحد.

```text title="git diff origin/main...origin/task/hours, index.html"
+    <section class="hours">
+      <h2>Opening hours</h2>
+      <p>Sunday to Thursday, 9 to 5. Closed Friday and Saturday.</p>
+    </section>
```

## المراجعة

أخذ الـ agent الثاني الـ diff وقرأ الملفات المحيطة به.

```term title="The reader who did not write it"
$ review task/hours
$ echo $?
0
```

```text title="qa/0723d389.../review.md, shortened"
Nothing in the code is wrong. The diff touches only index.html,
styles.css and the new tests/hours.spec.js. ...
- tests/shop.spec.js:66 (the page looks the same as last time) will
  fail on this commit. ... this change cannot ship until qa-verdict
  is PASS or SKIP, which needs a person to accept the new screenshot.
- I could not run check.sh or Playwright because Bash is disabled in
  this session. The test results above are from reading the code
  only.
```

إنه يعرف ما لا يستطيع رؤيته، وقد أخبرنا بما سيحدث بعد ذلك.

## الصور

لا توجد pull requests في المختبر، فقام branch اسمه `pr/31` مقام واحد منها، كما في الفصل 18. ثم دورة واحدة من `qa-watch`، بدأناها يدويًّا.

```term title="One tick, with the stand-ins from Chapters 18 and 19"
$ git push -q origin task/hours:pr/31
$ export GH=fake-gh QA_SOURCE=bare
$ flock -n qa/tick.lock bin/qa-watch
$ tail -n 2 logs/lane.log
13:04 note   [shell] qa-watch: PR 31 0723d389, try 1
13:05 result [shell] PR 31: FAIL, posted for 0723d389
$ cat qa/0723d389.../why
specs did not pass
```

خمسون ثانية، ثم FAIL، على تغيير كان صحيحًا تمامًا. كانت هذه أول لحظة سيئة في الحلقة، وهي صغيرة، لكن أثرها يمتدّ بعيدًا.

قالت رونزا: «مكتوب FAIL. فشل في ماذا؟»

اضطر آدم إلى فتح `specs.log` ليعرف: 25 نجحت، والسطر الأحمر الوحيد كان اللقطة، تطرح السؤال الذي طرحته في الفصل 2. ولم يقل التعليق ذلك. فالـ FAIL الذي يحتاج إلى إنسان والـ FAIL الذي يحتاج إلى إصلاح بدوا متطابقين تمامًا.

فعلت الصور ما لم تستطعه الكلمات. كانت صفحة «بعد» أطول بـ 126 بكسلًا، وفي أسفلها، تحت النموذج، ما طلبته رونزا بكلماتها هي. فوافقت. حدّث آدم الـ baseline على الـ branch، وهذا commit جديد، والـ commit الجديد سؤال جديد.

## المراجعة التي قالت لا

فاشتغل `review` مرة أخرى، وهذه المرة خرج بالرمز 1.

```text title="qa/50f467cd.../review.md, first finding, shortened"
tests/shop.spec.js-snapshots/shop-linux.png: The commit replaces the
screenshot baseline. The brief says "Do not refresh the baseline." ...
The gate that was meant to stop an unreviewed visual change is now
satisfied by this commit. ...
VERDICT: CHANGES
```

تأمّل هذا. القاعدة في الـ brief كانت موجّهة إلى الـ agent. والمراجع لا يستطيع أن يعرف من صنع commit ولماذا، فرأى صورة استُبدلت خلافًا لقاعدة مكتوبة، وقال ذلك. ومن موقعه كان هذا عملًا جيدًا. وكان خطأً أيضًا، لأن هذا الـ commit كان موافقة رونزا. شطب آدم تلك الملاحظة، وكتب ذلك على الـ lane. الخروج بالرمز 1 لا يوقف شيئًا وحده: إنسان يقرؤه ويقرّر، وهذا ما قال الفصل 13 إنه وُجد من أجله.

وقالت الدورة التالية PASS، للصفحة نفسها.

```term title="The second tick"
$ git push -q origin task/hours task/hours:pr/31
$ flock -n qa/tick.lock bin/qa-watch
$ tail -n 1 logs/lane.log
13:07 result [shell] PR 31: PASS, posted for 50f467cd
```

## PASS كاذب، من أداة بديلة

قصة أخرى من المسودة الأولى لهذا الفصل، لأنها كانت قصة جيدة ومن حقك أن تعرف كيف انتهت. استعملت تلك المسودة بديلًا سريعًا عن `qa-shots`. أوقف البديل الـ server الخاص بصورة «قبل» برقم خطأ، فبقيت الصفحة القديمة ممسكة بالـ port، وجرت صورة «بعد» والفحص كلاهما عليها. فقال PASS لـ code لم يظهر على الشاشة قط، وكانت الصورتان بالبايتات نفسها.

أول ما فعلناه بالـ script الحقيقي أن حاولنا تكرار ذلك. تركنا نسخة قديمة من المتجر تعمل على الـ port، وشغّلنا `qa-shots` على T9.

```term title="The real script, with an old server on the port"
$ qa-shots pr/31
!! port 8190 is busy
ERROR
$ echo $?
2
```

لا PASS كاذب. فحص الـ port المشغول في `qa-photo` و`exec` الذي يحفظ رقم الـ process الحقيقي جاءا من الفصلين 15 و17. لكن لا تبالغ في تقدير هذا. هو اختبار واحد، و`qa-photo` ما زال لا يسأل الصفحة أي commit هي، كما يفعل `deploy-poll`. هذا الفحص سيكلّف بضعة أسطر، ولم نكتبه.

## نشرها على الـ pull request

هذه هي الخطوة التي يعد بها غلاف هذا الكتاب، وهي الخطوة التي لم نستطع إكمالها. النشر على pull request يحتاج إلى GitHub الحقيقي. **لم تُشغَّل هذه الخطوة لهذه المسودة.** لم يكن هناك pull request ولا تعليق ولا commit status. نادت الدورتان أعلاه `qa-post 31` الحقيقي، و`fake-gh` مكان `gh`. ذهبت نداءات الـ status إلى ملف، وذهبت الصور إلى branch اسمه `qa-evidence` على الـ bare repository، وذهب التعليق إلى ملف. أما هل تظهر تلك الصور على repository خاص، لرونزا، على هاتفها، فما زال مجهولًا، وهذا الكتاب لا يعد به.

```text title="What fake-gh logged, the last call"
-f state=success -f context=qa -f description=PASS for 50f467cd
```

## إنسان يوقّع

تولّى آدم التوقيع.

```term title="The only step that needs a name"
$ git merge --ff-only origin/task/hours
$ SIGNED_BY=adam git push -q origin main
```

حدّ الكتاب الخامس قائم في نهاية هذا الكتاب أيضًا. الحلقة تقرأ وتختبر وتصوّر وحدها، والإنسان يوقّع الـ merge. ليست استقلالًا بلا إنسان.

## النشر

```term title="One tick of deploy-poll, started by hand"
$ deploy-poll
switched to 50f467cd, pid 4098589
$ curl -s localhost:8290/health
{"commit":"50f467cd5ab917da9d0e2b7b66147ca017d3ae68"}
$ curl -s localhost:8290/ | grep -c 'Opening hours'
1
```

حين سُئلت النسخة التي تعمل أي commit تخدم، سمّت commit رونزا. هذا هو الشرط الثالث من الفصل 21: تُحقِّق منه.

## الدرس

السهم العائد. تركت الدورة مدخلًا مؤرَّخًا في `RULES.md`، وتغييرًا في الـ code، لأن سؤال الفصل 23 له جواب هنا: الآلة تستطيع أن تقول أي مواصفة فشلت.

```diff title="bin/qa-verdict, after the turn"
-[ "$(cat "$Q/specs" 2>/dev/null)" = 0 ] || fail "specs did not pass"
+if [ "$(cat "$Q/specs" 2>/dev/null)" != 0 ]; then
+  fail "specs did not pass"
+  grep -E '^ +tests/.*:[0-9]+:[0-9]+ ' "$Q/specs.log" 2>/dev/null \
+    | sed -E 's/^ +tests.//; s/ [^a-z0-9]*$//' | head -n 3 >> "$Q/why"
+fi
```

```text title="qa/<sha>/why, the same red tree, run again"
specs did not pass
shop.spec.js:64:1 › the page looks the same as last time
```

```markdown title="RULES.md, the newest entry"
## 2026-11-01: FAIL was a question
Words: "It says FAIL. Failed what?" (Ronza)
Failure: on T9, qa-post said "specs did not pass" and nothing more.
The one red spec was the screenshot, waiting for her yes. Adam had
to open specs.log to learn that.
Rule: qa-verdict names the failing specs in why. A red screenshot
alone goes to Ronza, with the pair. Anything else goes to Adam.
Why: a FAIL that needs a person and a FAIL that needs a fix must not
read the same.
```

## الـ lane

هذه الدورة كلها كما سجّلها الـ lane، ملفوفة الأسطر ومحذوفًا منها التاريخ. هذا ما تقرؤه مع قهوتك.

```term title="tail logs/lane.log"
13:01 plan   [shell] T9: Ronza's opening hours, one sentence,
             whole loop
13:02 assign [shell] S-RONZA-HOURS on task/hours: S-RONZA-HOURS
13:03 result [S-RONZA-HOURS] Opening hours added ... check.sh exits
             1: only check 4 (screenshot) fails ...
13:04 result [shell] review of task/hours at 0723d389: approve
13:04 note   [shell] qa-watch: PR 31 0723d389, try 1
13:05 result [shell] PR 31: FAIL, posted for 0723d389
13:06 result [shell] review of task/hours at 50f467cd: changes
             requested
13:07 note   [shell] qa-watch: PR 31 50f467cd, try 1
13:07 result [shell] PR 31: PASS, posted for 50f467cd
13:07 note   [shell] Adam: struck review finding 1 on 50f467cd, the
             baseline was Ronza's yes
13:07 deploy [shell] [staging] shop@50f467cd live, health reports
             this commit
```

جملة واحدة، وست دقائق، وFAIL كان سؤالًا، وملاحظة مراجعة كانت خاطئة، وقاعدة واحدة. وهذان السطران في الوسط هما المقصود. فالـ lane الذي يريك أين تردّدت الحلقة، ومن حسم الأمر، أثمن من lane نظيف. وقد حمل lane الأسطول مرة السطر <span dir="ltr">"CORRECTION ... I was wrong, retracting"</span>، ويسمّيه الفصل 22 من الكتاب الخامس أفضل ما في المشهد.

## ما بنيته، وماذا يسمّيه الأسطول

بنيت الآن نسخة صغيرة مما يصفه الكتاب الخامس. هذا الجدول هو الجسر.

| ما بنيته | ما يسمّيه الأسطول | الكتاب الخامس |
|---|---|---|
| session لها اسم في `tmux` | sprint أو maestro | الفصل 5 |
| `state/S-*-BRIEF.md` | brief، أو handoff | الفصل 9 |
| `bin/launch` | `aq-dispatch` | الفصل 8 |
| `bin/steer` | `aqos-steer` | الفصل 8 |
| `bin/report`، `logs/lane.log` | `aq-report-up`، والـ bus والـ lane | الفصل 10 |
| `M-RONZA` | maestro، وفوق الـ maestros `M-CONTROL` | الفصلان 5 و8 |
| `memory/`، والـ skills | memory وdoctrine وskills | الفصل 11 |
| `bin/review` | الـ PR sweeper وتوقيع الـ maestro | الفصل 12 |
| `bin/fixloop` | الحلقة من الطرف إلى الطرف، بمحاولتين | الفصل 12 |
| `bin/qa-shots`، `bin/qa-verdict` | عُدّة الـ QA، كما هي موثَّقة | الفصل 13 |
| `bin/qa-post` | commit statuses من `fleet-ci` | الفصل 14 |
| `bin/qa-watch` | دورة عُدّة الـ QA، كما هي موثَّقة، و`fleet-ci-watch` | الفصلان 13 و14 |
| `bin/deploy-poll` | poller للنشر التلقائي | الفصل 15 |
| `state/NEEDS-ME.md` | `NEEDS-AHMED.md`، وجدول القرارات | الفصل 17 |
| `bin/guard` | watchdog الـ panes، والـ janitor، والجولة | الفصل 18 |
| `RULES.md` | رؤوس الـ scripts، وdoctrine، وmemory | الفصلان 11 و21 |

## ما لم يكتمل بعد هناك

لا تقرأ ذلك الجدول قائمةً بأشياء منتهية. وصف الكتاب الخامس الأسطول في يوم واحد، 5 أكتوبر 2026، وأبقى شكوكه مطبوعة. فأبقِها في ذهنك وأنت تقرؤه.

| الموضوع | ما يقوله الكتاب الخامس |
|---|---|
| هل يُدمج شيء من تلقاء نفسه | حسب الـ repository، تغيّر مرتين، غير مؤكَّد |
| الـ CI المستضاف بعد 5 أكتوبر | غير معروف |
| بوّابة الـ production من Telegram | بُنيت، 23 اختبارًا، غير موصولة |
| الـ fan-out المكتوب في الـ code | موجود ومختبَر، وليس المسار اليومي |
| آلة الـ QA الخاصة | قُرئ التصميم، والسلوك الحيّ كما هو موثَّق |
| الشبكة بثلاث لغات | كما هي موثَّقة، على lane واحد |
| ترقية 5 أكتوبر | النتيجة غير معروفة، ولم يُبلَّغ عنها |
| الـ watcher الخاص بـ `fleet-ci` | repository واحد موصول ذلك اليوم، والباقي يدويًّا |
| عدد الحسابات في المجموعة | غير مذكور |
| كل رقم | صورة ليوم واحد |

لنظامك أنت قائمة مثلها. وقائمتنا تبدأ بنشر على GitHub لم تقم به هذه المسودة بعد، ودورات cron لم تعمل قط على server حقيقي.

## ما لا تنسخه

ينهي الكتاب الخامس نسخته الصغيرة بثلاثة تحذيرات، وهي تناسب المقام هنا.

**لا تنسخ الحجم.** «في AQOS نحو ستين مهمة مجدولة لأنه واجه نحو ستين مشكلة.» وعندك القليل الذي في هذا الكتاب، وقد تحتاج إلى أقل منه. والأدوات المكتوبة لمشكلات ليست عندك تصير هي المشكلات.

**لا تبدأ بالاستقلالية.** كل صلاحية يملكها agents الأسطول مُنحت بعد فترة من فعل الشيء نفسه بموافقة، ودُوّنت مع حدودها. شغّل الحلقة وعينك عليها فترة. دورتنا الواحدة احتاجت إلى إنسان ثلاث مرات: عند FAIL، وعند ملاحظة مراجعة، وعند التوقيع.

**لا تنسخ الأدوات من دون القاعدة.** `guard` آمن فقط بسبب الجملة التي في رأسه. الجملة هي ما يجب أن تحتفظ به.

## من هنا يبدأ الكتاب الخامس

توقّفت عند server واحد، وحساب واحد، ومتجر واحد، وlane تقرؤه بـ `tail`. هذه هي الحلقة الصغيرة. أما الكتاب الخامس، التالي في السلسلة، فيعرض الحلقة الكبيرة. يبدأ من شخص معه عدة آلات ومشاريع كثيرة، وهاتف، والمحطات الخمس نفسها. والرسالة الصوتية في فصله الثاني هي الجملة التي أرسلتها رونزا، بحجم أكبر.

اقرأه بعد هذا إن أردت أن ترى إلى أين تنمو هذه الأشكال. أو شغّل حلقتك شهرًا أولًا، ثم اقرأه و`RULES.md` الخاص بك إلى جانبك.

::: try
أعطِ حلقتك جملة حقيقية من شخص لا يقرأ الـ code. شغّل كل محطة واحتفظ بالـ lane. وقبل الـ merge، اطلب من ذلك الشخص أن ينظر إلى الصورتين ويقول ما الذي تغيّر. ثم اكتب قاعدة واحدة مما أخطأ. وإن لم يخطئ شيء، فدقّق النظر في الصور.
:::

::: key
جملة واحدة مرّت بالمهمة والـ agent والمراجعة والصور وmerge موقَّع ونشر أثبت الـ commit الخاص به، ثم عادت قاعدة. بدأ إنسان كل محطة، ولم يجرِ النشر على GitHub إلا مقابل بديل. واحتاجت الدورة إلى إنسان عند FAIL كان سؤالًا، وعند ملاحظة مراجعة كانت خاطئة. ما بنيته يقابل الكتاب الخامس سطرًا بسطر، بما فيه من مجاهيل. انسخ القواعد لا الحجم، وأبقِ إنسانًا على الـ merge.
:::

::: ahmed
لا تبنِ نظامي. ابنِ نظامك، ندبة بعد ندبة. ابدأ بـ session واحدة وملف واحد. ويوم يخذلك، اكتب السبب. عندها تكون قد بدأت.
:::
