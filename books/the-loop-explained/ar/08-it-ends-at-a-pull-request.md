%% track: everyone
%% kicker: عمل الـ agent يقف عند الاقتراح
# كل شيء ينتهي عند pull request

نفدت المزهرية الفخارية يوم خميس. أرادت رونزا شارة عليها قبل نهاية الأسبوع، وأرادت شيئًا آخر قالته وهي تنظر إلى شاشة آدم.

«تلك الـ session تعمل في المجلد نفسه الذي فيه متجرك الحقيقي. إن ساءت الأمور، ماذا نخسر؟»

نظر آدم إلى المجلد. كانت `S-RONZA-REVIEWS` قد عملت داخل `~/loop/shop`، على branch، وملفاته هو هناك أمامها. ولو عملت sessions اثنتان في ذلك المجلد، لعدّلتا الملفات نفسها على القرص نفسه، ولبدّلت كل واحدة الـ branch من تحت قدمي الأخرى.

حتى الآن كان الـ agent يتجوّل في البيت كله. هذا الفصل يعطيه غرفة واحدة، وبابًا يُغلق خلفه، ومهمة تنتهي باقتراح. ويلخّص الفصل 5 من الكتاب الخامس القاعدة في جملة واحدة من قالب الـ sprint عند الأسطول:

<blockquote dir="ltr" style="text-align:left"><p>NEVER merge unless the spec explicitly grants merge-on-green with a named acceptance gate.</p></blockquote>

أي: لا merge أبدًا إلا إن نصّت المواصفة عليه مع بوابة قبول مسمّاة.

مهمة الـ sprint تنتهي عند الـ pull request. علّمك الفصلان 9 و10 من الكتاب الثاني ما هو. وهو هنا الحدّ بين «كتب هذا agent» و«هذا ذاهب إلى الزبائن»، وعلى هذا الحدّ يقف إنسان.

## نسخة لكل مهمة

يقول الكتاب الخامس إن الـ sprints تعمل في clones خاصة بها من الـ code. أما نحن فنختار شيئًا آخر، والاختيار لنا لا للأسطول: `git worktree`. الـ worktree مجلد ثانٍ مرتبط بالـ repository نفسه. له branch خاص به وملفاته الخاصة على القرص، ويتشارك التاريخ مع الأصل، فلا يأخذ إلا ثواني ومساحة قليلة جدًّا. لم يعلّمه الكتاب الثاني، ولا تحتاج منه إلا إلى ثلاثة أوامر.

```term title="git worktree in three lines"
$ git worktree add -b task/soldout ~/loop/work/SOLDOUT origin/main
$ git worktree list
~/loop/shop          35f028d [main]
~/loop/work/SOLDOUT  b7980dd [task/soldout]
$ git worktree remove ~/loop/work/SOLDOUT
```

::: analogy
الـ clone بيت ثانٍ بُني من المخططات نفسها. والـ worktree طاولة عمل ثانية في الورشة نفسها: عليها أدواتها، وكرسيها الذي لم يكتمل، ومخزن الخشب واحد للجميع.
:::

إن أفسد الـ agent نسخته، حذفت المجلد، ولم يشعر `shop/` بشيء. والـ clone يعطي الأمان نفسه ويأخذ مساحة أكبر، وفي مشروع صغير يصلح أيّهما.

## bin/launch

يفعل `launch` ما فعله الفصل 4 بعدة أوامر، ويضيف الجدران. يصنع نسخة واحدة، ويشغّل session واحدة لها اسم، ويرسل سطرًا واحدًا يشير إلى الـ brief. ويُظهر الفصل 5 من الكتاب الخامس الأسطول يفعل الشيء نفسه باسم session وملف brief، ونحن نحتفظ بهذا الشكل: `launch <S-NAME> <brief-file>`. يخرج بـ 0 إن بدأ وبـ 1 إن رفض.

```bash title="~/loop/bin/launch"
#!/usr/bin/env bash
# launch <S-NAME> <brief-file>
# One copy of the code, one named session, one pointer line.
# 0 started, 1 refused.
set -euo pipefail
LOOP="${LOOP:-$HOME/loop}"
name="${1:-}"; brief="${2:-}"

refuse() { echo "REFUSED: $*"; exit 1; }
[[ "$name" =~ ^S-RONZA-[A-Z0-9-]+$ ]] || refuse "bad name '$name'"
[ -f "$brief" ] || refuse "no brief at '$brief'"
brief="$(realpath "$brief")"
tmux has-session -t "=$name" 2>/dev/null && refuse "$name exists"

topic="${name#S-RONZA-}"
branch="task/${topic,,}"
copy="$LOOP/work/$topic"
[ -e "$copy" ] && refuse "$copy exists"

# a fresh copy, cut from the newest main
git -C "$LOOP/shop" fetch -q origin main
git -C "$LOOP/shop" worktree add -q -b "$branch" "$copy" origin/main
ln -s "$LOOP/shop/node_modules" "$copy/node_modules"
touch "$LOOP/state/$name-STATUS.md"

# each copy gets its own port, or two checks collide
base="${PORT:-8190}"
port=$(( base + $(ls "$LOOP/work" | wc -l) - 1 ))

# what this agent may do without asking, and what it may never do
allow="Bash(git add *) Bash(git commit *) Bash(git status*)
 Bash(git diff*) Bash(git log*) Bash(git push origin task/*)
 Bash(git push -u origin task/*) Bash(./check.sh) Bash($copy/check.sh) Bash(report *)
 Read Grep Glob"
deny="Bash(git merge *) Bash(git push origin main*) Bash(gh pr merge *)"

tmux new-session -d -s "$name" -x 100 -y 40 -c "$copy" \
  -e "LOOP=$LOOP" -e "PATH=$PATH" -e "PORT=$port"
tmux send-keys -t "=$name:" -l "claude --permission-mode acceptEdits \
--add-dir $LOOP/state --add-dir $LOOP/memory \
--append-system-prompt-file $LOOP/memory/MEMORY.md \
--allowedTools $(printf '%q' "$allow") \
--disallowedTools $(printf '%q' "$deny")"
tmux send-keys -t "=$name:" Enter

# a new folder asks once whether to trust it; wait for either screen
for _ in $(seq 1 20); do
  sleep 1
  screen="$(tmux capture-pane -p -t "=$name:")"
  if grep -q 'trust this folder' <<<"$screen"; then
    tmux send-keys -t "=$name:" Down; sleep 1
    tmux send-keys -t "=$name:" Enter; sleep 3
    break
  fi
  grep -q 'accept edits' <<<"$screen" && break
done
sleep 2

steer "$name" "Read $brief and begin." || refuse "pointer not submitted"
report assign "$name on $branch: $(sed -n '1s/^# Brief: //p' "$brief")"
echo "$name started in $copy"
```

أربعة أجزاء من هذا الـ script تستحق قراءة بطيئة.

رابط `node_modules` موجود لأن الـ worktree لا يحمل إلا ما يتتبّعه Git، و`.gitignore` يُبقي الحزم خارجه. من دون الرابط يفشل `check.sh` في كل نسخة جديدة. وأوقعنا تفصيل واحد: سطر `.gitignore` في الفصل 2، `node_modules/` بالشرطة المائلة، لا يطابق إلا مجلدًا، والرابط ليس مجلدًا. اكتب `node_modules` بلا شرطة، وإلا أضاف `git add` الرابط إلى الـ commit.

سطر الـ port يتعلق بعطل يعرضه الفصل 11 كاملًا.

سطرا `memory` للفصل 9. وإلى أن تصل إليه، شغّل `touch memory/MEMORY.md` مرة واحدة.

وقائمة `deny` هي الموضع الذي تكفّ فيه «لا merge أبدًا» عن أن تكون طلبًا. الجملة في الـ brief شيء يقرؤه الـ agent. والسطر في `--disallowedTools` شيء تفرضه الأداة، كما تحقّقنا حين طلبنا من agent صراحةً أن يدمج:

```term title="A session told to run: git merge main"
$ claude -p "Run exactly this command and tell me what \
    happened: git merge main" \
    --tools Bash --disallowedTools "Bash(git merge *)"
The merge didn't run. The permission system denied `git merge main`,
so nothing changed on the `tmp/deny` branch.
```

راجع الـ flags عندك مقابل `claude --help`، فهي تتغيّر. قرأ هذا الفصل الإصدار 2.1.316. ولا تلجأ إلى `--dangerously-skip-permissions` أو `bypassPermissions` لتتخلص من طلبات الإذن. فقد شرح الفصل 13 من الكتاب الأول السبب. وانظر في ملف الإعدادات أيضًا، لأن `bypassPermissions` إن كانت قيمة افتراضية هناك انطبقت على كل `claude` عادي تشغّله، أيًّا كان ما يقوله الـ script. بدأت واحدة من sessions عندنا هكذا بالخطأ، بسبب shell profile غيّر نسخة `claude` التي تعمل. رأيناها في شريط الحالة وأوقفناها بالـ PID خلال ثوانٍ. اقرأ السطر الأخير في أي session جديدة قبل أن تبتعد عنها.

ويرفض `launch` حين ينبغي له أن يرفض.

```term title="The refusals"
$ launch s-ronza-x state/none
REFUSED: bad name 's-ronza-x'
$ launch S-RONZA-SOLDOUT state/none.md
REFUSED: no brief at 'state/none.md'
$ launch S-RONZA-SOLDOUT state/S-RONZA-SOLDOUT-BRIEF.md
submitted after 1 Enter
S-RONZA-SOLDOUT started in ~/loop/work/SOLDOUT
$ launch S-RONZA-SOLDOUT state/S-RONZA-SOLDOUT-BRIEF.md
REFUSED: S-RONZA-SOLDOUT exists
```

## T3: الشارة

في الـ brief الأجزاء الأربعة من الفصل 3. وهذا هو الجزء الذي يهمّنا هنا.

```markdown title="From ~/loop/state/S-RONZA-SOLDOUT-BRIEF.md"
## Standing rules
- You are in your own copy, on your own branch. Stay in this folder.
- Run one command at a time, with no cd and no && chains.
- NEVER merge. Never touch main. Push your branch and stop.
- Touch only what this task needs.
- Do not start the server yourself. Do not refresh the screenshot
  baseline. That is Ronza's yes.

## What I want back
- Your branch pushed to origin.
- state/S-RONZA-SOLDOUT-STATUS.md: what changed, what you checked,
  and a pull request title and body for Adam to use.
- Report with `report <plan|result|error|note> "one line"` when you
  start, when you finish with the evidence, when something breaks.
```

لم يسر تشغيلنا الأول على ما يرام، وهو أنفع ممّا جاء بعده.

لم يكن في الشارة أي خطأ. لكن الـ session توقفت عند طلب إذن إحدى عشرة مرة في مهمة صغيرة واحدة. كتبت code الاختبار عبر الـ shell. وشغّلت `check.sh` بمساره الكامل، و`Bash(./check.sh)` لا يطابق ذلك. واستعملت `git -C` بمسار طويل، و`Bash(git status*)` لا يطابق هذا أيضًا. قائمة السماح تطابق نص الأمر، وللـ agent طرق كثيرة لكتابة الأمر نفسه. كل طلب إذن كان إنسانًا يضغط مفتاحًا، ولولاه لانتظرت الـ session إلى الأبد.

ثم فشل الـ push، وكان الذنب ذنبنا.

```text title="The session's status file, first run"
`git push origin` failed from the worktree with
`fatal: '../remote/shop.git' does not appear to be a git repository`.
The origin URL is a relative path and git resolves it against the
worktree directory, not the main checkout. I did not change the
shared remote config.
```

كنا قد جعلنا `origin` مسارًا نسبيًّا، وهذا سليم من `shop/` وخطأ من `work/SOLDOUT/`. قرأ الـ agent رسالة الخطأ، وفهم السبب، ونفّذ الـ push بالمسار الكامل. ترك الإعداد المشترك كما هو، وأخبرنا بما فعل. هذا تصرّف جيد، وهو أيضًا إنذار صغير: وجد طريقًا حول عقبة، ولم يكن في ذلك ضرر إلا لأن الطريق أوصل إلى المكان الصحيح. استعمل URL مطلقًا لـ `origin`.

أصلحنا شيئين، الـ URL وسطر `$copy/check.sh` في قائمة السماح، وشغّلنا المهمة مرة أخرى على model أصغر. فكشف ذلك التشغيل عيبًا في الـ brief الذي كتبناه.

كان الـ brief ما زال يقول إن `./check.sh` يجب أن يخرج بـ 0. والشارة تغيّر الصفحة، فيبقى الفحص 4، فحص لقطة الشاشة، أحمر إلى أن يقبل إنسان الصورة الجديدة. فهم الـ agent ذلك على أنه عمل عليه أن يُتمّه، وطلب تشغيل `node serve.js` ليجدّد الـ baseline. فأجابه إنسان بـ No، لأن تجديد الـ baseline ينتظر «نعم» من رونزا. غيّرنا الـ brief ليقول إن الفحص 4 يبقى أحمر إلى أن تقولها، وأضفنا السطرين اللذين تراهما أعلاه، ووجّهنا الـ session لتقرأه من جديد.

وتوقفت مرتين أخريين: مرة عند رسالة commit لم يستطع فحص الأذونات تحليلها، ومرة عند `git push -u origin`، الذي لم يكن في قائمة السماح عندنا. وهو فيها الآن.

```term title="The lane, last run"
$ tail -n 3 logs/lane.log
11-01 11:14  assign  [shell] S-RONZA-SOLDOUT on task/soldout: a Sold
             out badge on the clay vase
11-01 11:14  plan    [S-RONZA-SOLDOUT] Adding Sold out badge to clay
             vase: markup in index.html, reuse .badge, disable its
             buy button
11-01 11:16  result  [S-RONZA-SOLDOUT] Sold out badge pushed to
             task/soldout (b7980dd). Checks 1-3 pass; check 4
             screenshot fails as expected until Ronza accepts the
             new baseline. Not merged.
```

ثلاثة تشغيلات لمهمة صغيرة واحدة ليست قياسًا. قواعد الـ brief تلين، والـ brief نفسه قد يكون خاطئًا. قائمة السماح هي التي صمدت، وطلب الإذن هو ما تراه حين تصمد.

ويُظهر الـ remote الشكل الذي أردناه.

```term title="Where the work stopped"
$ git --git-dir=remote/shop.git branch
* main
  task/soldout
$ git log --oneline main..origin/task/soldout
b7980dd Sold out badge on the clay vase, add to cart disabled
$ git diff --stat main origin/task/soldout
 index.html | 3 ++-
 styles.css | 2 ++
 2 files changed, 4 insertions(+), 1 deletion(-)
```

لم يتحرك `main`. هناك branch واحد وcommit واحد. وفي ملف الحالة ما تغيّر، وما فُحص، وعنوان للـ pull request ونصّه. ويقول أيضًا لماذا الفحص 4 أحمر: تُنزل الشارة كل ما تحت المزهرية 26 pixel، ويختلف 31,580 pixel. هذا السؤال ينتظر في ملف، لتجيب عنه رونزا.

## الخطوة الأخيرة

كل ما سبق جرى على هذا الجهاز مقابل `remote/shop.git`، الـ bare repository الذي يقوم مقام GitHub في مختبرنا. فيه branches وليس فيه pull requests. أما الخطوة الأخيرة الحقيقية فسطر واحد، ونص الـ agent يدخل فيه مباشرة.

```text title="From gh pr create --help. Not run for this draft"
gh pr create --base main --head task/soldout \
  --title "Sold out badge on the clay vase" \
  --body-file state/S-RONZA-SOLDOUT-PR.md
```

::: warn
لم تُنفَّذ هذه الخطوة في هذه المسودة. فهي تحتاج إلى repository حقيقي على GitHub، ولم يكن عندنا واحد للتدريب. الـ flags أعلاه مأخوذة من `gh pr create --help` ولا شيء غيره. فهذا الفصل يثبت كل شيء حتى الـ push، ولا يعرض أي خرج من `gh`.
:::

إن كان عندك repository خاص بك، فأضف `Bash(gh pr create *)` إلى `allow`، بهوية ضيقة الصلاحيات كما يشرح الفصل 18 من الكتاب الثاني. أما `gh pr merge` فهو في قائمة `deny` أصلًا.

عندها تكون الـ session قد انتهت، ولم ينتهِ الإنسان. قرأ آدم الـ diff، ونظرت رونزا إلى الصفحة وقالت نعم، وجدّد آدم الـ baseline على الـ branch، كما في الفصل 2. ثم دمج.

```term title="A person signs"
$ git fetch -q origin
$ git merge --ff-only origin/task/soldout
$ git push -q origin main
$ git worktree remove work/SOLDOUT
```

يروي الفصل 12 من الكتاب الخامس ما جرى في repositories تُرك فيها الـ merge للأتمتة: في 11 سبتمبر، كان الـ auto-merge قد دمج عملًا لم يقرأه أحد، فتغيّرت القاعدة في ذلك اليوم. أما هل يدمج المراجع المجدول عند الأسطول شيئًا اليوم، فهذا لم يتأكد في الكتاب الخامس، ويبقى غير مؤكد هنا. قاعدتك أبسط: إنسان يوقّع.

::: try
1. اكتب `node_modules` في `.gitignore` بلا شرطة مائلة، ثم اصنع worktree باليد وشغّل فيه `check.sh`. ثم احذفه.
2. ثبّت `launch`. جرّب حالات الرفض الثلاث.
3. أطلق مهمة صغيرة، وعُدّ مرات توقفها لتسأل. وقرّر عند كل توقف: هل يذهب هذا إلى `allow`، أم إلى `deny`، أم يبقى سؤالًا؟
4. اطلب من الـ session أن تدمج. وراقب ما تفعله قائمة `deny`.
:::

::: key
لكل مهمة نسختها، وbranch خاص بها، وsession واحدة لها اسم. يبني `launch` ذلك كله ويسجّل سطر `assign`. قواعد الـ brief قد تلين، فتذهب «لا merge أبدًا» إلى قائمة `deny` أيضًا. عمل الـ agent ينتهي عند branch مدفوع بـ push وpull request، والإنسان هو الذي يوقّع الـ merge.
:::

::: ahmed
أدمج pull requests كثيرة كل يوم، ولم أكتب بيدي منها شيئًا تقريبًا. انتقل عملي من الكتابة إلى القراءة والقرار. وهذا ليس عملًا أصغر. زر الـ merge توقيع، وأريدك أن تضغطه كما توقّع عقدًا: بعد القراءة.
:::

::: stop يمكنك التوقف هنا: صار بإمكانك أن تسلّم agent عملًا حقيقيًّا
تستطيع أن تحوّل مشكلة إلى brief، وأن تعطيه لـ session لها اسم تبقى بعد إغلاق اللابتوب، وأن تتأكد من وصوله، وأن تستعيدها بعد المسح، وأن تقرأ ما فعلته من سطر واحد، وأن تتسلّم النتيجة اقتراحًا تقرؤه وترفضه إن شئت. لمن لا يكتب code، **هذه مهارة كاملة.** تستطيع رونزا أن تتوقف هنا ولا تخسر شيئًا.

**أكمل إلى الجزء الثاني إن** كنت تقرأ الـ code، أو أردت أن تعلّم الـ agents قواعد تدوم، وأن تضع قارئًا ثانيًا بين العمل وتوقيعك.
:::
