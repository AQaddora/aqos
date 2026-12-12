%% track: everyone
%% kicker: زميل هادئ، أو رسالة لم يقرأها أحد
# «أُرسلت» لا تعني «وصلت»

غيّرت رونزا رأيها في الصياغة. قالت: «قل له إن السطر يجب أن يقول إن تقييماتنا في استراحة.» كتب آدم ذلك في الـ session بالسطرين من الفصل السابق. أعاد `tmux` القيمة 0. فقال لها إن الأمر تمّ، وذهبا إلى الغداء.

هل تمّ فعلًا؟ في حالة آدم، نعم. لكن عند الأسطول قصة عن هذه اللحظة بالذات.

::: story 24 سبتمبر: 95 ساعة
يرويها الفصل 8 من الكتاب الخامس. نص أُلصق في ست sessions ولم يُرسَل قط. بقي في كل صندوق إدخال، تفصله ضغطة مفتاح واحدة عن أن يصير تعليمة. وواحدة من تلك الـ sessions انتظرت هكذا 95 ساعة. ورأس الـ script يصوغ المشكلة بدقة: <span dir="ltr">"A dispatch that is pasted but not submitted looks identical to a session that is simply idle."</span> أي أن الـ dispatch الملصَق غير المرسَل يطابق تمامًا في شكله session ساكنة لا أكثر.
:::

المشكلة أن `send-keys` يخبرك بأن المفاتيح خرجت. ولا يستطيع أن يخبرك بما حدث لها. يبني هذا الفصل `bin/steer`، وهو إرسال ينظر إلى الشاشة المستقبِلة قبل أن يقول شيئًا، ويكسر ثلاث نسخ من الفحص عن قصد.

## ابدأ من النسخة البدائية

يطبع الفصل 24 من الكتاب الخامس `steer` صغيرًا. يلتقط صورة للشاشة قبل Enter وأخرى بعدها بثلاث ثوانٍ. فإن تطابقتا، فلم يحدث شيء. يسمّيه الكتاب الخامس بدائيًّا عن قصد، ويقول إنه يمسك أكثر الأعطال شيوعًا. فلنبحث عن شيء لا يمسكه.

هناك نوع واحد من الرسائل لا يرسله Enter. في صندوق الإدخال عند Claude Code، إذا انتهى السطر بـ backslash ثم ضغطت Enter جاء سطر جديد. فالرسالة التي تنتهي بـ backslash تبقى في الصندوق. ومسار Windows يفعل ذلك من تلقاء نفسه. أرسلنا واحدة إلى الـ session عندنا بالـ script البدائي.

```term title="The crude steer, with a message ending in a backslash"
$ ~/mini/steer S-RONZA-REVIEWS 'Stop and read the file at C:\shop\'
submitted
$ echo $?
0
```

وهذه شاشة الـ session:

```text title="The bottom of the pane, seconds later"
✻ Churned for 8s · done 10:15 AM
─────────────────────────────────────
❯ Stop and read the file at C:\shop
─────────────────────────────────────
  manual mode on
```

`submitted`، وexit 0، والنص جالس في الصندوق ولا أحد يعمل عليه. لقد غيّر Enter الشاشة فعلًا: ابتلع الـ backslash وحرّك المؤشر. فاختلفت الصورتان، وصدّق الفحص البدائي ذلك. هذا هو عطل الـ 95 ساعة، أعدنا إنتاجه بسطر واحد في اليوم الذي كتبنا فيه هذا.

إذن «الشاشة تحرّكت» لا تكفي. علينا أن نسأل سؤالًا أفضل: **هل صندوق الإدخال فارغ، وهل رسالتي على الشاشة فوقه؟** وهذا يحتاج إلى قراءة الصندوق.

## قراءة الصندوق أصعب مما تبدو

نظرنا إلى الصندوق في الـ CLI الحالي، بايتًا بايتًا، لأن الكتاب الخامس يحذّر مما فيه.

```text title="An empty input box, version 2.1.316"
$ LINE=$(tmux capture-pane -p -t =S-RONZA-REVIEWS: | grep '^❯' | tail -1)
$ printf '%s' "$LINE" | xxd
00000000: e29d afc2 a0                             .....
```

`e2 9d af` هو رمز الـ prompt `❯`. و`c2 a0` هو non-breaking space، حرف يبدو مسافة وليس مسافة. يروي الكتاب الخامس كيف جعل هذا كل صندوق فارغ يُقرأ عالقًا في أداة الأسطول، وهو ما زال موجودًا في 2.1.316. والنمط الذي فيه مسافة عادية لا يطابقه:

```text title="An empty box that does not look empty"
$ printf '%s\n' "$LINE" | grep -c '^❯ $'
0
```

تنبيه واحد، لأننا اختبرناه: `[[:space:]]` في GNU `grep` طابق السطر نفسه على جهازنا، مع أن الكتاب الخامس يقول إن مطابقة الفراغ المعتادة فشلت في script الأسطول. الأدوات تعامل هذا الحرف بطرق مختلفة، فاختبر أدواتك. والـ script عندنا يذكر البايتين صراحة.

المشكلة الثانية أن الصندوق الفارغ كثيرًا ما لا يكون خاليًا. حين يكون Claude Code في حالة انتظار يعرض اقتراحًا رماديًّا بعد الـ prompt. عرض عندنا `Try "fix typecheck errors"`، ولاحقًا `show me the main.js diff`. وبالنسبة إلى `capture-pane` العادي، هذا نص في الصندوق.

```text title="Empty box, then typed text, read with -e and cat -v"
^[[39m❯ ^[[2mTry "fix typecheck errors"^[[0m
^[[39m❯ this text is not sent yet
```

`-e` يُبقي رموز الألوان. و`^[[2m` تعني باهت. فالاقتراح نص باهت، والكتابة الحقيقية ليست كذلك. وفي الفصل 18 من الكتاب الخامس النسخة المخيفة: watchdog مبكر عدّ نص الاقتراح إدخالًا معلَّقًا وضغط عليه Enter. والاقتراح قد يكون أي شيء، ومثاله هناك <span dir="ltr">"merge ... then deploy prod"</span>. أزل النص الباهت قبل أن تقرّر أي شيء.

## الـ script

```bash title="~/loop/bin/steer"
#!/usr/bin/env bash
# usage: steer <session> "<message>"
# exit 0 = submitted, 3 = still pending, 1 = no such session
s="${1:?session}"; msg="${2:?message}"
NBSP=$'\xc2\xa0'; ESC=$'\x1b'

box() {   # the input box now, dim suggestion removed. NO-BOX if none
  tmux capture-pane -e -p -t "=$s:" \
    | sed -E "s/${ESC}\[2m[^${ESC}]*//g; s/${ESC}\[[0-9;]*m//g" \
    | awk 'p ~ /^─/ && /^❯/ { l = $0; n = 1 } { p = $0 }
           END { print n ? l : "NO-BOX" }' \
    | sed -E "s/^❯[ ${NBSP}]*//; s/[ ${NBSP}]+$//"
}

tmux has-session -t "=$s" 2>/dev/null || {
  echo "SEND FAILED: no tmux session '$s'"; tmux ls; exit 1; }

if [ "$(tmux display-message -p -t "=$s:" '#{pane_in_mode}')" = 1 ]; then
  echo "still pending: pane is in copy mode, nothing typed"; exit 3
fi
held="$(box)"
if [ "$held" = NO-BOX ]; then
  echo "still pending: no input box, a dialog is open"; exit 3
elif [ -n "$held" ]; then
  echo "still pending: box already holds: $held"; exit 3
fi

tmux send-keys -t "=$s:" -l "$msg" || exit 1
sleep 1
tries=0
for nudge in "" "" " "; do
  tries=$((tries + 1))
  [ -n "$nudge" ] && tmux send-keys -t "=$s:" -l "$nudge"
  tmux send-keys -t "=$s:" Enter
  sleep 2
  [ -n "$(box)" ] && continue
  # the box is empty: is the message on the screen above it?
  if tmux capture-pane -p -S -200 -t "=$s:" | grep -qF -- "${msg:0:30}"; then
    echo "submitted after $tries Enter"; exit 0
  fi
  echo "still pending: box empty, message not on screen"; exit 3
done
echo "still pending: $(box)"; exit 3
```

الـ script قصير، ولكل سطر فيه سبب. وأغلبها جاء من التشغيلات أدناه.

تجد `box` صندوق الإدخال الحقيقي: سطرًا يبدأ بـ `❯` تحت خط أفقي مباشرة. وتأتي حالات الرفض في الأعلى قبل كتابة أي شيء. ففي قائمة العيوب الأربعة في الكتاب الخامس، كانت إحدى الأدوات تكتب فوق ما في الصندوق أيًّا كان، فيختلط سطر إنسان نصف مكتوب بالـ dispatch، وكان الإصلاح رفض الصندوق المشغول. والدفعات بعد ذلك نسخة أقصر بكثير مما يفعله `aqos-steer` في الأسطول: يعدّد الكتاب الخامس Enter، ثم مسافة يتبعها Enter، ثم رمز مفتاح مختلف، ثم نقطة يتبعها Enter. وفي تشغيلاتنا لم نحتج قط إلى أكثر من Enter ثانٍ، ولم تعمل الدفعة الثالثة ولا مرة.

الـ exit codes هي العقد. كل script لاحق في هذا الكتاب يستدعي `steer` وينظر إليها.

| Exit | المعنى | ما يفعله المستدعي |
|---|---|---|
| 0 | الصندوق فارغ والرسالة على الشاشة | يواصل |
| 3 | ما زالت معلَّقة، للسبب المطبوع | ينظر إلى الـ session. لا يعيد الإرسال أعمى |
| 1 | لا توجد session بهذا الاسم | يصحّح الاسم |

## نكسره عن قصد

**رسالة الـ backslash نفسها.** يمرّرها Enter ثانٍ، ويقول الـ script كم احتاج.

```term title="The failure that fooled the crude version"
$ steer S-RONZA-REVIEWS 'Reply with one word, ok, again. C:\shop\'
submitted after 2 Enter
$ echo $?
0
```

**نص تُرك دون إرسال.** هذا هو شكل عطل الـ 95 ساعة. كتبنا في الصندوق ولم نضغط شيئًا، ثم أرسلنا رسالة ثانية.

```term title="A half-written thought in the box"
$ tmux send-keys -t =S-RONZA-REVIEWS: -l 'half a thought from Ronza'
$ steer S-RONZA-REVIEWS 'Read the status file.'
still pending: box already holds: half a thought from Ronza
$ echo $?
3
```

لم يكتب شيئًا. نصف فكرة رونزا بأمان، وبين يديك exit code يستطيع الـ script أن يتصرّف بناءً عليه.

**اسم خطأ.** يعرض ما هو موجود فعلًا، وهذا ألطف ما يفعله script في تلك اللحظة.

```term title="One letter short"
$ steer S-RONZA-REVIEW 'hello'
SEND FAILED: no tmux session 'S-RONZA-REVIEW'
S-RONZA-OLD: 1 windows (created Sun Nov  1 10:10:53 2026)
S-RONZA-REVIEWS: 1 windows (created Sun Nov  1 10:11:03 2026)
$ echo $?
1
```

تذكّر من الفصل السابق أن `-t S-RONZA-REVIEW` المجرد كان سيطابق بالبادئة.

**نافذة إذن.** توقفت الـ session لتسأل عن أمر، وبينما السؤال مفتوح أرسلنا steer آخر. فكّر فيما قد يحدث دون حارس: يصل نصك إلى قائمة خيارات مرقّمة، وقد يجيب مفتاح شارد عنها بدلًا منك.

```text title="The session, asking"
 Do you want to proceed?
 ❯ 1. Yes
   2. Yes, allow reading from /mnt/c, /c, and /mnt ...
   3. Yes, and switch to auto mode
   4. No
```

أخطأت النسخة الأولى من `box` هنا، ويستحق الخطأ أن تراه. كانت تأخذ آخر سطر يبدأ بـ `❯`. وفي النافذة كان السطر الوحيد من هذا النوع صدى رسالة قديمة في أعلى الشاشة، فرفضت قائلة إن الصندوق يحمل ذلك النص القديم. جواب صحيح لسبب خاطئ. ولو كان الصدى قد خرج من الشاشة لقرأت صندوقًا فارغًا وكتبت داخل النافذة مباشرة. وندبة الكتاب الخامس من الشكل نفسه: watchdog طابق صدى رسالة أُرسلت فعلًا، وظل يكتب `/clear` في الـ session القائدة كل ثماني دقائق. لهذا تطلب `box` الآن خطًّا فوق السطر مباشرة.

```term title="After the fix"
$ steer S-RONZA-REVIEWS 'Ronza says keep going'
still pending: no input box, a dialog is open
$ echo $?
3
```

**وعطل واحد من عندنا، في الاتجاه الآخر.** كان الفحص في النهاية يقارن 40 حرفًا في الأصل. وصلت رسالة الـ backslash ذات الـ 39 حرفًا إلى الـ agent، لكن Claude Code كان قد أزال الـ backslash من الشاشة، ففشلت المقارنة وأبلغ الـ script `still pending: box empty, message not on screen`. كان مخطئًا، وفشل في الاتجاه الآمن. فقصّرنا المقارنة إلى 30 حرفًا. وهي ليست مثالية بعد: إن أعدت إرسال رسالة موجودة على الشاشة أصلًا، فالمقارنة لا تثبت شيئًا. إنها فحص، وليست برهانًا.

## ما لا يعنيه exit 0

أرسلنا صياغة رونزا الجديدة والـ agent مشغول.

```text title="A message sent to a working session"
❯ Ronza says the friendly line must read exactly: Our reviews
  are resting. Please come back soon.
  ctrl+enter to send now
```

قال `steer`: `submitted after 1 Enter`، وكان محقًّا، بمعنى أن النص دخل الطابور وفرغ الصندوق. قرأه الـ agent حين انتهى دوره، وغيّر السطر.

فافصل بين هذه الأمور، كما يفعل الفصل 7 من الكتاب الخامس. فالـ script الذي يلتقط الرسائل هناك يعيد قراءة الشاشة بعد نحو ثلاثين ثانية، لأن رأسه يقول: <span dir="ltr">"A typed message is not an answered one."</span> الإرسال، والتقديم (submitted)، والقراءة، والإنجاز أربعة أحداث مختلفة. `steer` يثبت الثاني. ويبدأ الفصل 7 في الأخيرين.

::: warn
لا تبنِ حلقة تعيد الإرسال عند exit 3. قد تكون الرسالة نصف مرسَلة، وقد تكون الـ session تنتظر إنسانًا. في الأسطول يعيد watchdog الإرسال فعلًا، ضمن حد صارم: النص الذي كان في الـ pane فقط، ولا تعليمة جديدة أبدًا. يبني الفصل 22 النسخة الصغيرة. وحتى ذلك الحين، exit 3 يعني أن إنسانًا ينظر.
:::

::: try
انسخ الـ script، ثم أعد التشغيلات الثلاثة التي تهمّ على نسختك من Claude Code: رسالة تنتهي بـ backslash، ونص متروك في الصندوق، وsteer أثناء سؤال إذن. ثم شغّل `tmux capture-pane -e -p` على session منتظرة وانظر إلى البايتات بعد الـ prompt. إن كان الـ CLI قد تغيّر منذ كُتب هذا الكتاب، فالأفضل أن تعرف ذلك هنا، لا من session انتظرت أربعة أيام.
:::

::: key
`send-keys` يثبت أن المفاتيح خرجت. ولا يثبت أنها وصلت. الإرسال الحقيقي يقرأ الصندوق أولًا، ويرفض صندوقًا فيه نص أو نافذة إذن، ويضغط Enter، ثم ينظر: يجب أن يكون الصندوق فارغًا وأن تكون الرسالة على الشاشة. الصناديق الفارغة تخفي non-breaking space واقتراحًا باهتًا. exit 0 يعني أنها قُدّمت. ولا يعني أنها قُرئت.
:::

::: ahmed
<span dir="ltr">"sent"</span> أخطر كلمة في الأتمتة. الرسالة الملصَقة غير المرسَلة تشبه تمامًا زميلًا هادئًا. تأكّد أن الباب فُتح فعلًا.
:::
