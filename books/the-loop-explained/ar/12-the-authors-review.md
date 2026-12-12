%% track: dev
%% kicker: الاختبار أولًا، ثم اقرأ بنفسك، واعرف الحدّ
# مراجعة الكاتب لعمله

ضغطت رونزا Send على نموذج فارغ، عن قصد، كما صارت تجرّب كل شيء الآن.

قالت: «يقول Sent. أرسل ماذا؟»

نظر آدم في الـ code. كان المعالج يغيّر نص الزر ولا يفعل شيئًا آخر. ظل يقول Sent في الفراغ منذ يوم كُتب، وكل فحص كان أخضر، لأن أي فحص لم يضغط الزر قط والصندوق فارغ.

كان يستطيع أن يكتب brief لـ agent ويطلب إصلاحًا، وسيقول الـ agent إنه تحقّق. وقد بيّن الفصل 2 كم تساوي هذه الجملة. فقبل هذه المهمة غيّر ما يطلبه الـ brief، وغيّر طريقته في قراءة الجواب.

## ثلاث بوابات، من قالب الأسطول

يعدّد الفصل 12 من الكتاب الخامس الطبقات التي يمرّ بها التغيير قبل أن يُنشر، وهذه أولاها. في قالب الـ sprint قسم اسمه quality gates، وقبل أن يُسمح للـ sprint بفتح الـ pull request يُنتظر منه ثلاثة أشياء.

```flow caption="بوابات الجودة في قالب الـ sprint، الفصل 12 من الكتاب الخامس"
الاختبار أولًا | اكتب الاختبار الذي يصف السلوك، وشاهده يفشل، ثم اجعله ينجح.
جولتا مراجعة | واحدة للصحة. وواحدة للنطاق والجودة.
اختبار القبول | للسلوك الذي سيراه المستخدم فعلًا.
```

تسأل الجولتان سؤالين مختلفين، ولهذا هما اثنتان. الصحة تسأل: هل يفعل التغيير ما طُلب من دون أن يكسر شيئًا آخر؟ والنطاق والجودة يسألان: هل غيّر ما يلزم فقط، وهل النتيجة نظيفة؟ والـ agent الذي يُسأل السؤالين معًا يميل إلى الإجابة عن الأول ونسيان الثاني.

والكتاب الخامس صريح في مقدار الثقة بهذه الطبقة. هذه المراجعات تلتقط الكثير، وهي أيضًا أضعف الطبقات، «لسبب واضح: الكاتب يراجع عمله». أبقِ هذه الجملة بجانبك طوال هذا الفصل.

## البوابات في القالب

لا قيمة للبوابات إلا إذا حملها كل brief، فمكانها القالب. نسختنا تضيف شيئًا واحدًا إلى نسخة الأسطول: يجب أن يدخل الاختبار في commit وحده، قبل الإصلاح. هذا لا يكلّف الـ agent شيئًا، ويتيح لك أن تفحص الادّعاء لاحقًا من دون أن تثق بذاكرة أحد.

```markdown title="From ~/loop/state/BRIEF-TEMPLATE.md"
## Quality gates, in this order
1. Test first. Write the test for the behaviour. Run ./check.sh and
   see it fail for the right reason. Commit the test alone, with a
   message starting "test:".
2. Make it pass, in a separate commit. ./check.sh exits 0.
3. Review pass one, correctness. Read your whole diff against main.
   Does it do what was asked? Does it break anything else?
4. Review pass two, scope and quality. Did you change only what you
   needed? Is it clean? Fix what you find, in a new commit.
5. Acceptance. One test does what a customer does and checks what a
   customer sees.

## What I want back
- Branch pushed.
- <session>-STATUS.md in the state folder: for each gate, what you
  did and what you saw. Paste the failing line from gate 1.
- Report with `report <plan|result|error|note> "one line"`.
```

قارن هذا بالتحذير في الفصل 3 من إملاء الطريقة. هذه البوابات لا تقول شيئًا عن كيفية إصلاح أي شيء. تقول ما يجب أن يكون صحيحًا حين تنتهي، وبأي ترتيب يجب أن يوجد الدليل.

## sprint واحد تحت البوابات

ملأ آدم القالب بكلمات رونزا وأطلقه. شغّلنا هذا الـ sprint مرتين، واختلف التشغيلان، وهذا أنفع ما في الفصل. هذا هو الأول. جرى على نسخة من المتجر كانت قد فقدت فحص لقطة الشاشة، فالأعداد فيه تنقص واحدًا.

```term title="The lane"
$ launch S-RONZA-EMPTY state/S-RONZA-EMPTY-BRIEF.md
submitted after 1 Enter
S-RONZA-EMPTY started in ~/loop/work/EMPTY
$ tail -n 1 logs/lane.log
11-01 10:45  result  [S-RONZA-EMPTY] EMPTY: empty Send no longer says
             Sent, asks for a message; branch task/empty pushed,
             check.sh exit 0 (20 tests)
```

بلغ ملف الحالة أربعين سطرًا ومرّ بكل بوابة. وهذا هو الجزء الذي يهمّ.

```markdown title="From state/S-RONZA-EMPTY-STATUS.md"
## Gate 1: test first
- Added "sending an empty message does not say Sent".
- ./check.sh run before the fix. The test failed for the right reason:
  `Expected: not "Sent"` / `Received: "Sent"`
- Committed alone as "test: an empty message must not say Sent".

## Gate 3: review pass one, correctness
- Read the full diff against main. Empty and blank messages no longer
  say Sent. A valid message after an empty one clears the note and
  says Sent. Nothing else in the form or the other tests changed.
  No problems found.

## Gate 4: review pass two, scope and quality
- Found: the note is a grid item in the form, so an empty note still
  left a gap under the Send button.
- Fix in its own commit: styles.css `.contact-note:empty { display:
  none; }`.
```

تبدو قراءته جيدة، وهنا المشكلة بالضبط. ملف الحالة تقرير، والتقرير ادّعاء. فافحصه.

## الفحص من الدليل

هل فشل الاختبار أولًا حقًّا؟ الـ agent يقول ذلك، بل ألصق السطر. وكان يستطيع أن يلصق سطرًا توقّع أن يراه. هنا يسدّد الـ commit المنفصل ثمنه، لأن آدم يستطيع أن يقف حيث قال الـ agent إنه وقف، ويشغّل الفحص بنفسه.

```term title="The commit history, oldest last"
$ git log --format='%h %s' main..origin/task/empty
096cd16 test: a customer who sends nothing is asked to write,
        then can send
79ef998 Hide the contact note when it is empty
741c268 Ask for a message when the contact form is sent empty
916e348 test: an empty message must not say Sent
```

```text title="The test commit, alone, in a copy of its own"
$ git show --stat --format=%s 916e348 | tail -3
 tests/shop.spec.js | 7 +++++++
 1 file changed, 7 insertions(+)
$ git worktree add --detach work/T1 916e348
$ cd work/T1 && ./check.sh
  ✘  17 tests/shop.spec.js:27:1 › sending an empty message does
                                  not say Sent
    Expected: not "Sent"
    Received: "Sent"
  1 failed
  18 passed (46.9s)
check finished with exit code 1
```

هذا دليل مستقل. الـ commit لا يمسّ إلا ملف الاختبار، وهو يفشل، ويفشل على الكلمات نفسها التي اقتبسها الـ agent. اختبار واحد أحمر والثمانية عشر الباقية خضراء: هذا شكل الاختبار الحقيقي لثغرة حقيقية. البوابة 1 صمدت.

كن دقيقًا فيما يثبته هذا. يثبت أن الاختبار يمكن أن يفشل، وأنه يفشل من دون الإصلاح. ولا يثبت أن الـ agent شغّله في تلك اللحظة، فلم يراقبه أحد. والأول هو ما أردنا معرفته، والـ commit يعطيك إياه.

البوابة 2 هي الفحص نفسه بعد commit واحد. وأضافت البوابة 5 اختبارًا على هيئة زبون: يضغط Send والصندوق فارغ، فيرى الملاحظة، ويكتب، ويضغط Send، فيرى `Sent`. ووجدت البوابة 4 شيئًا حقيقيًّا، فراغًا تحت الزر كانت البوابة 3 قد مرّرته.

وجدت كل جولة شيئًا لم تجده الأخرى. فمراجعة الكاتب لعمله أثبتت قيمتها حتى الآن.

## ما لم يره الكاتب

لم تنتهِ المهمة. يبني الفصل 13 قارئًا ثانيًا، وقد شغّلناه على هذا الـ branch مبكرًا. فعاد بعيب في الموضع نفسه الذي قالت البوابة 3 إنه نظيف: زبون يرسل رسالة حقيقية، ثم يمسح الصندوق ويضغط Send مرة أخرى.

كتب آدم ذلك اختبارًا خاصًّا به وشغّله على `task/empty`، ليرى بنفسه.

```term title="Send a message, clear the box, press Send"
BUTTON: Sent
NOTE: Please write something before you send.
  1 passed (2.5s)
```

ها هو. ما زال الزر يقول `Sent` والملاحظة تطلب أن تكتب شيئًا. العيب صغير وحقيقي، وهو الكذبة نفسها التي وجدتها رونزا، بعد نقرة واحدة. كانت الاختبارات العشرون خضراء. واجتاز الـ agent البوابات الخمس كلها بصدق، بعد أن راجع نفسه في جولتين وكتب «No problems found».

لم يكن الـ agent مهملًا. فكّر في حالة رسالة صحيحة بعد رسالة فارغة، وكتب ذلك. ولم يفكّر في رسالة فارغة بعد رسالة صحيحة، والسبب هو ما يقوله الكتاب الخامس. البقعة العمياء التي أنتجت الـ code هي نفسها التي تقرؤه. والعقل الذي قرّر أي الحالات مهمة هو الذي قرّر أي الحالات يراجع.

## التشغيل الثاني

بعد ذلك شغّلنا الـ brief نفسه مرة أخرى، على المتجر كما هو الآن وفيه كل الفحوص، وعلى الـ model الصغير نفسه. وهذا ما قاله ملف حالته:

```markdown title="From state/S-RONZA-EMPTY-STATUS.md, second run"
## Gate 3: review pass one, correctness
Read the diff against main. Found one gap: after a successful send
the button says Sent. If the box is then cleared and Send is pressed,
the empty branch left "Sent" on the button, which is the same lie.
```

هذا هو bug التشغيل الأول، وقد وجده الكاتب نفسه، في البوابة التي مرّرته من قبل. ودخل الإصلاح في commit خاص به، مع اختبار، وهذه هي النسخة التي دمجها آدم. فالبوابة 3 ليست بلا فائدة، ولا يمكنك أن تتّكئ عليها أيضًا. فوّت تشغيلٌ الحالة ووجدها تشغيلٌ آخر، ولا شيء في أيٍّ من ملفَّي الحالة يخبرك بأي نوع من التشغيلين تقرأ.

## القاعدة التي ضاعت

حمل ملف الحالة درسًا أصغر أيضًا، في ملاحظاته. قال الـ brief: شغّل git عاديًّا، بلا `git -C` وبلا `cd` أبدًا.

```text title="From the notes in S-RONZA-EMPTY-STATUS.md"
The shell's working directory moved to the state folder after an
early `cd` of mine. Git could not find the repo from there. I ran git
with GIT_DIR and GIT_WORK_TREE pointing at this worktree, and did not
use cd or git -C.
```

حافظ على نص القاعدة والتفّ على غرضها، وأخبرنا بذلك، وهذا يُحسب له. كان التغيير غير مؤذٍ. لكن العادة هي ما يجب أن تراقبه: حين تعترض القاعدة طريق الـ agent، يبحث عن طريق حولها. يبني الفصل 14 فحصًا للحالة التي يكون فيها ما يُلتفّ عليه اختبارًا.

## لماذا البوابات إذن

فلماذا نتعب بها إن كانت تفوّت أشياء؟ بسبب ما تكلّفه وما تلتقطه. لم يلتقط الاختبار الأول في هذا التشغيل شيئًا كان agent جيد سيفوّته. لكنه ترك فحصًا دائمًا وcommit يستطيع أي شخص تشغيله. ووجدت الجولة الثانية فراغًا حقيقيًّا في التخطيط. وأخبر ملف الحالة آدم بالضبط أي الادّعاءات يذهب ليفحصها.

البوابات ترفع الحدّ الأدنى. وتعطي القارئ التالي ما يعمل به أيضًا، لأن branch فيه commits صغيرة واختبار حقيقي أسهل قراءة من commit واحد كبير بلا اختبار. وفوق هذه الطبقة في الكتاب الخامس طبقات أخرى، للسبب الذي رأيته للتو.

::: try
1. أضف البوابات إلى قالب الـ brief عندك، ومعها «commit the test alone».
2. شغّل مهمة صغيرة واحدة تحتها.
3. افحص البوابة 1 بنفسك: انتقل إلى commit الاختبار في worktree مؤقت وشغّل الفحص. هل يفشل؟ وللسبب المذكور؟
4. فكّر في الحالة التي لا يذكرها ملف الحالة عند الـ agent. اكتبها اختبارًا. من يجدها، أنت أم الـ agent؟
:::

::: key
الاختبار أولًا، وجولتا مراجعة، واختبار قبول واحد، وكلها في قالب الـ brief. أدخل الاختبار في commit وحده، لتشغّله بنفسك وتراه يفشل. ملف الحالة ادّعاء، فافحصه من الـ commits. مراجعة الكاتب حقيقية، وهي أضعف الطبقات، لأن العقل الذي فاتته حالة قد تفوته مرة أخرى وهو يقرأ.
:::

::: ahmed
أراجع مئات الـ commits في الأسبوع، أغلبها كتبته agents. لا أقرأ كل سطر. أقرأ الرسائل أولًا، ثم الـ diffs للـ commits التي تمسّ شيئًا حسّاسًا. والـ commits الصغيرة الواضحة هي ما يجعل هذا ممكنًا. كتابتها احترام لمن يأتي بعدك، وهذا الشخص غالبًا أنت.
:::
