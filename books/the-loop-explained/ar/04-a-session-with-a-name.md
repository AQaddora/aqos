%% track: everyone
%% kicker: الاسم هو العنوان
# session لها اسم

بدأ آدم المهمة على اللابتوب، ثم تذكّر أن عنده قطارًا. نظر إلى الـ terminal وهو في منتصف العمل، ثم إلى غطاء اللابتوب.

`claude -p` يسأل مرة وينتهي. كان ذلك كافيًا لسطر نص واحد. أما العمل الأكبر فيحتاج إلى agent تعود إلى الحديث معه، ويواصل حين تبتعد، ويستطيع script أن يجده.

أعطاك الفصل 18 من الكتاب الأول الأداة. `tmux` يُبقي الـ terminal حيًّا بعد أن تتركه. ويضيف هذا الفصل ما تعلّمه الأسطول عن استعماله مع الـ agents، ومعظم ذلك يتسع في ثلاث عادات صغيرة: اسم دقيق، ونص حرفي، وEnter مفتاح مستقل.

## لماذا الاسم

يصف الفصل 5 من الكتاب الخامس كل agent في الأسطول بأنه الشيء نفسه في داخله: process لـ Claude Code في session من `tmux` لها اسم. يستطيع أي script أن يكتب داخل session باسمها بـ `tmux send-keys`، وأن يقرأ شاشتها باسمها بـ `tmux capture-pane`. ويسمّي الكتاب الخامس هذين الفعلين اللذين بُنيت منهما الـ dispatch والـ watchdogs وأزرار القرارات.

تتبع الأسماء نمطًا صارمًا، فالاسم يخبرك بما تنظر إليه. ونأخذ منها اثنين.

| الاسم | النوع | معناه هنا |
|---|---|---|
| `S-RONZA-<TOPIC>` | sprint | مهمة واحدة. يولد مع brief وينتهي عند pull request |
| `M-RONZA` | قائد | يصل في الفصل 11 |

فـ `S-RONZA-REVIEWS` هو sprint، لرونزا، عن التقييمات.

::: analogy
يتخيّل الكتاب الخامس عمارة تبقى أضواء غرفها مشتعلة بعد أن تخرج منها. على باب كل غرفة اسم. تستطيع أن تدسّ ورقة تحت أي باب دون أن تدخل، وتستطيع أن تنظر من النافذة لترى ما على المكتب. `send-keys` هو الورقة. و`capture-pane` هو النافذة.
:::

## الفخ في الاسم

قبل أن نبدأ أي شيء مهم، انظر كيف يجد `tmux` الـ session، لأن طريقته ليست ما تتوقعه.

لنفترض أن عندك session قديمة مهملة اسمها `S-RONZA-OLD`، فيها shell عادي. وأنت تقصد session اسمها `S-RONZA`، وهي غير موجودة. هذا ما حدث حين جرّبنا.

```term title="Only S-RONZA-OLD exists"
$ tmux ls
S-RONZA-OLD: 1 windows (created Sun Nov  1 10:10:53 2026)
$ tmux has-session -t S-RONZA
$ echo $?
0
$ tmux send-keys -t S-RONZA 'echo this was meant for S-RONZA' Enter
$ echo $?
0
$ tmux capture-pane -p -t =S-RONZA-OLD:
$ echo this was meant for S-RONZA
this was meant for S-RONZA
```

الـ session التي طلبتها غير موجودة، و`tmux` أبلغ عن نجاح مرتين. طابق بداية الاسم، فوجد قريبة لها، وسلّم رسالتك إلى الغرفة الخطأ.

يروي الفصل 7 من الكتاب الخامس كيف لدغ هذا الأسطول: لو اختفت `M-CONTROL`، لوجد `tmux` session مؤرشفة قريبة الاسم وكتب داخلها. والإصلاح حرف واحد. علامة `=` قبل الاسم تطلب مطابقة تامة: هذه بعينها أو لا شيء.

```term title="The same address, exactly"
$ tmux has-session -t =S-RONZA
can't find session: S-RONZA
$ echo $?
1
```

exit code يساوي 1. هذا ما تريده من الـ script: فشل يقول إنه فشل.

تفصيلان وجدناهما بالتشغيل. في `tmux` 3.4 تكفي صيغة `=` وحدها مع `has-session`، لكن `send-keys` يحتاج إلى نقطتين بعد الاسم، ودونهما تحصل على خطأ لا يشرح نفسه.

```term title="send-keys wants the colon"
$ tmux send-keys -t =S-RONZA-OLD 'echo a' Enter
can't find pane: =S-RONZA-OLD
$ tmux send-keys -t =S-RONZA-OLD: 'echo b' Enter
$ echo $?
0
```

النقطتان تقولان إن الاسم session وإنك تقصد نافذتها الحالية. ومطابقة البادئة ليست ثابتة أصلًا: حين صارت هناك session ثانية مطابقة، توقف `-t S-RONZA` عن العمل وطبع `can't find session`، لأن اثنتين من الـ sessions صارتا تبدآن بهذه البادئة. فقد ينجح السطر نفسه يوم الاثنين ويفشل يوم الثلاثاء، بحسب ما يعمل غيره. استعمل `=name:` دائمًا.

## النص نص

العادة الثانية تخص ما يفعله `send-keys` بالكلمات التي تعطيها له. إنه يأخذ كل argument ويسأل: هل هذا اسم مفتاح؟ ولذلك يختلف عمل هذين السطرين.

```term title="A word as its own argument is a key"
$ tmux send-keys -t =S-RONZA-OLD: 'echo press' Enter ' now' Enter
```

على الشاشة شغّل ذلك `echo press`، ثم حاول تشغيل أمر اسمه `now`. فـ `Enter` الأولى ضغطت المفتاح.

```text title="What the pane showed"
$ echo press
press
$  now
bash: now: command not found
```

يسجّل الكتاب الخامس تعليمات قُطعت في منتصفها بهذه الطريقة، في عيب أُصلح في 24 سبتمبر. وعلى `tmux` 3.4 عندنا، كانت الكلمة آمنة داخل argument أطول بين علامتي اقتباس: `'echo press Enter now'` طبع الجملة كاملة. والخطر الذي استطعنا إعادة إنتاجه هو رسالة تساوي اسم مفتاح بالضبط، أو رسالة يقسمها الـ shell إلى arguments منفصلة.

الخيار `-l` ينهي السؤال. معناه literal، أي حرفيًّا: هذه حروف، وليس فيها مفتاح.

```term title="With -l, Enter is five letters"
$ tmux send-keys -t =S-RONZA-OLD: -l 'Enter'
```

أظهرت الشاشة كلمة `Enter` مكتوبة لا مضغوطة. إذن: أرسل النص بـ `-l`، واضغط Enter في أمر منفصل. ويعطي الفصل 24 من الكتاب الخامس السطرين نفسيهما للسبب نفسه.

## تشغيل الـ session

والآن الشيء الحقيقي. T2 هي مهمة التقييمات، والـ brief في `state/`. نضيف الأمر الواحد الذي بيّن الفصل السابق أن علينا السماح به، وقاعدة دائمة واحدة إلى الـ brief: حين ينتهي تغيير الصفحة، توقّف وانتظر، لأن رونزا تنظر إليه قبل أن يحدث أي شيء آخر.

```term title="Start the room"
$ cd ~/loop/shop
$ tmux new-session -d -s S-RONZA-REVIEWS -x 100 -y 30
$ tmux send-keys -t =S-RONZA-REVIEWS: -l "claude \
    --permission-mode manual --add-dir ~/loop/state \
    --allowedTools 'Read Edit Write Glob Grep \
    Bash(./check.sh) Bash(REVIEWS_DOWN=1 ./check.sh)'"
$ tmux send-keys -t =S-RONZA-REVIEWS: Enter
```

`-d` يشغّلها دون أن يتصل بها. و`-x` و`-y` يثبّتان حجم الشاشة، ليبقى ما تقرؤه الـ scripts لاحقًا متوقعًا. شغّله سطرًا واحدًا، وقد لففناه هنا ليتسع للصفحة.

انظر قبل أن ترسل أي شيء. لم نفعل ذلك في المرة الأولى، وكنا محظوظين.

### أمران في الشاشة الأولى

في أول مرة يُفتح فيها Claude Code في مجلد، يسألك هل تثق بهذا المجلد. يعرض خيارين والمؤشر على الأول، والأول هو `No, exit`. فالـ script الذي يبدأ session ويضغط Enter سيُخرج الـ agent. والـ script الذي لا يضغط شيئًا سيتركه جالسًا عند السؤال إلى الأبد، هادئًا تمامًا في مظهره. ضغطنا <kbd>Down</kbd> ثم <kbd>Enter</kbd>، بأيدينا، مرة واحدة، لمجلد صنعناه بأنفسنا.

الأمر الثاني أسوأ، وهو عطلنا نحن في مختبر هذا الكتاب.

```text title="The bottom line of our first attempt"
  bypass permissions on (shift+tab to cycle)
```

كنا قد كتبنا `claude` في الـ session، فإذا على الشاشة session كل فحوص الأذونات فيها معطّلة. اجتمع أمران. الـ pane الجديد في `tmux` يبدأ login shell جديدًا، فلم يكن فيه الـ `PATH` الذي ضبطناه، فوجد `claude` البرنامج العادي لا الـ wrapper الآمن عندنا. وكانت إعدادات المستخدم على ذلك الجهاز تجعل الـ bypass هو الوضع الافتراضي.

لم نكن قد أرسلنا إليها شيئًا. أوقفناها برقم الـ process وبدأنا من جديد عبر المسار الكامل للـ wrapper. وفي المحاولة التالية قال السطر `auto mode on`، وهذا أيضًا ليس ما أردنا تعليمه، فأوقفناها كذلك وسمّينا الوضع بأنفسنا.

```text title="The bottom line we wanted"
  manual mode on
```

جهازك سيختلف. لكن القاعدة لا تختلف: **اقرأ سطر الوضع قبل أن ترسل الرسالة الأولى**. إنه السطر الأخير في الشاشة، ولا يكلّفك إلا ثانية، ويخبرك بما يحق للـ agent فعله. لا تثق بأن بيئتك ستنتقل إلى الـ pane. اذكر الوضع في سطر الأوامر، وأعطِ المسار الكامل إن كنت تستعمل wrapper.

## سطر واحد يشير إلى الـ brief

في الفصل 9 من الكتاب الخامس القاعدة: التعليمة تُحفظ في ملف، والـ session يُرسَل إليها سطر واحد يشير إلى الملف. الـ session هي العامل. والملف هو المهمة.

```term title="The whole first instruction"
$ B=~/loop/state/S-RONZA-REVIEWS-BRIEF.md
$ tmux send-keys -t =S-RONZA-REVIEWS: -l "Read $B and begin."
$ tmux send-keys -t =S-RONZA-REVIEWS: Enter
```

ثم تركناها. لم يتصل بالـ session أي client في أي لحظة من هذا التشغيل.

```term title="Is anyone watching?"
$ tmux list-clients | wc -l
0
```

لتنظر إلى الداخل، لا تحتاج أن تتصل. استعمل النافذة:

```text title="tmux capture-pane -p -t =S-RONZA-REVIEWS: (trimmed)"
❯ Read ~/loop/state/S-RONZA-REVIEWS-BRIEF.md and begin.

  Inspecting reviews data, tests, and config
  ⎿  $ cat api/reviews.json; echo; find tests -type f; ...

✻ Transfiguring… (12s · ↓ 713 tokens · thinking)
─────────────────────────────────────
❯
─────────────────────────────────────
  manual mode on · esc to interrupt
```

الكلمة بجانب مؤشر الدوران زخرفة تتغيّر باستمرار. ولتقرأها بنفسك براحة، استعمل `tmux attach -t =S-RONZA-REVIEWS` واخرج بـ <kbd>Ctrl</kbd>+<kbd>B</kbd> ثم <kbd>D</kbd>، كما بيّن الكتاب الأول.

بعد نحو دقيقة، ولا أحد متصل، كانت الـ session قد أضافت القسم، وشغّلت `./check.sh`، وتوقفت حيث قال لها الـ brief، تنتظر رونزا. وقدّمت تقريرها بأجزاء الـ brief الثلاثة وقالت صراحة ما تركته.

```text title="Part of its report"
I did not run the REVIEWS_DOWN=1 case, so the failure path is
checked by reading the code only.
```

كنا قد سمحنا بذلك الأمر خصيصًا، ومع ذلك لم تشغّله. السماح بالشيء لا يعني إنجازه. قال الـ agent الحقيقة، وصارت في الـ brief ثغرة سنغلقها في الفصل 6.

## حين تنتهي الـ session

ستصير عندك الآن sessions تبقى موجودة. يسجّل الكتاب الخامس قاعدة واحدة بشأنها، موسومة بأنها مطلقة في عقيدة الأسطول: لا `tmux kill-session` أبدًا. فقد تحمل الـ session عملًا لا يوجد في أي مكان آخر. وفي الـ session عندنا تغيير بلا commit في الـ working tree ومحادثة عنه، فالقاعدة تنطبق الآن.

لا تنظّف لتشعر بالترتيب. افحص أولًا: هل العمل في commit ومدفوع بـ push؟ ثم دع الـ session تنتهي بأن تطلب منها ذلك، أو بكتابة `/exit`. وحين يجب إيقاف شيء، اطلب رقم الـ process بالأمر `tmux display-message -p -t =NAME: '#{pane_pid}'` وأوقف ذلك الرقم، وهو وحده. وقد قال الكتاب الثالث لماذا. وهذا الرقم هو الـ shell الذي في الـ pane، والـ shell التفاعلي يتجاهل `kill` العادي، كما اكتشفنا، فأرسل إليه `kill -HUP`.

::: try
اصنع في `tmux` اثنتين من الـ sessions المؤقتة، `TEST-ONE-OLD` و`TEST-TWO`. شغّل `tmux has-session -t TEST-ONE` واقرأ الـ exit code. ثم أضف `=` وشغّله مرة أخرى. ثم ابدأ الـ agent في session على مشروع صغير، وقبل أن ترسل شيئًا اقرأ بصوت عالٍ السطر الأخير من شاشته. إن لم يقل ما توقعته، فاعرف السبب قبل أن تكمل.
:::

::: key
الـ session هي agent في غرفة `tmux` لها اسم. خاطبها بالصيغة `=NAME:`، لأن الاسم المجرد يطابق بالبادئة وقد يصل إلى الغرفة الخطأ. أرسل النص بـ `-l`، وEnter مفتاحًا منفصلًا. اقرأ سطر الوضع قبل الرسالة الأولى. أرسل سطرًا واحدًا يشير إلى الـ brief، وامضِ.
:::

::: ahmed
كسرتُ هذه القاعدة مرة، و session كان فيها عمل جارٍ هي التي دفعت الثمن. منذ ذلك اليوم وهي مكتوبة بحروف كبيرة في ثلاثة مواضع. إن لم تكن متأكدًا أن الـ session انتهت، فهي لم تنتهِ.
:::
