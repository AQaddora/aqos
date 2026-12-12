%% track: devops
%% kicker: لأن هناك pull request
# الـ QA runner

سافر آدم إلى عرس في نابلس لقضاء نهاية الأسبوع. دفع اثنين من الـ branches يوم الجمعة، ونسي أن يشغّل `qa-shots` على أي منهما.

يوم الأحد فتحت رونزا الـ pull requests فلم تجد عليها شيئًا. لا صور ولا حكم. العمل انتهى ولم ينظر إليه أحد، لأن النظر ما زال معلّقًا بأن يتذكّر آدم.

افتتح الكتاب الثالث فصله الأخير بالمشكلة نفسها: فحص جيد لم يحمِ شيئًا، لأنه بقي معلّقًا بشخص متعب في يوم خميس. فحصنا الآن أفضل منه بكثير، والمشكلة هي هي. فآخر قطعة في الـ QA برنامج صغير مهمته كلها أن ينتبه.

ووعد هذا الفصل: الفحوص تجري لأن هناك pull request.

## دورة واحدة

يصف الكتاب الخامس هذه الحلقة في عُدّة الـ QA، والملاحظة هي نفسها في الفصل 16: هذا التصميم كما هو موثّق، على جهاز تعذّرت مشاهدته (الفصل 13).

```flow dir=v caption="دورة واحدة، كما يوثّقها الكتاب الخامس"
اسرد | كل الـ pull requests المفتوحة.
فلتِر | أبقِ التي تغيّر آخر commit فيها، أو التي لم يكن حكمها الأخير PASS ولا SKIP.
رتِّب | الأقدم اختبارًا أولًا.
اختبر واحدًا | شغّل الـ QA على الأول. وتوقف.
```

pull request واحد في كل دورة. وملاحظة التصميم تشرح السبب: <span dir="ltr">"Attention cycles across all PRs instead of re-burning the box on unchanged ones."</span> أي أن الانتباه يدور على كل الـ PRs بدل أن يُستنزف الجهاز من جديد في ما لم يتغيّر.

تخيّل طبيبة في جولتها على المرضى. لا تبقى عند السرير الأول حتى يتعافى صاحبه. ترى كل مريض بدوره، ومن مرّ أطول وقت على زيارته يأتي دوره تاليًا.

ويضيف الكتاب الخامس قاعدتين من أدوات أخرى.

**الجلب الفاشل ليس «نظيفًا» أبدًا.** إن لم تستطع العُدّة أن تصل إلى GitHub لتسرد الـ pull requests، فهي لا تسجّل «لا شيء يُفعل». تسجّل علامة فشل فريدة في اسمها الوقت. و«كل شيء تمام» الصامتة التي سببها خطأ شبكة هي الهدوء الكاذب الذي دفع الأسطول ثمنه من قبل.

**«شوهد» قبل التشغيل.** `fleet-ci-watch`، مراقب الـ CI في الفصل 14 من الكتاب الخامس، يعلّم الـ commit بأنه «شوهد» قبل أن يبدأ، <span dir="ltr">"so a crash cannot turn into a loop"</span>، أي حتى لا يتحوّل الانهيار إلى حلقة. ويوم جرى البحث للكتاب الخامس، كان repository واحد موصولًا بذلك المراقب. أما الباقي فكان يُشغَّل باليد.

## الـ script

```bash title="bin/qa-watch"
#!/bin/bash
# qa-watch: one tick. List, filter, order, test one, stop.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
SHOP=$LOOP/shop
SEEN=$LOOP/qa/seen
MAX_TRIES=3
mkdir -p "$SEEN"

list_prs() {  # prints one "<pr> <branch> <sha>" per open pull request
  if [ "${QA_SOURCE:-github}" = bare ]; then
    git -C "$SHOP" ls-remote origin 'refs/heads/pr/*' | awk '{
      b = $2; sub("refs/heads/", "", b); n = b; sub("pr/", "", n)
      print n, b, $1 }'
  else
    cd "$SHOP" && gh pr list --state open --limit 100 \
      --json number,headRefName,headRefOid,isDraft --jq \
      '.[] | select(.isDraft | not)
       | "\(.number) \(.headRefName) \(.headRefOid)"'
  fi
}

# A failed list is a failure. It is never "nothing to do".
if ! PRS=$(list_prs); then
  MARK=$LOOP/qa/FAILED-LIST-$(date -u +%Y%m%dT%H%M%SZ)
  touch "$MARK"
  report error "qa-watch could not list pull requests: $(basename "$MARK")"
  exit 0
fi

NEXT=$(echo "$PRS" | while read -r pr branch sha; do
  [ -n "$pr" ] || continue
  VERDICT=$(cat "$LOOP/qa/$sha/verdict" 2>/dev/null)
  case $VERDICT in
    PASS|SKIP) [ -f "$LOOP/qa/$sha/posted" ] && continue ;;
  esac
  TRIES=$(cat "$SEEN/$sha" 2>/dev/null | wc -l)
  [ "$TRIES" -ge "$MAX_TRIES" ] && continue
  LAST=$(stat -c %Y "$SEEN/pr-$pr" 2>/dev/null || echo 0)
  echo "$LAST $pr $branch $sha"
done | sort -n | head -n 1)

[ -n "$NEXT" ] || exit 0
read -r _ PR BRANCH SHA <<< "$NEXT"

# Seen before run, so a crash cannot turn into a loop.
date -u +%FT%TZ >> "$SEEN/$SHA"
touch "$SEEN/pr-$PR"

report note "qa-watch: PR $PR ${SHA:0:8}, try $(wc -l < "$SEEN/$SHA")"
"$LOOP/bin/qa-shots" "$BRANCH" > /dev/null 2>&1
if "$LOOP/bin/qa-post" "$PR"; then
  touch "$LOOP/qa/$SHA/posted"
else
  report error "qa-watch: PR $PR ${SHA:0:8} tested but not posted"
fi
exit 0
```

كل قاعدة من الكتاب الخامس هنا بضعة أسطر. `sort -n | head -n 1` هو «الأقدم اختبارًا أولًا، واختبر واحدًا». وسطر `date` يجري قبل `qa-shots`، فإن مات التشغيل بقي الـ commit محسوبًا.

`MAX_TRIES` من عندنا، ولا يوثّقه الكتاب الخامس. العُدّة تعود دائمًا إلى كل ما لم يحصل على PASS أو SKIP. وعلى server آدم الصغير، سيأخذ commit يفشل في كل مرة دورًا إلى الأبد. ثلاث محاولات، ثم ينتظر commit جديدًا. علّمك الفصل 14 هذا الشكل: الحلقة تحتاج إلى رقم خارجها.

والـ commit الذي استقر حكمه ولم يصل إلى الصفحة يُلتقط مرة أخرى، لأن الفلتر يسأل عن `posted`. ما اختُبر ولم يُنشر لم ينتهِ.

## التشغيل، وما حلّ محلّه بديل

::: warn لم يُشغَّل على GitHub
لم يكن هناك pull request حقيقي لهذه المسودة. فرع `gh pr list` في `list_prs` أعلاه مأخوذ من دليل `gh`، ولم يُشغَّل. وبدلًا منه يسرد `QA_SOURCE=bare` الـ branches المسمّاة `pr/<number>` من الـ bare repository، واستعمل `qa-post` بديل الفصل 18. ولا يمكن استبعاد الـ drafts في هذا الوضع، لأن الـ branch لا شيء فيه كهذا. منطق الدورة حقيقي. أما اتصالها بـ GitHub فغير مثبت.
:::

لم نثبّت crontab على هذا الجهاز، وقواعد المختبر تمنع ذلك. فشغّلنا الدورات باليد في حلقة محدودة، تحت `flock -n`، ومعنا أربعة «pull requests» مفتوحة: banner الـ T7 (12)، وسعر الهاتف (21)، والصفحة الفارغة (22)، وتغيير الـ README (23).

```term title="Eight ticks, by hand"
$ export GH=fake-gh QA_SOURCE=bare
$ for i in 1 2 3 4 5 6 7 8; do
>   flock -n qa/tick.lock bin/qa-watch
> done
```

```text title="logs/lane.log"
12:24  note    qa-watch: PR 12 460c6e9a, try 1
12:26  note    qa-watch: PR 21 3058c251, try 1
12:27  result  PR 21: PASS, posted for 3058c251
12:27  note    qa-watch: PR 22 ae821a01, try 1
12:33  note    qa-watch: PR 23 4e1749e3, try 1
12:33  result  PR 23: SKIP, no page touched
12:33  note    qa-watch: PR 22 ae821a01, try 2
12:39  result  PR 22: FAIL, posted for ae821a01
12:39  note    qa-watch: PR 22 ae821a01, try 3
```

اقرأه كما تقرأ جولة الطبيبة. أخذ كل pull request دورًا واحدًا. بعدها فقط عاد الفاشل، لأن PR 22 هو الوحيد الذي لم يستقر أمره. وبعد محاولته الثالثة خرج من الحساب، فلم تفعل الدورتان 7 و8 شيئًا ولم تكتبا شيئًا. الدورة الساكتة دورة جيدة، وهي لا تكلّف شيئًا تقريبًا، فتستطيع تشغيلها كثيرًا.

ثلاثة من أسطر النتيجة غائبة، وهذا `report` يحفظ القاعدة الرابعة من الفصل 7. كنا قد نشرنا PR 12 وPR 22 باليد قبل ذلك بدقائق، والسطر المطابق خلال عشر دقائق يُسقَط. ومع ذلك خرجت الـ statuses والتعليق في كل مرة. وبقي الـ lane قصيرًا، وهذه هي المقايضة التي تعقدها تلك القاعدة.

ذلك السجلّ يُظهر الـ script بعد إصلاحه. أما أول تشغيل لهذه الحلقة فكان أسوأ: PRs 12 و21 و22 عادت كلها ERROR، وهذا سباق `kill` من الفصل 17. وكشف ذلك خطأين آخرين. توقف `qa-post` برسالة `nothing to commit` حين دُفعت الصور نفسها مرة ثانية، ونُشر التعليق مرة في كل محاولة حتى أضفنا `--edit-last`. ويقول الكتاب الخامس عن `fleet-ci` إنه نبت ولم يُصمَّم، ومعه ست نسخ احتياطية تحمل أسماء ستة إصلاحات. الأدوات الصغيرة تكبر هكذا فعلًا.

والآن الفشلان المهمان. الأول، دورتان في وقت واحد:

```term title="A slow tick holds the lock"
$ flock -n qa/tick.lock sleep 5 &
$ flock -n qa/tick.lock bin/qa-watch
$ echo $?
1
```

لم تنتظر الدورة الثانية ولم تعمل. غادرت. هذا معنى `-n`، وبه تحصل مجانًا على قاعدة الكتاب الخامس: تشغيل ثقيل واحد على الجهاز في المرة.

والثاني، قائمة تفشل. أبعدنا الـ bare repository لدورة واحدة، فلم يصل إليه السرد.

```term title="A failed list"
$ flock -n qa/tick.lock bin/qa-watch
$ echo $?
0
$ ls qa | grep FAILED
FAILED-LIST-20261101T124551Z
$ tail -n 1 logs/lane.log
12:45  error   qa-watch could not list pull requests:
FAILED-LIST-20261101T124551Z
```

تخرج الدورة بـ 0، لأن المراقب نفسه أدّى عمله. العلامة وسطر `error` هما طريقة الإبلاغ عن الفشل. وما يجب ألا يفعله أبدًا هو السكوت، فالدورة ذات القائمة الفارغة والدورة ذات القائمة المعطوبة تبدوان متطابقتين ما لم تجعلهما مختلفتين.

## أين تعمل

الدورة ثقيلة لبضع دقائق. لذلك تعمل هكذا على server آدم. **لم ننشئ هذا المستخدم ولم نثبّت هذا السطر هنا.** اطبعه، واقرأه، ونفّذه على جهازك.

```term title="On your own server, not run for this book"
$ sudo useradd --create-home qa
$ sudo -u qa crontab -e
```

```text title="The crontab line, for the qa user"
*/5 * * * * flock -n /home/qa/loop/qa/tick.lock /home/qa/loop/bin/qa-watch >> /home/qa/loop/logs/qa-watch.log 2>&1
```

في الكتاب الأول، الفصل 19، ما يحتاجه cron: مسارات مطلقة وسجلّ. ويعطي الكتاب الخامس في الفصل 13 سبب المستخدم المنفصل: الـ CI على الأسطول يعمل باسم مستخدم مخصَّص للـ CI، منفصل عن المستخدم الذي يشغّل sessions الـ agents. ويُبقي الكتاب الخامس الاختبارات على جهازها الخاص، لأن المجموعة الكاملة قد تستعمل كل الأنوية، فتُبطئ كل ما عداها على الآلة.

وهذا المستخدم موجود لأن الـ pull request code ستشغّله هذه الآلة. خذ هذا بجدية.

- repositories خاصة فقط، مع أشخاص تثق بهم. قال الكتاب الثاني في الفصل 17 لماذا: على repository عام، يعمل pull request من غريب على الـ server عندك.
- لا أسرار في الاختبارات. `fleet-ci` في الكتاب الخامس يحوّل كل secret إلى قيمة فارغة، فلا يستطيع أي pull request أن يقرأ أي credential.
- لا مفاتيح عند ذلك المستخدم غير ما يحتاجه للجلب والنشر.

في نسختنا ثغرة في هذه القاعدة الأخيرة، وعلينا أن نُظهرها. يحتاج `qa-post` إلى token لينشر، و`qa-shots` يشغّل code الـ branch باسم المستخدم نفسه، فيستطيع branch خبيث أن يقرأ ذلك الـ token. نقبل هذا في repository رونزا الصغير الخاص، مع شخصين موثوقين. أما لأي شيء أكبر، فافصل الناشر عن المختبِر في مستخدمَين. لم نبنِ ذلك.

## لماذا cron وليس Actions runner؟

علّمك الكتاب الثاني في الفصل 17 الـ self-hosted runners، فلماذا لا نستعمل واحدًا منها؟

الجواب في الكتاب الخامس، الفصل 14. حين أُقفلت Actions في 4 أكتوبر، كانت الـ self-hosted runners عند الأسطول مثبّتة وتعمل، لكنها بقيت بلا عمل. <span dir="ltr">"The lock is on the account, not on minutes."</span> أي أن القفل على الحساب لا على الدقائق. الـ runner ينتظر أن يسلّمه GitHub مهمة، فإن امتنع GitHub عن تشغيل المهام لم يبقَ لجهازك ما يفعله. أما مهمة cron فلا تحتاج من GitHub إلا ثلاثة أشياء: قراءة القائمة، والدفع، ونشر status. هذا اعتماد أصغر، ويفشل بطريقة تستطيع رؤيتها.

ولـ cron ثمن. لا صفحة لسجلّ التشغيلات، ولا matrix، ولا أحد غيرك يصونه. ولمتجر واحد و server واحد هذه مقايضة عادلة.

::: try
1. افتح ثلاثة branches وشغّل الدورات باليد. اكتب من اختُبر وبأي ترتيب، قبل أن تقرأ السجلّ.
2. اكسر السرد عن قصد. تأكد أنك تحصل على علامة وسطر `error`.
3. اقتل دورة بالـ PID بينما `qa-shots` يعمل. شغّل دورة أخرى. ينبغي ألا يبدأ الـ commit من الصفر، وأن يتوقف بعد ثلاث محاولات.
:::

::: key
`qa-watch` دورة واحدة: اسرد الـ pull requests المفتوحة، وأبقِ التي لم يستقر أمرها، وخذ الأقدم اختبارًا، وعلّمه «شوهد»، واختبره، وانشره، وتوقف. يُبقي `flock -n` تشغيلًا واحدًا على الجهاز. والقائمة الفاشلة تترك علامة، ولا تعني أبدًا «لا شيء يُفعل». شغّله من cron باسم مستخدم مخصَّص، ولا تترك أسرارًا في متناول الاختبارات.
:::

::: ahmed
كل ما أشغّله اليوم، أجهزة تبني وتختبر وتنشر وأنا نائم، نما من scripts صغيرة فيها هذه العادات. الأتمتة ليست ذكاءً. هي حذر يظل يعمل وأنت خارج الغرفة.
:::
