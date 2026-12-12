%% track: devops
%% kicker: اسأل النسخة التي تعمل
# النشر عند الأخضر

وافقت رونزا على الـ banner. ودمجه آدم. طبع script النشر عنده `switched to b4ad5f09` وخرج بـ 0، فأغلق اللابتوب.

فتحت رونزا متجر الـ staging على هاتفها. لا banner.

حدّثت الصفحة. جرّبت اللابتوب. ثم أرسلت إلى آدم الجملة التي علّمها إياها في الكتاب الثالث، وكانت جملة جيدة: «على الـ staging، banner التخفيض غير موجود، على الهاتف واللابتوب، منذ الدمج الذي عملته.»

قال آدم: «لكنه نُشر. هو قال ذلك.»

هذا الفصل عن تلك الجملة. كل ما سبق كان عن جودة التغيير. والآن التغيير جيد، والسؤال أبسط وأصعب: هل يعمل فعلًا؟

## الـ pollers، وأفضل تحذير في الأسطول

يسمّي الكتاب الخامس هذه الأداة **poller** (الفصل 15): script صغير مجدول يستيقظ كل بضع دقائق، ويسأل سؤالًا واحدًا، «هل على branch النشر commit جديد؟»، فإن كان الجواب نعم حمله حتى يصير تطبيقًا يعمل. وهذا أنظف مثال في الأسطول، كما كان يوم جرى البحث للكتاب الخامس.

```flow dir=v caption="دورة واحدة من poller في الأسطول، من الكتاب الخامس"
commit جديد؟ | يقارن أحدث commit على main بالمسجَّل على أنه حيّ.
هل هو أخضر؟ | يشغّل job الاختبار الخاص بالـ repository نفسه.
البناء | يبني الـ image، ورقم الـ commit مثبَّت في داخلها.
الدفع | يدفعها إلى الـ registry ويدوّن الـ digest.
النشر | على خادم التطبيق، ينشر من تلك الـ image، بالـ digest.
الإثبات | يسأل عنوان الصحة في الموقع الحيّ: أي commit تخدم؟
التذكّر | يسجّل الـ commit على أنه حيّ. وينشر سطر `deploy`.
```

إن فشلت أي خطوة فالـ commit ليس حيًّا، والـ lane يقول ذلك. وإن فشل الـ commit نفسه مرتين رُكن جانبًا: لا محاولات أخرى حتى يصل commit أحدث. فلا يُعاد بناء commit معطوب كل دقيقتين طوال الليل.

وفي poller آخر الجملة التي يقوم عليها هذا الفصل:

<blockquote dir="ltr"><p>Never trust [the build script's] exit code. The [platform] once went green for weeks while prod served old code; this is exactly the check that catches it.</p></blockquote>

أي: لا تثق أبدًا برمز الخروج من [script البناء]. فقد ظلت [المنصة] خضراء أسابيع والـ production يخدم code قديمًا، وهذا بالضبط الفحص الذي يكشف ذلك.

أسابيع كاملة وكل نشر يعلن النجاح، والمستخدمون ينظرون إلى code قديم. الاختبار الوحيد الموثوق للنشر أن تسأل التطبيق الذي يعمل: من أنت؟

## نسختنا أصغر، عن قصد

ينشر الأسطول images بالـ digest، وهو بصمة البايتات نفسها، فيكون ما اختُبر هو ما يعمل. أما نحن فنستعمل مجلدًا باسم الـ commit تحت `releases/<sha>/`. هذا **تبسيط من عندنا** وليس طريقة الأسطول. المجلد يمكن تعديله بعد بنائه، والـ digest لا يمكن. ولمتجر صغير واحد على server واحد هذه مقايضة عادلة، وحين تتجاوزها سيدلّك الكتاب الخامس في الفصل 15 على الطريق.

وفي تعليق أحد الـ pollers عادة تستحق النسخ: <span dir="ltr">"There is NO staging hop, because [the workflow] has none ... I did not invent one."</span> أي: لا توجد محطة staging لأن [الـ workflow] ليس فيه واحدة، ولم أخترع واحدة. الـ script يحاكي ما يفعله الـ repository فعلًا. أما نسخة الـ staging عندنا فموجودة لأن متجر رونزا يحتاج إلى مكان آمن يتعلّم فيه هذا، على port خاص به. لا شيء في هذا الكتاب ينشر إلى production. والفصل 21 يتناول من يقرّر ذلك.

الشيء الوحيد الذي لا يمكننا تبسيطه هو الإثبات. لا بد أن يعرف التطبيق الـ commit الخاص به. فالبناء يكتب ملفًا، والـ server يقرؤه مرة واحدة حين يبدأ:

```javascript title="serve.js, the two additions"
// The build writes this file. Read once, at start, and never again.
const COMMIT = fs.existsSync(path.join(__dirname, "COMMIT"))
  ? fs.readFileSync(path.join(__dirname, "COMMIT"), "utf8").trim() : "unknown";

  if (url === "/health") {
    res.writeHead(200, { "Content-Type": "application/json" });
    return res.end(JSON.stringify({ commit: COMMIT }));
  }
```

عبارة «مرة واحدة» مهمة. لو قرأ الـ server ملف `COMMIT` عند كل طلب، لأبلغ بما يقوله المجلد الآن، وقد لا يكون ذلك ما يشغّله الـ process. وينقل الكتاب الخامس تعليقًا عن الفخ نفسه، يشرح لماذا يفحص ذلك الـ script هذا الحقل لا تصوّر الخادم عن النسخة الحالية: فحص الحقل الآخر <span dir="ltr">"would pass on the wrong thing"</span>، أي سينجح على الشيء الخطأ.

## الـ poller

```bash title="bin/deploy-poll"
#!/bin/bash
# deploy-poll: one tick. New commit, green, build, switch, prove.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
SHOP=$LOOP/shop
STATE=$LOOP/state
STAGING=http://127.0.0.1:${STAGING_PORT:-8290}

git -C "$SHOP" fetch -q origin \
  || { report error "deploy-poll: cannot reach the remote"; exit 0; }
SHA=$(git -C "$SHOP" rev-parse origin/main)
LIVE=$(cat "$STATE/deployed-sha" 2>/dev/null)
SHORT=${SHA:0:8}

[ "$SHA" = "$LIVE" ] && exit 0
[ -f "$STATE/parked-$SHA" ] && exit 0

not_deployed() {  # not_deployed <why>: count it, park it on the second
  COUNT=$(( $(cat "$STATE/tries-$SHA" 2>/dev/null || echo 0) + 1 ))
  echo "$COUNT" > "$STATE/tries-$SHA"
  report error "shop@$SHORT NOT deployed (attempt $COUNT/2): $1"
  [ "$COUNT" -ge 2 ] && touch "$STATE/parked-$SHA"
  exit 0
}

# Green? The same check.sh, on this exact commit.
Q=$LOOP/qa/$SHA
mkdir -p "$Q"
[ "$(cat "$Q/specs" 2>/dev/null)" = 0 ] || "$LOOP/bin/qa-specs" "$SHA" "$Q/specs"
[ "$(cat "$Q/specs")" = 0 ] || not_deployed "check failed"

# Build: one folder per commit, with the commit written inside it.
R=$LOOP/releases/$SHA
if [ ! -d "$R" ]; then
  mkdir -p "$R"
  git -C "$SHOP" archive "$SHA" | tar -x -C "$R"
  echo "$SHA" > "$R/COMMIT"
fi

# Switch. Its exit code is recorded and not believed.
"$LOOP/bin/deploy-step" "$SHA" || not_deployed "deploy step failed"
sleep 1

# Prove it: ask the running copy which commit it is serving.
SERVED=$(curl -s --max-time 5 "$STAGING/health" | jq -r .commit 2>/dev/null)
[ "$SERVED" = "$SHA" ] || not_deployed "health reports ${SERVED:0:8}"

echo "$SHA" > "$STATE/deployed-sha"
report deploy "[staging] shop@$SHORT live, health reports this commit"
```

اقرأ نهايته. يُكتب `deployed-sha` في الأخير، وبعد أن تسمّي النسخة التي تعمل هذا الـ commit بالضبط. نجاح `deploy-step` لا يكسب الـ commit شيئًا. ذاكرة ما هو حيّ سجلّ إثبات، وليست سجلّ محاولات.

ويُبقي الـ script سطر الفشل على شكله في الكتاب الخامس، `NOT deployed (attempt 1/2)`، مع السبب.

## T8: نشر كذب

هذا أول `deploy-step` كتبه آدم. يبدو سليمًا. الـ release مجلد، و`current` رابط إلى مجلد، فلننقل الرابط.

```bash title="bin/deploy-step, first version"
#!/bin/bash
# deploy-step <sha>: first version. Point staging at the new release.
LOOP=${LOOP:-$HOME/loop}
ln -sfn "$LOOP/releases/$1" "$LOOP/releases/current"
echo "switched to ${1:0:8}"
```

شغّلنا نسخة الـ staging باليد من `releases/current`، ودوّرنا دورة واحدة على الـ commit الذي تحمله أصلًا. وأثبت ذلك أن المسار سليم حين يسير كل شيء كما ينبغي.

```term title="The first tick, and the proof"
$ curl -s localhost:8290/health
{"commit":"9fbece0dd150b829a3117d985a4a27ef9de0850a"}
$ deploy-poll
switched to 9fbece0d
$ tail -n 1 logs/lane.log
12:46  deploy  [staging] shop@9fbece0d live, health reports
this commit
```

ثم دمج آدم T7 ودفع. دمجه إنسان، كما يفعل إنسان دائمًا في هذا الكتاب. الدورة التالية:

```term title="T8, three ticks"
$ deploy-poll
switched to b4ad5f09
$ echo $?
0
$ deploy-poll
switched to b4ad5f09
$ deploy-poll
$ tail -n 2 logs/lane.log
12:47  error   shop@b4ad5f09 NOT deployed (attempt 1/2): health
reports 9fbece0d
12:47  error   shop@b4ad5f09 NOT deployed (attempt 2/2): health
reports 9fbece0d
```

طبعت الخطوة `switched to b4ad5f09` مرتين، وخرجت بـ 0 مرتين. وقال عنوان الصحة `9fbece0d` في المرتين. ولم تقل الدورة الثالثة شيئًا، لأن الـ commit رُكن جانبًا.

ذهب آدم ونظر في الدليل:

```term title="What the link said, and what the shop said"
$ readlink releases/current | tail -c 41
b4ad5f0980c60e5d10da323cab71c4feba685bc3
$ curl -s localhost:8290/health
{"commit":"9fbece0dd150b829a3117d985a4a27ef9de0850a"}
$ curl -s localhost:8290/ | grep -c sale-banner
0
```

الرابط صحيح. نظام الملفات يقول إن الـ commit الجديد في مكانه. ولو تحقّق أحد من النشر بالنظر إلى الرابط، لذهب إلى بيته مطمئنًا. والسطر الأخير هو شكوى رونزا في صورة رقم: صفر banner في المتجر الذي يعمل.

السبب صغير. حين يشغّل Node الملف `serve.js`، يحوّل الرابط إلى مجلد حقيقي، ويبقى `__dirname` ذلك المجلد الحقيقي طوال عمر الـ process. نقل الرابط لا يفعل شيئًا لـ server يعمل أصلًا. كان ذلك الـ process هو الـ release القديم، وبقي الـ release القديم.

هذه أسابيع الأخضر في الكتاب الخامس بصورة مصغّرة. زرعنا هذا النقص عن قصد، فكشفه الفحص في دورة واحدة. ما كان الـ exit code ليخبرنا أبدًا. ومن دون سطر الصحة، كان poller آدم سيكتب `deployed-sha` ويُظهر سطرًا أخضر ما دام أحد يهتم بالنظر.

## الإصلاح

لا بد من استبدال الـ process الذي يعمل. يوقف `deploy-step` الجديد الـ server القديم بالرقم الذي حفظه، وينتظر حتى يختفي فعلًا (درس الفصل 17)، ثم يشغّل الجديد.

```bash title="bin/deploy-step"
#!/bin/bash
# deploy-step <sha>: start the new release, stop the old one by its PID.
LOOP=${LOOP:-$HOME/loop}
PIDFILE=$LOOP/state/staging.pid
PORT=${STAGING_PORT:-8290}

OLD=$(cat "$PIDFILE" 2>/dev/null)
if [ -n "$OLD" ] && [ -d "/proc/$OLD" ]; then
  kill "$OLD"
  while [ -d "/proc/$OLD" ]; do sleep 0.2; done
fi

ln -sfn "$LOOP/releases/$1" "$LOOP/releases/current"
cd "$LOOP/releases/current" || exit 1
PORT=$PORT nohup node serve.js >> "$LOOP/logs/staging.log" 2>&1 &
echo $! > "$PIDFILE"
echo "switched to ${1:0:8}, pid $!"
```

أوقف بالـ PID. ولا تستعمل أبدًا `pkill node`. على جهاز مشترك، القتل بالاسم يصيب أعمال غيرك، وهذا ما قاله الكتاب الثالث في الفصل 20.

الـ commit المركون يبقى مركونًا حتى يتغيّر شيء. الـ poller في الكتاب الخامس ينتظر commit أحدث. أما هنا فالـ commit سليم والأداة هي المخطئة، فرفع آدم الركن باليد، عن قصد، بحذف ملفَّي العلامة. هذا قرار إنسان، وينبغي أن يبدو كذلك.

```term title="T8, proved"
$ rm state/parked-b4ad5f09* state/tries-b4ad5f09*
$ deploy-poll
switched to b4ad5f09, pid 4023807
$ tail -n 1 logs/lane.log
12:50  deploy  [staging] shop@b4ad5f09 live, health reports
this commit
$ curl -s localhost:8290/health
{"commit":"b4ad5f0980c60e5d10da323cab71c4feba685bc3"}
$ curl -s localhost:8290/ | grep -c sale-banner
1
$ deploy-poll
$ echo $?
0
```

banner واحد. والدورة الأخيرة لم تفعل شيئًا ولم تكتب شيئًا، لأن الـ commit الحيّ وأحدث commit صارا متطابقين.

كانت تلك محاولتنا الثانية لهذا الإصلاح، والأولى تستحق سطرًا. طبع `deploy-step` رقم PID جديدًا وخرج بـ 0، وظلّ عنوان الصحة يسمّي الـ commit القديم. فحين شغّلنا نسخة الـ staging باليد كنا قد حفظنا رقم wrapper shell صغير لا رقم Node، فلم توقف الخطوة شيئًا، ومات الـ server الجديد لأن الـ port مشغول. كشف سطر الصحة خطأنا نحن، في الدورة نفسها وبالطريقة نفسها. قرأنا الرقم الحقيقي من `ss -ltnp`، وأوقفنا ذلك الـ process، وأعدنا التشغيل.

حدّثت رونزا هاتفها. ها هو.

## تركه يعمل

سطر الـ crontab على شكل سطر الفصل 19، وللأسباب نفسها. ويقول الكتاب الخامس الشيء نفسه عن pollers الأسطول: سطر cron يبدأ بـ `flock`، فإن طال النشر تخطّت الدورات التالية دورها. لم نثبّت هذا على جهاز المختبر، وشغّلنا كل دورة باليد.

```text title="The crontab line, on your own server, not run here"
*/3 * * * * flock -n /home/qa/loop/state/deploy.lock /home/qa/loop/bin/deploy-poll >> /home/qa/loop/logs/deploy.log 2>&1
```

يعطيك هذا الفصل الآلة، ولا يعطيك الإذن بعد. `deploy-poll` هنا ينشر كل ما يصل إلى `main` إلى نسخة staging. أما ما يجوز أن يتجاوز ذلك من دونك فقرار وليس script، وهو موضوع الفصل القادم.

::: note AQ Builder
بهذا أثبت النشر: أسأل عنوان الصحة الحيّ أي commit يخدم، ولا يُسجَّل الـ commit على أنه حيّ حتى يسمّيه.
:::

::: try
1. أضف `/health` إلى مشروعك، يبلغ عن commit كُتب وقت البناء.
2. اكتب خطوة نشر تخرج بـ 0 ولا تغيّر شيئًا. هل يكشفها الـ poller عندك؟
3. اجعل commit يفشل مرتين وشاهده يُركن. ثم قرّر كيف يرفع الإنسان الركن، واكتب ذلك.
:::

::: key
النشر يُثبت بسؤال النسخة التي تعمل أي commit تخدم، ولا يُثبت بغير ذلك. الـ exit code والرابط قالا نعم معًا والـ code القديم يعمل. لا يسجّل `deploy-poll` الـ commit على أنه حيّ إلا بعد أن يسمّيه `/health`، ويركن الـ commit جانبًا بعد فشلين.
:::

::: ahmed
النشر المخيف هو النشر النادر. حين تنشر مرة كل شهر، تحمل كل مرة مئة تغيير ولا تعرف أيها عطّل ماذا. وحين تنشر عشر مرات في اليوم، تحمل كل مرة تغييرًا واحدًا صغيرًا. اجعله عاديًّا إلى حدّ الملل.
:::
