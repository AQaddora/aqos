%% part: الجزء الثالث: للمحترفين | الحلقة على server. صور تصل إلى من يقرّر، وفحوص تبدأ وحدها، ونشر يثبت نفسه.
%% partkicker: المسار الثالث
%% track: devops
%% kicker: احكم على التغيير لا على الـ code
# قبل وبعد

استأجر آدم server صغيرًا بنظام Linux في ذلك الأسبوع. لم تسأل رونزا عن نوعه. هي لم تقرأ diff في حياتها ولا تنوي أن تبدأ، وكان معنى هذا حتى الآن شيئًا واحدًا: حين يقول آدم إن التغيير جاهز، تأخذ كلامه كما هو.

قالت: «لا أريد أن أقرأه. أريد أن أراه. كيف كان شكل المتجر قبل، وكيف صار الآن؟ على هاتفي.»

طلب معقول من آلة. صورتان جنبًا إلى جنب. رونزا تعرف متجرها أكثر من أي أحد. تستطيع أن تنظر إلى الصورتين وتقول نعم أو لا من دون أن تعرف ما هو الـ stylesheet، وستلتقط أشياء لم يُكتب لها أي اختبار.

هذا الجزء من الكتاب عن نقل الحلقة إلى ذلك الـ server. ونبدأ بالصور، لأنها تغيّر من يستطيع المشاركة.

وللكتاب الخامس العادة نفسها. في الرسالة الصوتية في الفصل 2، وصلت لقطات الشاشة إلى أحمد على Telegram قبل رفع أي نسخة، وفي مساء ذلك اليوم ثبّتها قاعدةً دائمة لذلك التطبيق. وكما هو موثّق في الكتاب السابق، تنشر الـ QA على lane واحد شبكة قبل وبعد على الـ pull request بثلاث لغات (الكتاب الخامس، الفصل 13). هذه الشبكة ادّعاء ننقله من الكتاب السابق. لم نرَها تعمل، وشبكتنا بلغة واحدة.

## كيف يختلف هذا عن baseline الكتاب الثالث

علّمك الكتاب الثالث في الفصل 20 الـ baseline: صورة مخزّنة في الـ repository، يقارَن بها كل تشغيل لاحق. وهي تجيب عن سؤال: «هل تغيّر شيء منذ التُقطت الصورة؟» الآلة هي التي تقارن، وعلى إنسان أن يحدّث الصورة عن قصد.

أما قبل وبعد فيسأل سؤالًا آخر: «ماذا فعل هذا التغيير؟» لا شيء يُخزَّن. نبني الـ commit الذي بدأ منه الـ branch ونصوّره، ثم نبني الـ branch ونصوّره. الأساس جديد دائمًا، فلا يظهر في الصورة تغيير الأمس الذي لا علاقة له بهذا. ولا تقارن آلة. يقارن إنسان.

| | الـ baseline، الكتاب الثالث | قبل وبعد |
|---|---|---|
| ما يُحفظ بين التشغيلات | نعم، في الـ repository | لا شيء |
| من يقارن | البكسلات، في Playwright | عينا رونزا |
| يحسن | التقاط ما لم يقصد أحد تغييره | إظهار ما قصد أحدهم تغييره |

تحتاج الاثنين. يظل `check.sh` يشغّل اختبار الـ baseline، ولهذا يحمل branch الخاص بـ T7 نسخة محدّثة من `shop-linux.png`.

## commit واحد، مجموعة صور واحدة

يخدم `qa-photo` الـ commit المحدَّد من نسخة مؤقتة، ويسلّمه إلى `shoot.js` من الفصل 16.

```bash title="bin/qa-photo"
#!/bin/bash
# qa-photo <commit> <out-dir> <route...>: serve that commit, photograph it.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
SHA=$1; OUT=$2; shift 2
PORT=${PORT:-8190}

# A server already on this port would be photographed by mistake.
if (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null; then
  echo "port $PORT is busy" >&2; exit 2
fi

TREE=$(mktemp -d "$LOOP/work/qa-XXXXXX")
git -C "$LOOP/shop" worktree add -q --detach "$TREE" "$SHA" || exit 2
SERVER=
cleanup() {
  # kill only asks. wait lasts until the port is really free.
  [ -n "$SERVER" ] && { kill "$SERVER"; wait "$SERVER"; } 2>/dev/null
  git -C "$LOOP/shop" worktree remove --force "$TREE"
}
trap cleanup EXIT

(cd "$TREE" && exec node serve.js > server.log 2>&1) &
SERVER=$!
for _ in 1 2 3 4 5 6 7 8 9 10; do
  (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null && break
  sleep 0.5
done

NODE_PATH="$LOOP/shop/node_modules" LOOP="$LOOP" \
  node "$LOOP/bin/shoot.js" "http://127.0.0.1:$PORT" "$OUT" "$@"
```

اختبار الـ port المشغول هو درس الفصل 15 من جديد. و`exec` داخل القوسين تجعل `$!` رقم الـ server نفسه، فيصيب الإيقاف في `cleanup` ذلك الـ process ولا شيء غيره. ولسطر `wait` قصة، وهي قادمة.

## الزوج

يحلّ `qa-shots` محلّ `qa-one` من الفصل 16. يجد النقطة التي ترك فيها الـ branch فرع `main`، ويسأل `qa-routes` عمّا لمسه التغيير، ويصوّر الـ commit القديم والجديد، ويشغّل مواصفات الاختبار، ثم يسلّم المجلد إلى `qa-verdict`. وتمرّ المواصفات عبر مساعد صغير واحد.

```bash title="bin/qa-specs"
#!/bin/bash
# qa-specs <sha> <out-file>: run check.sh on that commit, keep its exit code.
LOOP=${LOOP:-$HOME/loop}
SHOP=$LOOP/shop
TREE=$(mktemp -d "$LOOP/work/qa-XXXXXX")
git -C "$SHOP" worktree add -q --detach "$TREE" "$1" || exit 2
ln -s "$SHOP/node_modules" "$TREE/node_modules"
(cd "$TREE" && ./check.sh > "$2.log" 2>&1)
echo $? > "$2"
git -C "$SHOP" worktree remove --force "$TREE"
```

```bash title="bin/qa-shots"
#!/bin/bash
# qa-shots <branch>: before and after, at laptop and phone widths.
# Writes qa/<sha>/ and exits with qa-verdict's code.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
case $LOOP in /*) ;; *) echo "LOOP must be absolute"; exit 2 ;; esac
BRANCH=${1:?usage: qa-shots <branch>}
SHOP=$LOOP/shop

git -C "$SHOP" fetch -q origin || exit 2
HEAD=$(git -C "$SHOP" rev-parse "origin/$BRANCH") || exit 2
BASE=$(git -C "$SHOP" merge-base origin/main "$HEAD") || exit 2
Q=$LOOP/qa/$HEAD

# Nothing is kept between runs: each one starts from an empty folder.
set -e; rm -rf "$Q/before" "$Q/after" "$Q/routes" "$Q/specs" "$Q/finished"; set +e
mkdir -p "$Q"
echo "$BASE" > "$Q/base"
"$LOOP/bin/qa-routes" "$BASE" "$HEAD" > "$Q/routes" || exit 2

if [ -s "$Q/routes" ]; then
  mapfile -t ROUTES < "$Q/routes"
  if ! "$LOOP/bin/qa-photo" "$BASE" "$Q/before" "${ROUTES[@]}" \
    || ! "$LOOP/bin/qa-photo" "$HEAD" "$Q/after" "${ROUTES[@]}"; then
    exec "$LOOP/bin/qa-verdict" "$HEAD"     # no marker, so ERROR
  fi

  "$LOOP/bin/qa-specs" "$HEAD" "$Q/specs"
fi

touch "$Q/finished"
exec "$LOOP/bin/qa-verdict" "$HEAD"
```

`merge-base` هو الـ «قبل» الصادق. أما `main` كما هو اليوم فسيجرّ معه كل ما دُمج منذ تفرّع الـ branch، فتُطالَب رونزا بالحكم على تغييرات ليست هذا التغيير.

## T7: الـ banner

تريد رونزا سطرًا في أعلى المتجر يقول إن الكرسي معروض بسعر مخفّض. كتبه آدم، وحدّث الـ baseline، ودفع الـ branch وشغّل الزوج. وزرعنا خطأً واحدًا لهذا الفصل: `white-space: nowrap` في style الـ banner، من ذلك النوع الذي يبدو سليمًا على اللابتوب.

```term title="T7, first version"
$ qa-shots sale-banner
PASS
$ ls qa/b8a6918f*/
after  base  before  finished  routes  specs  specs.log  verdict  why
$ ls qa/b8a6918f*/after/*.png
contact-laptop.png  contact-phone.png  home-laptop.png  home-phone.png
```

PASS، في 90 ثانية على جهاز مزدحم بالعمل. كل مسار رُسم، وكل صورة موجودة، وكل مواصفة اختبار نجحت. ثم فتحت رونزا الزوج على هاتفها.

```shot src="loop-t7-phone-first" caption="T7، النسخة الأولى، بعرض الهاتف، مخرجات `qa-shots` الحقيقية بعد القص. اليسار قبل واليمين بعد. يتوقف الـ banner عند `1,606.50 I` وتُقطع نهاية الجملة."

```

قالت: «مكتوب: الآن ألف وستمئة وستة، ثم حرف I. أين البقية؟»

لم يكتب أحد اختبارًا لتلك الجملة. وما كان للحكم أن يعرف. PASS يعني أن الصفحة رُسمت، وأن الصور موجودة، وأن مواصفات الاختبار نجحت. لا يعني أن الصفحة صحيحة، ولم يدّعِ ذلك يومًا. وهذا الحكم هو سبب وجود الصورة.

أزال آدم القاعدتين المسؤولتين ودفع.

```shot src="loop-t7-phone-fixed" caption="T7، النسخة الثانية، بالعرض نفسه. اليسار قبل واليمين بعد. ينزل الـ banner إلى سطر ثانٍ وتظهر الجملة كاملة."

```

نظرت رونزا قدر ما تحتاجه لقراءة هذه الجملة. «نعم.»

هذا هو التحوّل الذي وعد به الفصل. لم تقرأ سطرًا واحدًا من التغيير، ووجدت العيب، ووافقت على الإصلاح. وحكمت عليه من هاتفها، الشاشة التي سيراه الناس عليها.

## الـ ERROR الذي كان من عندنا

لم يمرّ التشغيل الثاني بهذه السهولة، وقد احتفظنا به.

```term title="T7, second version, the first attempt"
$ qa-shots sale-banner
!! port 8190 is busy
ERROR
$ echo $?
2
```

لم يكن شيء آخر على ذلك الـ port. وبعد دقيقة نجح التشغيل. ثم تكرّر الأمر نفسه على عدة branches معًا في عمل الفصل القادم، ودائمًا عند الصورة الثانية.

هذا ما كان يجري. أنهى `qa-photo` صور «قبل» وأرسل `kill` إلى الـ server. والسطر التالي مباشرة في `qa-shots` شغّل `qa-photo` لصور «بعد»، وأول ما يفعله أن يطرق الـ port. لكن `kill` مجرد طلب. فلبضع ميلي ثوانٍ ظل الـ server القديم يجيب، فأدّى اختبار الـ port المشغول عمله بأمانة ورفض.

لم يكن في أول نسخة من `cleanup` أي `wait`. ومعه يبقى الـ script حتى يختفي الـ process فعلًا، ولم يعد ذلك الخطأ في أي تشغيل بعدها. وكان الحكم على حق من البداية: قال ERROR، فعرف آدم أن ينظر إلى الجهاز لا إلى الـ banner. علّمك الكتاب الأول في الفصل 16 أن توقف الـ process برقمه. وهذا هو التفصيل الذي لم يذكره: الإيقاف يأخذ وقتًا، والـ script ينبغي أن ينتظره.

::: try
1. شغّل `qa-shots` على أي branch وافتح صورتي الهاتف جنبًا إلى جنب.
2. اعرض الزوج على شخص لا يقرأ الـ code، واسأله فقط: «هل هذا ما أردت؟»
3. ازرع جملة تُقطع بعرض الهاتف. شاهدها تحصل على PASS. وتذكّر ذلك في المرة القادمة التي يُشعرك فيها الحكم بالأمان.
:::

::: key
قبل وبعد يُظهر ما فعله تغيير واحد: صوّر الـ commit الذي خرج منه الـ branch، وصوّر الـ branch، ولا تحفظ شيئًا بين التشغيلات. PASS يقول إن الصفحة رُسمت وإن الصور موجودة. ولا يقول إن الصفحة صحيحة. لهذا يذهب الزوج إلى إنسان، ولهذا لا يحتاج ذلك الإنسان إلى قراءة الـ code.
:::

::: ahmed
افتح وضع الهاتف قبل أن تُري الصفحة لأي أحد.

اللابتوب أكثر الشاشات مجاملة لصفحتك. فيه مكان لكل خطأ ارتكبته. ثم ترسل الرابط إلى شخص ما، فيفتحه على هاتف، فهناك يفتح الناس الروابط.
:::
