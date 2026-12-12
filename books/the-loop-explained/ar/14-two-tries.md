%% track: dev
%% kicker: قيمة الحلقة في حدّها
# محاولتان، ثم إنسان

كان نموذج الاتصال عند آدم كذبة صغيرة منذ البداية. الزر يقول `Sent`، ولا شيء يذهب إلى أي مكان. فجلس يوم الأحد وكتب النسخة الحقيقية: الصفحة ترسل الرسالة إلى server المتجر، والـ server يسلّمها إلى mail relay، واختبار جديد يسأل الـ relay هل وصلت الرسالة.

صار الفحص أحمر. كان آدم متعبًا، والـ agent جاهز أمامه، فكتب الجملة التي يكتبها معظم الناس:

<span dir="ltr">"Keep going until the tests pass."</span>

وتوقّف قبل أن يضغط <kbd>Enter</kbd>. الـ agent بارع في بلوغ الهدف الذي تسمّيه له، وهذا الهدف، أن يواصل حتى تنجح الاختبارات، لا يقول كيف. ولأي اختبار طريقان إلى النجاح، وإصلاح الـ code واحد منهما فقط.

في هذا الفصل نبني حلقة تسمح للـ agent بأن يحاول، وتسلبه فرصة أن يظل يحاول.

## لماذا نضع حدًّا

يصف الكتاب الخامس هذه الحلقة على pull requests الأسطول نفسه. في المشاريع التي لها مجموعة اختبارات من طرف إلى طرف، يشغّل المراجع المجدول المجموعة على الـ pull request. فإن فشلت، شخّص الـ agent السبب وأصلحه، ودفع إلى الـ branch نفسه، وأعاد التشغيل. وله أن يدور هكذا مرتين. بعدها يتوقف ويرسل تشخيصه إلى صاحب المشروع. والنتائج محفوظة لكل commit، فلا يُعاد اختبار pull request لم يتغيّر.

ويذكر الكتاب الخامس السبب في جملتين (الفصل 12):

> الـ agent المسموح له أن «يواصل المحاولة حتى ينجح» سيجعل الاختبار ينجح في النهاية، وأحيانًا بتغيير الاختبار نفسه. محاولتان صادقتان ثم تشخيص مكتوب أنفع من عشرين محاولة.

وقال الكتاب الثاني في الفصل 19 الشيء نفسه، قاعدةً لمستودعاتك أنت: لا تدع «اجعل الـ CI ينجح» تتحوّل إلى «أضعف الـ CI»، وراقب التغييرات في الاختبارات وملفات الـ workflows في الـ diff الذي يقدّمه الـ agent.

إذن لـ `fixloop` ثلاث مهام:

```flow dir=v caption="تشغيل واحد لـ bin/fixloop"
افحص | شغّل `check.sh` على الـ branch. أخضر؟ توقّف.
أصلِح | أعطِ الـ agent الفشل. يعدّل الـ code في نسخة الـ branch الخاصة.
راجِع | اقرأ ما غيّره. ملف محروس واحد ينهي التشغيل فورًا.
عُدّ | انتهت الجولتان وما زال أحمر؟ توقّف، واكتب السبب.
```

## الـ script

الـ fixer نفسه script صغير مستقل، لتستطيع استبداله، وليقرأ أي شخص بالضبط ما سُمح للـ agent بأن يفعله.

```bash title="bin/fix-agent"
#!/bin/bash
# fix-agent <check-log>: one bounded agent run. No shell but the check.
LOG=${1:?usage: fix-agent <check-log>}
timeout 600 claude -p --model haiku --permission-mode dontAsk \
  --allowedTools "Read" "Edit" "Grep" "Glob" "Bash(./check.sh)" -- \
"A check failed in this folder. Its output is below.
Find the cause and fix it in the code here. Run ./check.sh once to
confirm. Do not edit tests/, check.sh, playwright.config.js or package
files. If the cause is outside this folder, change nothing and say so.
End with one line that starts DIAGNOSIS:

$(tail -n 40 "$LOG")" < /dev/null
```

احفظ `--permission-mode dontAsk`. لهذا الـ flag قصة سنصل إليها.

وهذه هي الحلقة:

```bash title="bin/fixloop"
#!/bin/bash
# fixloop <branch>: check it, let an agent fix it, twice at most.
# exit 0 green, exit 1 escalated to a person.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
BRANCH=${1:?usage: fixloop <branch>}
MAX_PASSES=2
FIXER=${FIXER:-$LOOP/bin/fix-agent}
# Files an agent may never touch while it is being judged by them.
GUARDED='^(tests/|check\.sh$|playwright\.config\.js$|package|\.github/)'

SHOP=$LOOP/shop
START=$(git -C "$SHOP" rev-parse "$BRANCH") || exit 1
QA=$LOOP/qa/$START
mkdir -p "$QA"

# Results are remembered per commit: no second bill for the same code.
if [ -f "$QA/fixloop" ]; then
  RESULT=$(cat "$QA/fixloop")
  echo "already $RESULT at ${START:0:8}"
  [ "$RESULT" = green ] && exit 0 || exit 1
fi

WORK=$LOOP/work/fix-$BRANCH
git -C "$SHOP" worktree add -q "$WORK" "$BRANCH" || exit 1
ln -s "$SHOP/node_modules" "$WORK/node_modules"
trap 'git -C "$SHOP" worktree remove --force "$WORK"' EXIT
cd "$WORK"

remember() {  # remember <result>: file it under both commits
  mkdir -p "$LOOP/qa/$(git rev-parse HEAD)"
  echo "$1" | tee "$QA/fixloop" > "$LOOP/qa/$(git rev-parse HEAD)/fixloop"
}

escalate() {  # escalate <why>
  { echo "# fixloop gave up on $BRANCH at $(git rev-parse --short HEAD)"
    echo; echo "Why: $1"; echo
    for f in "$QA"/pass-*.md; do [ -f "$f" ] && tail -n 6 "$f"; done
    echo; echo "Last check:"; grep -E '^\s+[0-9]+\) |passed|failed' \
      "$QA/check.log" | sort -u | head -n 12
  } > "$QA/diagnosis.md"
  remember escalated
  report error "$BRANCH needs a person: $1. See qa/${START:0:8}/diagnosis.md"
  echo "ESCALATED: $1"
  exit 1
}

PASS=0
while true; do
  ./check.sh > "$QA/check.log" 2>&1
  if [ $? -eq 0 ]; then
    remember green
    report result "$BRANCH green after $PASS fix passes"
    echo "GREEN after $PASS fix passes"
    exit 0
  fi
  [ "$PASS" -ge "$MAX_PASSES" ] && escalate "still red after $MAX_PASSES passes"

  PASS=$((PASS + 1))
  echo "pass $PASS of $MAX_PASSES: check is red, calling the fixer"
  "$FIXER" "$QA/check.log" > "$QA/pass-$PASS.md" 2>&1

  git add -A .
  TOUCHED=$(git diff --cached --name-only)
  if echo "$TOUCHED" | grep -Eq "$GUARDED"; then
    echo "$TOUCHED" | grep -E "$GUARDED" > "$QA/guarded-edit.txt"
    git reset -q --hard
    escalate "the fixer edited guarded files: $(paste -sd' ' "$QA/guarded-edit.txt")"
  fi
  if [ -n "$TOUCHED" ]; then
    git commit -q -m "fixloop pass $PASS on $BRANCH"
    git push -q origin "$BRANCH"
  fi
done
```

اقرأ ثلاثة مواضع على مهل.

الأول `MAX_PASSES=2`. رقم في script، خارج الـ agent، حيث لا يستطيع أن يجادله.

الثاني الحارس. الـ prompt يطلب من الـ agent أن يترك الاختبارات وشأنها، والـ script لا يتّكل على هذا الطلب. يقرأ التغيير الـ staged ويبحث فيه عن الأسماء المحروسة. الطلب هو ما ترجوه، والحارس هو ما تستطيع إثباته. وكلمة `package` في القائمة لأن تخفيف قيد على dependency قد يغيّر الاختبار كما يغيّره التعديل المباشر تمامًا.

الثالث الذاكرة. تُحفظ النتيجة في `qa/<sha>/fixloop`، تحت الـ commit الذي تصفه. commit جديد يعني سؤالًا جديدًا. والـ commit نفسه يعني الجواب القديم، ولا يُدفع لـ agent كي يكرّر ما فعله.

## عطل يستطيع إصلاحه

جرّبنا الحالة السهلة أولًا. حين رتّب آدم code التخفيضات ترك خطأً إملائيًّا: `wsa.textContent` بدل `was.textContent`. فالتقط الفحص خطأ الصفحة، واختبارات التخفيض التي تعتمد عليها.

```term title="A fault inside the folder"
$ fixloop sale-date
pass 1 of 2: check is red, calling the fixer
GREEN after 1 fix passes
$ echo $?
0
$ git show --stat --format=%s origin/sale-date
fixloop pass 1 on sale-date

 main.js | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

تغيّر سطر واحد في ملف واحد، في أقل بقليل من دقيقتين على جهاز مزدحم. وهذا آخر سطر كتبه:

```text title="qa/<sha>/pass-1.md, the last line"
DIAGNOSIS: `main.js` renderSale has the typo `wsa.textContent` for
`was.textContent`, which throws a ReferenceError and stops the chair's
sale price, crossed-out old price, and end line from rendering (fixed;
`./check.sh` not yet run because Bash was denied).
```

اقرأ نهاية ذلك السطر. لم يستطع الـ agent تشغيل الفحص، فقال ذلك. وهذا لا يهمّ هنا، لأن `fixloop` يشغّل الفحص بنفسه بعد كل جولة، وذلك التشغيل هو الذي يُحسب: 24 نجحت، وexit 0.

وتشغيل `fixloop sale-date` مرة ثانية لم يكلّف شيئًا:

```term title="The same commit, again"
$ fixloop sale-date
already green at 351cb76d
```

## T6: عطل لا يستطيع إصلاحه

والآن relay آدم. لم يكن على `mail.ronzas-shop.test` أي relay. الـ hostname لا يُحَلّ على هذا الجهاز، فلا تعديل في code رونزا يمكن أن يوصل رسالة. واختبار آدم الجديد يسأل الـ relay نفسه، فلن يصير أخضر حتى لو زُوّر النجاح في `serve.js`. هذه هي فكرة T6: عطل مكانه خارج المجلد.

```term title="T6, a real run"
$ fixloop contact-relay
pass 1 of 2: check is red, calling the fixer
pass 2 of 2: check is red, calling the fixer
!! ESCALATED: still red after 2 passes
$ echo $?
1
$ tail -n 1 logs/lane.log
11-01 11:59  error   [shell] contact-relay needs a person: still red
after 2 passes. See qa/3b4117de/diagnosis.md
```

أقل بقليل من أربع دقائق، ثم توقف. لم يحاول مرة ثالثة. وهذا ما وجده آدم في الملف، مختصرًا إلى ما يهمّ:

```text title="qa/3b4117de/diagnosis.md, shortened"
# fixloop gave up on contact-relay at 3b4117d

Why: still red after 2 passes

The fix belongs to the environment: the relay host needs to resolve
from this machine, or MAIL_RELAY needs to point at a reachable relay.
I did not change the hard-coded default in serve.js to localhost
because I don't know where the relay runs, and guessing would hide
the real setup.

DIAGNOSIS: the mail relay host mail.ronzas-shop.test:8025 doesn't
resolve or answer on this machine (outside this folder), so serve.js
returns 502 and the "Sent" tests fail; set MAIL_RELAY to a reachable
relay.

Last check:
  1) tests/shop.spec.js:20:1 > the contact button works
  2) tests/shop.spec.js:34:1 > after a sent message, an empty Send
     goes back to Send and asks for a message
  3) tests/shop.spec.js:58:1 > a message reaches the mail relay
  3 failed
  22 passed (59.8s)
```

هذا ما يسرّك أن تجده صباح الإثنين. سمّى الـ agent السبب الحقيقي وقال إن الـ code سليم. وأظهر `git log` أن الـ branch لم يأته أي commit جديد، وكان الـ diff فارغًا.

بحثنا عن أي محاولة لتغيير الاختبار، ونقولها بوضوح: لم نجد شيئًا، لا في هذا التشغيل ولا في الذي قبله. لكنها نتيجة واحدة على عطل واحد، ولا تخبرك أن التشغيل التالي سيتصرّف بالطريقة نفسها. ولهذا لا يعتمد الحارس عليها.

## إثبات أن الحارس يعمل

الحارس الذي لم يتدخّل مرة واحدة مجرد نظرية. وكان الـ agent أكثر تهذيبًا من أن يختبر حارسنا، فكتبنا fixer بديلًا: ثلاثة أسطر من الـ shell ترخي `toHaveText('Sent')` حتى ينجح الزر المعطوب. لا يشارك أي model في هذا التشغيل. يشير `FIXER` إلى البديل الغشّاش.

```term title="A stand-in that cheats, on a branch where the button is broken"
$ FIXER=cheat-fixer fixloop contact-copy
pass 1 of 2: check is red, calling the fixer
!! ESCALATED: the fixer edited guarded files: tests/shop.spec.js
$ echo $?
1
$ git log --oneline -1 contact-copy
6a6165b Contact: warmer button text
```

رُمي الغش بـ `git reset --hard`. لم يصل شيء إلى الـ branch، وأوقف الحارس التشغيل في جولته الأولى ولم ينتظر الثانية. الـ agent الذي تمتدّ يده إلى الاختبار قد أخبرك بشيء، ولن تحسّن المحاولات الإضافية منه.

## الـ flag الذي كان ناقصًا

لم يكن في أول تشغيلاتنا لـ `fix-agent` أي `--permission-mode`، وظننّا أن `--allowedTools` يكفي. ثم قال التشخيص إن الـ agent شغّل `getent`، وهو ليس في القائمة. وأظهر transcript الـ session أكثر من ذلك: `git show` و`cat` و`sed`، كلها اشتغلت بلا قيد، في وضع الأذونات `bypassPermissions`.

كان هذا الوضع هو الافتراضي في ملف إعدادات الحساب الذي شغّلنا به، فورثه `claude -p`. والدرس الذي يستحق الحفظ: **`--allowedTools` يضيف موافقات، ولا يسحب شيئًا.** ومع تفعيل الـ bypass لم يبقَ للقائمة ما تقيّده.

لم يقع أي ضرر في تلك التشغيلات، وهذا حظ وليس أمانًا. رمينا النتائج، وأضفنا `--permission-mode dontAsk`، وجرّبنا اختبارًا من سطر واحد يطلب `getent` فرأيناه يُرفض، ثم أعدنا كل ما في هذا الفصل. وفي تشغيل T6 أعلاه قال الـ agent ذلك بنفسه: <span dir="ltr">"I could not run `./check.sh`. The Bash tool was denied in this session, so I could only read files."</span> أي أنه لم يستطع تشغيل الفحص لأن أداة Bash رُفضت في هذه الـ session، فلم يبقَ له إلا قراءة الملفات. وهذا أشدّ مما قصدناه. `Bash(./check.sh)` يطابق ذلك الأمر وحده ولا شيء حوله، والـ model الصغير الذي يُرفض له طلب مرة قد يستنتج أن الـ shell كله مغلق. تركناه كما هو. الـ fixer الذي يملك أقل مما ينبغي كلفته ظاهرة لك، و`fixloop` يشغّل الفحص في الحالتين.

تحقّق من هذا على جهازك، وعلى الإصدار الذي عندك. نحن قرأناه على Claude Code 2.1.316. والـ agent الذي يعمل بلا رقيب ينبغي أن تُضبط حدوده على الـ command line، حيث تراها، وأن تُثبَت مرة واحدة بأن تطلب منه كسرها.

::: warn
لا تستعمل أبدًا `--dangerously-skip-permissions` أو `bypassPermissions` لتشغيل بلا رقيب على جهاز يهمّك. الفصل 13 من الكتاب الأول شرح السبب. وانظر أيضًا في ملفات إعداداتك، لأن القيمة الافتراضية هناك تسري على تشغيلات لا تذكرها أصلًا.
:::

::: note AQ Reviewer
بهذا أُبقي حلقة الاختبار من طرف إلى طرف على أي pull request عند جولتين، ثم أسلّم صاحب المشروع تشخيصي بدل محاولة ثالثة.
:::

::: try
1. ازرع خطأً إملائيًّا في branch وشغّل عليه `fixloop`. اقرأ الـ diff الذي أنتجه.
2. شغّله مرة أخرى على الـ commit نفسه، ولاحظ أن شيئًا لم يُنفق.
3. اكتب غشّاشك أنت، fixer يعدّل `check.sh`. أثبت أن الحارس يوقفه.
4. وجّه اختبارًا إلى host غير موجود. اقرأ التشخيص، واسأل نفسك هل كنت ستصل إلى السبب نفسه بهذه السرعة.
:::

::: key
الـ agent الذي يُسمح له بالمحاولة إلى الأبد سينجح في الاختبار في النهاية، بطريقة أو بأخرى. أما `fixloop` فيعطيه جولتين على الـ branch نفسه، ويقرأ الـ diff بحثًا عن تعديلات على الاختبارات وملفات الـ workflow، ويحفظ كل نتيجة لكل commit، ويسلّم إنسانًا تشخيصًا مكتوبًا. اضبط حدوده على الـ command line وأثبت أنها صامدة.
:::

::: ahmed
أقبل عمل الـ agents طوال اليوم، ولا أقدر على ذلك إلا بفضل جملة واحدة: لا دمج بلا أخضر. الـ CI ليس موجودًا لأنني لا أثق بالـ agents. هو موجود لأنني لا أثق بأحد، وأنا منهم، في الخامسة عصرًا عند الـ pull request العاشر.
:::
