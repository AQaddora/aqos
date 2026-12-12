%% track: devops
%% kicker: حارس واحد، وفعل واحد آمن
# الحارس الليلي

نظر آدم إلى هاتفه صباح الثلاثاء، فوجد الـ lane قد توقّف عند 23:40 من الليلة السابقة. لا أحمر، ولا خطأ. لا شيء.

فتح الـ session. في صندوق الإدخال كان السطر الذي كتبه الـ script الخاص به عند 23:40، كاملًا وصحيحًا، ولم يُرسَل. تسع ساعات والـ agent ينتظر Enter لم يضغطه أحد.

بنى الفصل 5 الأداة `steer` لتلتقط هذا لحظة الإرسال. لكن الـ script قد يموت بين الكتابة والتحقق، وقد يترك إنسان جملته في منتصفها ويمضي، وقد تصمت session لأسباب لم يرها أي مرسِل. والكتاب الخامس يقولها بوضوح: من الخارج، العالقة والخاملة صورة واحدة.

لهذا تحتاج الحلقة إلى من يطوف بالبناية ليلًا.

::: analogy
الحارس الليلي يطوف وفي يده قائمة تفقّد. هل يجيب كل باب؟ هل يقف أحدهم عند باب وفي يده ورقة لم يأخذها أحد؟ هل امتلأ المخزن؟ له أن يعيد إشعال مصباح انطفأ. وليس له أن يرمي شيئًا لم يتيقّن أنه قمامة. وليس له أبدًا أن يهدم غرفة. هذه صورة الكتاب الخامس، ولحارسنا المهام نفسها بحجم أصغر.
:::

## الحقائق مجانية

القرار الأول في التصميم هو مادة الحارس نفسه. يروي الكتاب الخامس عن تصميم سابق كان يوقظ الـ agents كل ساعة ليلقوا نظرة. في 3 أغسطس استنزف الـ tokens بلا فائدة، والقاعدة التي خرجت من ذلك تستحق أن تُحفظ:

> الحقائق مجانية، والـ agents لا تُنفَق إلا حين يوجد ما يُقرَّر.

لذلك `bin/guard` مكتوب بالـ shell، ولا ينادي أي نموذج. تستطيع تشغيله طوال الليل على حساب نفد رصيده.

القرار الثاني هو مقدار سلطته. الـ watchdog الذي يضغط المفاتيح قد يؤذي أذى حقيقيًا، وفي الكتاب الخامس ندبتان تشهدان بذلك.

::: story الاقتراح الذي كاد يمرّ
حين يكون صندوق الإدخال فارغًا، يعرض Claude Code اقتراحًا باهتًا رماديًا لما قد تكتبه بعد ذلك. نسخة مبكرة من watchdog الأسطول عدّت كل نصّ بعد رمز الـ prompt إدخالًا معلَّقًا وضغطت عليه Enter. والاقتراح قد يكون أي شيء، مثلًا <span dir="ltr">"merge ... then deploy prod"</span>. ونسخة مبكرة أخرى طابقت صدى رسالة أُرسلت من قبل، فظنّتها معلَّقة، وكتبت `/clear` من جديد في session التحكّم، كل ثماني دقائق. كانت تمحو ذاكرة الـ session القائدة بمؤقّت.
:::

يحمل رأس الـ watchdog الآن حدّه: <span dir="ltr">"It only ever re-sends text the pane already held. It never invents an instruction."</span> أي أنه لا يعيد إرسال شيء سوى نص كان في الـ pane أصلًا، ولا يخترع تعليمة أبدًا. وإن كان النص المعلَّق عدة أسطر تركه لإنسان، فربما كان أحدهم في منتصف الكتابة.

هذه حدودنا نحن أيضًا. فبدأنا بالنظر إلى ما يحمله pane حقيقي.

## قراءة الصندوق

شغّلنا sessions حقيقية من Claude Code بالإصدار 2.1.316 في `tmux` server خاص، ونظرنا إلى البايتات الخام بـ `capture-pane -e`، الذي يُبقي رموز الألوان، ومررناها عبر `cat -v` لتظهر الأجزاء الخفية. هذا صندوق فارغ، كما يقرؤه إنسان، ثم كما هو في الحقيقة.

```term title="An empty box, nothing typed, trimmed to the one line"
$ tmux capture-pane -p -t =S-RONZA-QUIET:
> Try "fix lint errors"
$ tmux capture-pane -e -p -t =S-RONZA-QUIET: | cat -v
^[[39mM-bM-^]M-/M-BM- ^[[2mTry "fix lint errors"^[[0m
```

لم يكتب أحد `fix lint errors`. السطر الأول هو فخ الكتاب الخامس بعينه: نص عادي بعد رمز الـ prompt. (نعرض هنا رمز الـ prompt بالشكل `>` لنبقى ضمن مجموعة الأحرف في هذا الكتاب. وهو في الحقيقة chevron سميك، U+276F.) أما السطر الثاني فيقول الحقيقة في ثلاث قطع صغيرة.

`M-bM-^]M-/` هو رمز الـ prompt. و`M-BM-` مع المسافة التي بعده مسافة لا تنكسر (non-breaking space)، وهي التفصيلة نفسها التي مرّت في الفصل 5. و`^[[2m` معناه باهت. والنص الباهت كلام البرنامج، لم يقصده أحد. والآن الصندوق نفسه وفيه نص حقيقي ينتظر، ثم صدى رسالة أُرسلت من قبل:

```term title="Text waiting, then an old message on the screen"
# text waiting in the box
^[[39mM-bM-^]M-/M-BM- Reply with the one word: received
# the same words later, as history above the box
^[[38;5;246m^[[48;5;237mM-bM-^]M-/ ^[[38;5;231mReply with the one wo
```

لا رمز باهت في الأول، فهو حقيقي. والثاني يبدو للعين السطر نفسه، لكن فيه مسافة عادية في موضع المسافة التي لا تنكسر في الصندوق. فمطابقة رمز الـ prompt متبوعًا بتلك المسافة بالذات تستبعد ندبتي الكتاب الخامس معًا.

وظهر هنا شيء آخر، بالطريقة الصعبة. أول ثلاث sessions عندنا فُتحت على سؤال الثقة بالمجلد، والمؤشّر واقف على `No, exit`. ضغطنا Enter، فخرجت الثلاث كلها. والحارس الذي يضغط Enter على أي شيء أمامه رمز الـ prompt كان سيفعل الشيء نفسه عند الثالثة فجرًا.

كل هذا ما طبعه الإصدار 2.1.316. قد يرسم الإصدار التالي صندوقه رسمًا آخر، فلن يرى الحارس شيئًا معلَّقًا ولن يضغط شيئًا. وهذا هو الفشل الذي تريده: يصمت ولا يؤذي. تحقّق من إصدارك بالأمرين نفسيهما.

## الحارس

```bash title="bin/guard"
#!/usr/bin/env bash
# guard: one sweep of the sessions. Shell only, no model calls.
# It may repeat what a pane already held. It never invents an
# instruction, and it never kills a session.
set -u
LOOP="${LOOP:-$HOME/loop}"
MARKS="$LOOP/state/guard"; mkdir -p "$MARKS"
IDLE_MIN="${IDLE_MIN:-120}"; DISK_MAX="${DISK_MAX:-85}"
BOX=$'\xe2\x9d\xaf\xc2\xa0'   # the prompt sign, a non-breaking space

# What sits in the real input box, with dim text removed first.
held() {
  tmux capture-pane -e -p -t "=$1:" |
    sed -E 's/\x1b\[2m[^\x1b]*//g; s/\x1b\[[0-9;]*m//g' |
    LC_ALL=C awk -v box="$BOX" '
      index($0, box) == 1 { on = 1
        print substr($0, length(box) + 1); next }
      /^\xe2\x94\x80/ { on = 0 }
      on { print }'
}

# One note per event, until the event clears.
once() {
  [ -e "$MARKS/$1" ] && return
  : > "$MARKS/$1"
  report note "$2"
}

now=$(date +%s)
tmux list-sessions -F '#{session_name} #{session_activity}' \
  2>/dev/null | while read -r s last; do
  case "$s" in S-*|M-*) ;; *) continue ;; esac

  idle=$(( (now - last) / 60 ))
  if [ "$idle" -ge "$IDLE_MIN" ]; then
    once "$s.idle" "$s idle for ${idle}m: look"
  else
    rm -f "$MARKS/$s.idle"
  fi

  tmux capture-pane -p -t "=$s:" | grep -q 'esc to interrupt' &&
    continue                       # busy, leave it alone
  text="$(held "$s")"
  if [ -z "$text" ]; then
    rm -f "$MARKS/$s.held" "$MARKS/$s.draft"
    continue
  fi
  if [ "$(printf '%s\n' "$text" | wc -l)" -gt 1 ]; then
    once "$s.draft" "$s holds a draft of several lines: left alone"
    continue
  fi
  if [ "$(cat "$MARKS/$s.held" 2>/dev/null)" != "$text" ]; then
    printf '%s' "$text" > "$MARKS/$s.held"
    report note "$s holds unsent text, watching one more tick"
    continue
  fi
  tmux send-keys -t "=$s:" Enter
  sleep 3
  rm -f "$MARKS/$s.held"
  if [ "$(held "$s")" = "$text" ]; then
    report error "$s: Enter changed nothing, needs a person"
  else
    report note "$s: pressed Enter on text it already held"
  fi
done

use=$(df --output=pcent "$LOOP" | tr -dc 0-9)
if [ "$use" -ge "$DISK_MAX" ]; then
  once disk "disk ${use}% full: look before the next run"
else
  rm -f "$MARKS/disk"
fi
exit 0
```

تزيل `held` النص الباهت أولًا، ثم لا تقبل إلا سطرًا يبدأ بعلامة الصندوق بالضبط. والخط الفاصل تحت الصندوق ينهي الإدخال، فالسطر الثاني من النص يُحسب سطرًا ثانيًا.

لا يتصرّف الحارس في نص إلا إذا رأت دورتان متتاليتان الكلمات نفسها. عند الرؤية الأولى يكتب ملاحظة وينتظر. فالإنسان الذي يكتب الآن سيغيّر النص بين الدورتين، أو ينهي ويضغط Enter، وفي الحالتين لا يفعل الحارس شيئًا. الدورتان إضافة منّا. الـ watchdog في الأسطول يعيد إرسال النص ثم يضغط Enter. أما نصّنا فما زال في الصندوق، فيكفي Enter وحده.

تعدّد الأسطر معناه: لا تلمس. والسطر الطويل الواحد الذي يلتفّ في الـ pane يبدو أيضًا عدة أسطر، فيتركه الحارس كذلك.

بعد ضغط Enter ينظر مرة أخرى. إن بقيت الكلمات في مكانها قال ذلك بسطر `error`، فالإصلاح الذي لا يستطيع تأكيده ليس إصلاحًا.

تحتفظ `once` بملف علامة لكل حدث، وتزول العلامة حين يزول الحدث. في الفصل 20 من الكتاب الخامس قصة هذا: تحذير ظلّ يصل إلى محادثة أحمد كل ست ساعات بعد أن أُصلحت المشكلة التي يصفها. والقاعدة التي خرجت منها: تأكّد أن التحذير ما زال صحيحًا قبل إرساله. حارسنا يستخرج كل حقيقة من جديد في كل دورة، ويقولها مرة واحدة.

## ثلاث sessions وقرص

جهّزنا ثلاث sessions حقيقية في المختبر. `S-RONZA-QUIET` صندوقها فارغ وفيه اقتراحها الباهت. و`S-RONZA-PENDING` فيها سطر واحد مكتوب. و`S-RONZA-DRAFT` فيها سطران. وضبطنا حدّ الخمول على دقيقة واحدة حتى لا ننتظر ساعتين.

```term title="Tick 1"
$ IDLE_MIN=1 flock -n logs/guard.lock guard
$ tail -n 5 logs/lane.log
10:11 note [shell] S-RONZA-DRAFT idle for 1m: look
10:11 note [shell] S-RONZA-DRAFT holds a draft of several lines:
      left alone
10:11 note [shell] S-RONZA-PENDING idle for 1m: look
10:11 note [shell] S-RONZA-PENDING holds unsent text, watching
      one more tick
10:11 note [shell] S-RONZA-QUIET idle for 1m: look
```

```term title="Tick 2, a little later"
$ IDLE_MIN=1 flock -n logs/guard.lock guard
$ tail -n 1 logs/lane.log
10:11 note [shell] S-RONZA-PENDING: pressed Enter on text it
      already held
```

حُذفت التواريخ من هذه السطور لتتّسع. كان السطر المعلَّق `Reply with the one word: received`، وأجاب الـ pane بكلمة `received`، فهو إرسال حقيقي ونداء حقيقي لنموذج، أجراه الـ agent لا الحارس. وبقيت المسودة في مكانها. أما `S-RONZA-QUIET`، وفي صندوقها `Try "fix lint errors"`، فأخذت ملاحظة خمول ولم يُضغط فيها أي مفتاح. ولم تُضف دورة ثالثة شيئًا، لأنه لم يحدث جديد.

لم نرتّب مسألة القرص. قرص جهاز المختبر كان فعلًا فوق 85% في ذلك الصباح، فقال الحارس ذلك، مرة واحدة:

```term title="An earlier tick"
10:09 note [shell] disk 87% full: look before the next run
```

يستعمل الكتاب الخامس 85% لعامل النظافة عنده (janitor)، والرقم نفسه هنا مجرد قيمة افتراضية معقولة. لم نبنِ janitor. فقاعدة الكتاب الخامس فيه صارمة: لا تُحذف نسخة إلا إذا كان حذفها آمنًا بالبرهان، لأن <span dir="ltr">"a sprint clone can hold the only copy of work that was never pushed"</span>، أي أن نسخة الـ sprint قد تحمل النسخة الوحيدة من عمل لم يُرفع قط. ولحلقة بهذا الحجم، يكفي في النسخة الأولى سطر على الـ lane، وإنسان ينظّف `work/`.

## وضعه على مؤقّت

هذا هو السطر الذي يثبّته القارئ. نحن لم نثبّته، لأن قواعد المختبر تمنع cron على هذا الجهاز. لكننا شغّلناه يدويًّا في shell بيئته عارية كبيئة cron، فمرّت ثلاث دورات نظيفة، ونسخة ثانية بدأت والقفل محجوز خرجت فورًا برمز 1.

```text title="crontab -e, on your own server"
PATH=/home/adam/loop/bin:/usr/local/bin:/usr/bin:/bin
*/8 * * * * flock -n /tmp/g.lock $HOME/loop/bin/guard >> $HOME/loop/logs/guard.log 2>&1
```

سطر `PATH` مهم. `guard` ينادي `report` و`tmux` بالاسم، و`PATH` الخاص بـ cron لا يحوي مجلد `bin` عندك، ولا `/usr/local/bin` على بعض الأنظمة. وقد حذّرك الفصل 19 من الكتاب الأول من هذا ومن صمت cron، ولهذا تذهب المخرجات إلى سجل. والثماني دقائق هي ما يستعمله watchdog الـ panes في الأسطول.

## ماذا يفعل حدّ الاستخدام بحلقتك

بقي فشل هادئ واحد، وهذا الجزء يقوم على الكتاب الخامس وحده. لم نستطع إحداث حدّ استخدام حقيقي هنا، ولا ينبغي لك أن تحاول.

الـ agents عندك يعملون على حساب له رصيد يتجدّد. حين ينفد تتوقف كل session عليه، والشاشة لا تعرض سوى رسالة على prompt خامل. سيبلغ `guard` عن تلك الـ sessions أنها خاملة بعد مرور الوقت. ولن يصلحها، ولا ينبغي له. سياسة الحسابات في الكتاب الخامس تقولها بوضوح: «المعطَّل معطَّل.» ما دام الحدّ ساريًا، لا أحد يلتفّ عليه.

ما تفعله هو أن تخطّط للتوقف. أبقِ حالتك في ملفات، كما علّمك الجزء الأول، فلا يعتمد شيء على بقاء session. وعند تجدّد الحدّ تقرأ session جديدة الـ brief نفسه وملف الحالة نفسه. ويسجّل الكتاب الخامس أن خطأ الحدّ يتضمّن الوقت الحقيقي للتجدّد، وأن الأسطول ينتظر ذلك الوقت ولا يخمّن أبدًا.

ويصف الفصلان 18 و19 من الكتاب الخامس أكثر من ذلك بكثير: مجموعة حسابات، وprober ينادي نداءات حقيقية، ومنتقيًا بسقف 85%، ونقلًا تلقائيًا تنتقل معه المحادثة. والكتاب الخامس لا يذكر عدد الحسابات في تلك المجموعة. لا تبنِ شيئًا من هذا. فقد وُجد لأن عشر sessions ماتت معًا ذات مرة في أسطول بذلك الحجم. أما شخص واحد بحلقة واحدة فليس أمامه إلا تجدّد واحد ينتظره.

::: try
شغّل session واحدة في مجلد للتجربة، واكتب سطرًا من دون أن تضغط Enter. نفّذ أمري `capture-pane` من هذا الفصل وابحث عن العلامة في إصدارك. ثم شغّل `guard` مرتين وشاهده يتصرّف، واكتب سطرين لتراه يتركهما. أوقف الـ session بإرسال `kill -HUP` إلى `#{pane_pid}` الخاص بها، ولا تستعمل `kill-session` أبدًا.
:::

::: key
الحارس جولة shell بلا أي نداء لنموذج. يجد الـ sessions الخاملة، والنص الذي لم يُرسَل، والقرص الممتلئ، ويكتب سطرًا واحدًا لكل حدث. لا يضغط Enter إلا على سطر واحد من نص حقيقي ثبت دورتين، ثم يتأكّد أن الضغطة نجحت. النص الباهت والمسودات والـ sessions المشغولة تُترك وشأنها. لا يقتل session أبدًا، وحدّ الاستخدام يُنتظَر حتى ينقضي.
:::

::: ahmed
watchdog مبكر عندي كان يمكن أن يضغط Enter على اقتراح بنشر الـ production. ومنذ ذلك اليوم قاعدتي لأي مُصلح تلقائي بسيطة: له أن يكرّر ما قلته أنا. وليس له أبدًا أن يقول شيئًا جديدًا.
:::
