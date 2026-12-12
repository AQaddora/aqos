%% track: dev
%% kicker: نسخة لعطلة نهاية الأسبوع
# ابنِ واحدًا صغيرًا

لا تحتاج ست آلات لتستعمل أفكار هذا الكتاب. تحتاج حاسوبًا واحدًا، ومهارات الـ terminal من الكتاب الأول، وعادات Git من الكتاب الثاني، وأداة AI للبرمجة تعمل في الـ terminal. هذا الفصل يبني نموذجًا مصغَّرًا في خمس خطوات. كل خطوة فكرة واحدة من الكتاب، مختزلة إلى أصغر صورة تعمل.

الأوامر الآتية shell عادي و `tmux` عادي. ليست scripts نظام AQOS نفسه، فتلك ليست عندك ولا تحتاجها. وهي تعمل على Linux و macOS. وعلى Windows استعمل WSL كما وصفه الكتاب الأول.

::: warn
كل ما هنا يمنح session من الـ AI قدرة على الفعل في جهازك وأنت لا تراقب. ابدأ في مجلد لا شيء ثمينًا فيه، وعلى مشروع تحت Git، وكل ما فيه مدفوع. واقرأ ما فعلته الـ session قبل أن تثق به.
:::

## الخطوة 1: session واحدة لها اسم

الأساس session تبقى حيّة بعد أن تغلق النافذة، ولها اسم تستعمله الأدوات الأخرى عنوانًا.

```term title="your machine"
$ mkdir -p ~/mini/state ~/mini/logs
$ cd ~/projects/my-site
$ tmux new-session -d -s S-SITE
$ tmux send-keys -t =S-SITE: "claude" Enter
$ tmux ls
S-SITE: 1 windows (created Mon Oct  5 20:14:02 2026)
```

`-d` يبدأ الـ session من دون أن يلتحق بها. و `-s S-SITE` يعطيها اسمًا. وعلامة `=` قبل الاسم تطلب مطابقة تامة، وهذا درس الفصل 7. والنقطتان بعده تخبران `tmux` أن الاسم اسم session وأنك تقصد نافذتها الحالية.

لتطلّ عليها، التحِق بها بـ `tmux attach -t =S-SITE`، واخرج من جديد بـ <kbd>Ctrl</kbd>+<kbd>B</kbd> ثم <kbd>D</kbd>. والـ session تواصل العمل.

**الفكرة:** الاسم هو العنوان (الفصل 5).

## الخطوة 2: brief واحد في ملف

لا تكتب تعليمتك داخل الـ session. اكتبها في ملف، وأرسل إلى الـ session سطرًا واحدًا يشير إلى الملف.

```markdown title="~/mini/state/S-SITE-BRIEF.md"
# Brief: S-SITE

## What I want (my words)
The contact page looks broken on phones. I want it to look
right on a narrow screen without changing how it looks on a
laptop.

## What is already known
- The page is src/pages/contact.html
- The stylesheet is src/styles/site.css
- The site has no tests yet

## Hard rules
- Work on a new branch. Never commit to main.
- Do not touch any other page.
- If you need me: write ONE question in your status file
  and keep going on everything else.

## What I want back
- A branch pushed, and a pull request opened.
- ~/mini/state/S-SITE-STATUS.md kept up to date.
- One report line when you start and one when you finish
  (see below).
```

ثم أرسل الإشارة:

```term title="your machine"
$ B=~/mini/state/S-SITE-BRIEF.md
$ tmux send-keys -t =S-SITE: -l "Read $B and begin."
$ tmux send-keys -t =S-SITE: Enter
```

تفصيلان جاءا مباشرة من ندوب الأسطول. الخيار `-l` يرسل النص حرفيًا، فلا تُحسب أي كلمة فيه مفتاحًا. و Enter يُرسَل في أمر **مستقل**.

**الفكرة:** الملفات قبل الذاكرة (الفصل 9). إن ماتت الـ session فالـ brief لا يموت. وتستطيع أن توجّه session جديدة إلى الملف نفسه.

## الخطوة 3: سطر تقرير واحد

أعطِ الـ session طريقة لتقول جملة واحدة تصل إلى سجلّ مشترك. هذا هو الـ bus، في بضعة سطور.

```bash title="~/mini/report"
#!/usr/bin/env bash
# usage: report <kind> "<one line>"
# never fails the caller, never blocks
kind="${1:-note}"; shift || true
who="shell"; [ -n "$TMUX" ] && who="$(tmux display-message -p '#S')"
printf '%s  %-6s  [%s] %s\n' "$(date -u +%m-%d\ %H:%M)" \
  "$kind" "$who" "$*" >> "$HOME/mini/logs/lane.log" 2>/dev/null
exit 0
```

```term title="your machine"
$ chmod +x ~/mini/report
$ ~/mini/report plan "starting on the contact page"
$ tail -n 3 ~/mini/logs/lane.log
10-05 20:31  plan    [shell] starting on the contact page
```

لاحظ ما لا يفعله الـ script. لا يخرج بخطأ أبدًا، حتى لو تعذّرت الكتابة في السجلّ. ويختم اسم الـ session بنفسه، بسؤال `tmux`. وهاتان اثنتان من قواعد الـ NEVER الأربع في الفصل 10.

أضف إلى الـ brief سطرًا واحدًا حتى تعلم الـ session بوجود الأداة: <span dir="ltr">"Report with `~/mini/report <plan|result|error|note> "one line"` when you start, when you finish, and when something breaks."</span>

وقارئ الـ lane عندك هو `tail`:

```term title="your machine"
$ tail -n 20 ~/mini/logs/lane.log
```

**الفكرة:** كل session تقول سطرًا واحدًا؛ ومكان واحد يجمعها كلها (الفصل 10).

## الخطوة 4: فحص واحد بعد الإرسال

في الخطوة 2 أرسلت رسالة وافترضت أنها أُرسلت فعلًا. تحقّق الآن، كما يفعل `aqos-steer`، في أبسط صوره: انظر إلى الشاشة.

```bash title="~/mini/steer"
#!/usr/bin/env bash
# usage: steer <session> "<message>"
# exit 0 = the screen moved after Enter, exit 3 = nothing happened
s="$1"; msg="$2"
tmux has-session -t "=$s" 2>/dev/null || {
  echo "SEND FAILED: no tmux session '$s'"; tmux ls; exit 1; }
tmux send-keys -t "=$s:" -l "$msg" || exit 1
sleep 1
before="$(tmux capture-pane -p -t "=$s:")"
tmux send-keys -t "=$s:" Enter
sleep 3
after="$(tmux capture-pane -p -t "=$s:")"
if [ "$before" = "$after" ]; then
  echo "still pending: Enter changed nothing"; exit 3
fi
echo "submitted"; exit 0
```

هذه النسخة فجّة عن قصد: تلتقط صورة للشاشة قبل ضغط Enter وأخرى بعده بثلاث ثوانٍ، وإن تطابقت الصورتان فلم يحدث شيء. الأداة الحقيقية تتعرّف على الـ prompt، وتنزع نص الاقتراح الباهت، وتعرف أمر المسافة غير المنكسرة، وتعيد المحاولة بمفاتيح مختلفة. لكن حتى هذه النسخة تلتقط أشيع الأعطال: كتبتَ، وما زال النص في مكانه.

**الفكرة:** «أُرسل» ليست «استُلم» (الفصل 8).

## الخطوة 5: مراقب واحد على مؤقِّت

وأخيرًا، حارس ليلي في قائمته بند واحد: هل الـ session خاملة منذ وقت طويل؟

```bash title="~/mini/watch"
#!/usr/bin/env bash
# flags sessions with no activity for more than 2 hours
now=$(date +%s)
tmux list-sessions -F '#{session_name} #{session_activity}' \
  2>/dev/null | while read -r name last; do
  idle=$(( (now - last) / 60 ))
  if [ "$idle" -gt 120 ]; then
    "$HOME/mini/report" note "$name idle for ${idle}m: look"
  fi
done
```

جدوِله بـ `cron`، كما أراك الكتاب الأول، مع قفل حتى لا يتداخل تشغيلان أبدًا:

```text title="crontab -e"
*/10 * * * * flock -n /tmp/mini-watch.lock $HOME/mini/watch
```

::: os
`flock` قياسي على Linux. أما macOS فلا يأتي به؛ ثبّته بـ `brew install flock`، أو استغنِ عن القفل لـ script بهذا الصغر.
:::

المراقب لا يصلح شيئًا. يكتب سطرًا في الـ lane فقط. وهذه هي النسخة الأولى الصحيحة. الـ watchdog الذي يضغط المفاتيح أداة خطيرة الشأن، وقد أراك الفصل 18 كيف أخطأت النسخ المبكرة.

**الفكرة:** الفشل الصامت يحتاج مراقبًا (الفصل 18).

## ما صار عندك الآن

```flow dir=v caption="النموذج المصغَّر"
session لها اسم | `tmux new-session -d -s S-SITE`
brief في ملف | `~/mini/state/S-SITE-BRIEF.md`
إرسال متحقَّق منه | `~/mini/steer S-SITE "..."`
lane | `~/mini/report` يكتب، و `tail` يقرأ
مراقب | `~/mini/watch` على cron، مع قفل
```

هذا نحو أربعين سطرًا من الـ shell. وهيكله هو هيكل النظام الذي يصفه هذا الكتاب.

## الخطوة 6 ليست أداة

استعمل النموذج المصغَّر أسبوعًا. سيتعطّل شيء. session ستفعل الشيء الخطأ، أو يخفت صوتها، أو تخبرك أنها انتهت وهي لم تنتهِ.

حين يحدث ذلك، لا تكتفِ بالإصلاح. افتح ملفًا واكتب ثلاثة سطور:

```markdown title="~/mini/RULES.md"
## 2026-10-12: the session said "done" but never pushed
Rule: a result line must include the PR link.
Why: "done" is a claim. A link is evidence.
```

ثم أضف القاعدة إلى قالب الـ brief عندك، لتقرأها كل session قادمة.

هذه هي الخطوة 6، وهي التي تحوّل أربعين سطرًا من الـ shell إلى نظام. وكل ما عداها في هذا الكتاب بُني بتكرارها.

## ماذا تضيف بعد ذلك، وماذا لا تنسخ

إن أثبت النموذج المصغَّر جدارته، فهذا ترتيب معقول لتنميته.

| حين يحدث هذا | أضف هذا |
|---|---|
| تشغّل sessions اثنتين على مشروع واحد | session قائدة موجزها: «أنت لا تنفّذ العمل؛ أنت تقسّمه وتتابعه» |
| تكرّر تعليمة للمرة الثالثة | ملف memory فيه القاعدة وسببها |
| session تنتظرك يومًا كاملًا | ملف للأسئلة المفتوحة، لكل سؤال خيارات وتوصية واحدة |
| تعبت من النشر باليد | poller ينشر commit أخضر ويفحص الموقع الحيّ |
| صار عندك جهاز ثانٍ | ملف باسم الـ box، وتقرير يختمه |

وثلاثة أشياء **لا** تنسخها.

**لا تنسخ الحجم.** في AQOS نحو ستين مهمة مجدولة لأنه واجه نحو ستين مشكلة. وأنت عندك خمس. والأدوات المكتوبة لمشكلات ليست عندك تصير هي المشكلات.

**لا تبدأ بالاستقلالية.** كل صلاحية يملكها agents الأسطول، كالنشر بلا موافقة، مُنحت بعد فترة من فعل الشيء نفسه بموافقة، ودُوّنت مع حدودها. ابدأ بـ session تفتح pull requests تقرؤها أنت.

**لا تنسخ الأدوات من دون القاعدة.** الـ watchdog آمن فقط بسبب الجملة التي في رأسه: إنه لا يخترع تعليمة أبدًا. الجملة هي الجزء الثمين.

::: key
session لها اسم، و brief في ملف، وإرسال متحقَّق منه، وتقرير من سطر واحد، ومراقب على مؤقِّت: أربعون سطرًا من الـ shell تعطيك هيكل AQOS. والخطوة السادسة عادة: حين ينكسر شيء، اكتب التاريخ والقاعدة والسبب حيث ستقرؤها الـ session القادمة.
:::

::: ahmed
لا تبنِ نظامي. ابنِ نظامك، ندبة بعد ندبة. ابدأ بـ session واحدة وملف واحد. ويوم يخذلك، اكتب السبب. عندها تكون قد بدأت.
:::
