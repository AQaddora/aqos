%% track: dev
%% kicker: عُد بالصحن الفارغ
# لا صورة، لا حكم

دفع آدم تغييرًا صغيرًا يوم الجمعة وسأل الـ agent كيف يبدو.

قال: «كل شيء تمام.»

كانت رونزا قد توقّفت عن قبول هذه الجملة منذ الفصل 2 تقريبًا. فكتبت السؤال الذي صارت تسأله عن كل شيء: «أرِني.»

لم يكن هناك ما يُرى. عند الـ agent إحساس بالـ code وسطر أخضر من فحص. وقد أظهر الفصل 15 كم يساوي ذلك: قد يكون الفحص أخضر على الـ server الخطأ، وأخضر مرة أخرى على تغيير لم يفعل شيئًا.

في هذا الفصل ينتهي دور الـ agent في القرار. نبني حكمًا لا يصدره أي agent. script صغير يقرأ ملفات من مجلد، والملفات إما موجودة وإما غير موجودة.

## العقد

يصف الكتاب الخامس عُدّة QA لها عقد واضح وضوحًا غير معتاد (الفصل 13). قُرئت وثيقة تصميمها يوم جرى البحث للكتاب الخامس. أما الجهاز الذي تعمل عليه فتعذّرت مشاهدته، فسلوكها الحي «كما هو موثّق». والذي يهمّنا هو التصميم، لأنه جيد وتستطيع نسخه.

توجد أربعة أحكام بالضبط، وكل واحد يعرَّف بما شوهد فعلًا.

```cards cols=2 caption="الأحكام الأربعة، كما يوثّقها الكتاب الخامس"
[SKIP] لا شيء يُنظر إليه | التغيير لم يلمس واجهة المستخدم.
[PASS] شوهد وأخضر | اختير مسار واحد على الأقل، والتُقطت كل صورة منتظَرة، ونجحت مواصفات الاختبار.
[FAIL] شيء خطأ | صور ناقصة، أو مواصفة فشلت.
[ERROR] الاختبار نفسه انكسر | الـ checkout، أو البناء، أو التطبيق، أو الـ runner انهار. وهذا لا يقول شيئًا عن التغيير.
```

وجملة واحدة من تلك الوثيقة فيها الفكرة كلها:

<blockquote dir="ltr" style="text-align:left"><p>There is no path to a green PASS backed by zero or short screenshots, or by a crashed run.</p></blockquote>

أي: لا يوجد طريق إلى PASS أخضر يستند إلى صفر لقطات أو لقطات ناقصة، أو إلى تشغيل انهار.

وقاعدتان تسدّان الثغرات. الأولى <span dir="ltr">"A blank shot is worse than none"</span>، أي أن اللقطة الفارغة أسوأ من عدمها: صورة لصفحة بيضاء فارغة ستُحسب ملتقَطة لو لم يفحصها أحد، فلا بد أن يثبت كل مسار أنه رُسم فعلًا قبل أن تُحسب صورته. والثانية أن FAIL منفصل عن ERROR. ويقول ملف steer ينقله الكتاب الخامس لماذا: <span dir="ltr">"If a job fails for a box reason rather than a code reason, fix the box or the tool, say so on the PR, and do not call it red."</span> أي: إن فشلت مهمة لسبب في الجهاز لا في الـ code، فأصلح الجهاز أو الأداة، وقل ذلك على الـ PR، ولا تسمِّها حمراء. لوم الـ code على آلة اختبار معطوبة يرسل الكاتب ليطارد خطأً لا وجود له.

::: analogy
ذوّاق الطعام عند الملك في الكتاب الخامس لا يكفيه أن يقول «ذقته وهو سليم». عليه أن يعود بالصحن الفارغ. وإن وقع الصحن منه على الدرج، فالتقرير الصادق ليس «الطعام فاسد» ولا «الطعام طيّب». هو «أوقعتُ الصحن». وهذا هو ERROR.
:::

## اختبر حيث وقع التغيير

للعُدّة ملف اسمه `routing.json` يربط الملفات المتغيّرة بالمسارات التي تتأثر بها، فلا يصوّر تغيير سطر واحد في زاوية المنتج كله. وملفنا صغير. المسار عندنا صفحة، ومعها الشيء الواحد الذي لا بد أن يكون فيها.

```json title="qa/routing.json"
{
  "routes": {
    "home":    { "path": "/", "must": ".product-card" },
    "contact": { "path": "/", "must": "#contactForm", "shot": "#contactForm" }
  },
  "rules": [
    { "match": "^(index\\.html|styles\\.css|main\\.js|serve\\.js)$",
      "routes": ["home", "contact"] },
    { "match": "^(api|img)/", "routes": ["home"] }
  ]
}
```

script صغير يشغّل `git diff --name-only` بين commit وآخر ويطبع المسارات التي تطابق تلك الملفات.

```bash title="bin/qa-routes"
#!/bin/bash
# qa-routes <base> <head>: which routes did this change touch?
LOOP=${LOOP:-$HOME/loop}
FILES=$(git -C "$LOOP/shop" diff --name-only "$1" "$2") || exit 2
jq -r --arg files "$FILES" '
  ($files | split("\n")) as $changed | .rules[] | .match as $m
  | select(any($changed[]; test($m))) | .routes[]
' "$LOOP/qa/routing.json" | sort -u
```

لمتجر رونزا صفحة واحدة، فالمساران كلاهما `/`، و`contact` يصوّر النموذج وحده. الذي تحتفظ به هو الشكل. وحين تصير للمتجر صفحة ثانية، يصير لها سطر هنا.

## المصوّر

`shoot.js` هو الجزء الوحيد الذي يفتح متصفّحًا. يكتب صورة واحدة وملف JSON صغيرًا لكل مسار وعرض، ويتأكد أن المسار رُسم قبل أن يثق بالصورة.

```javascript title="bin/shoot.js"
// shoot.js <url> <out-dir> <route...>: one picture and one JSON
// per route and width. Exits 2 if the run itself crashes.
const fs = require('fs');
const { chromium } = require('playwright');
const [url, out, ...names] = process.argv.slice(2);
const routing = JSON.parse(fs.readFileSync(
  process.env.LOOP + '/qa/routing.json'));
const WIDTHS = { laptop: [1280, 800], phone: [390, 780] };

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  for (const name of names) {
    const route = routing.routes[name];
    for (const [label, [width, height]] of Object.entries(WIDTHS)) {
      const page = await browser.newPage({ viewport: { width, height } });
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      page.on('response', r => {
        if (r.status() >= 400) errors.push(r.status() + ' ' + r.url());
      });
      await page.goto(url + route.path, { waitUntil: 'networkidle' });

      // The route must have really drawn before its picture counts.
      const must = page.locator(route.must).first();
      const rendered = await must.isVisible();
      const base = `${out}/${name}-${label}`;
      if (rendered && route.shot) {
        await page.locator(route.shot).screenshot({ path: base + '.png' });
      } else {
        await page.screenshot({ path: base + '.png', fullPage: true });
      }
      fs.writeFileSync(base + '.json', JSON.stringify({ rendered, errors }));
      await page.close();
    }
  }
  await browser.close();
})().catch(e => { console.error(e.message); process.exit(2); });
```

تُلتقط الصورة حتى لو لم يُرسم المسار، فسيريد إنسان أن يرى كيف بدا الفشل. لكنها لا تُحسب.

## الحكم

والآن الـ script الذي كُتب هذا الفصل من أجله. لا يشغّل متصفّحًا ولا يستدعي agent. يقرأ مجلدًا.

```bash title="bin/qa-verdict"
#!/bin/bash
# qa-verdict <sha>: one word, computed from the files in qa/<sha>/.
# exit 0 PASS or SKIP, 1 FAIL, 2 ERROR
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
SHA=${1:?usage: qa-verdict <sha>}
Q=$LOOP/qa/$SHA
mkdir -p "$Q"
: > "$Q/why"

say() { echo "$1" | tee "$Q/verdict"; exit "$2"; }
fail() { echo "$1" >> "$Q/why"; }

# No finished marker: the run crashed. That says nothing about the code.
[ -f "$Q/finished" ] || say ERROR 2

# A finished run that selected no routes touched no page.
[ -s "$Q/routes" ] || say SKIP 0

while read -r route; do
  for width in laptop phone; do
    shot=$Q/after/$route-$width
    if [ ! -s "$shot.png" ] || [ ! -f "$shot.json" ]; then
      fail "$route-$width: no picture"; continue
    fi
    [ "$(jq -r .rendered "$shot.json")" = true ] \
      || fail "$route-$width: did not render"
    [ "$(jq '.errors | length' "$shot.json")" = 0 ] \
      || fail "$route-$width: $(jq -r '.errors[0]' "$shot.json")"
  done
done < "$Q/routes"

[ "$(cat "$Q/specs" 2>/dev/null)" = 0 ] || fail "specs did not pass"

[ -s "$Q/why" ] && say FAIL 1
say PASS 0
```

انظر إلى الترتيب. كل شيء يبدأ من «لم يثبت». يأتي ERROR أولًا، ويأتي من شيء مفقود: `finished` آخر ملف يكتبه التشغيل، فالتشغيل الذي مات لم يكتبه. لا تحتاج أن تكتشف الانهيار. تحتاج أن تثبت أن التشغيل بلغ نهايته. وPASS هو السطر الأخير، لا يُوصَل إليه إلا إن لم يعترض شيء قبله.

## الأربعة كلها، عن قصد

غلاف صغير يتولّى ما حول الحكم لـ branch واحد. يختار المسارات، ويصوّر الـ branch، ويشغّل `check.sh` عبر `qa-specs` (نعرضه في الفصل 17)، ويكتب `finished`، ويستدعي `qa-verdict`. وسيحلّ الفصل القادم محلّه.

```bash title="bin/qa-one"
#!/bin/bash
# qa-one <branch>: photograph one branch, then ask for the verdict.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
case $LOOP in /*) ;; *) echo "LOOP must be absolute"; exit 2 ;; esac
SHOP=$LOOP/shop
SHA=$(git -C "$SHOP" rev-parse "origin/$1") || exit 2
BASE=$(git -C "$SHOP" merge-base origin/main "$SHA") || exit 2
Q=$LOOP/qa/$SHA
set -e; rm -rf "$Q/after" "$Q/routes" "$Q/specs" "$Q/finished"; set +e
mkdir -p "$Q"
"$LOOP/bin/qa-routes" "$BASE" "$SHA" > "$Q/routes" || exit 2

if [ -s "$Q/routes" ]; then
  mapfile -t ROUTES < "$Q/routes"
  "$LOOP/bin/qa-photo" "$SHA" "$Q/after" "${ROUTES[@]}" \
    || exec "$LOOP/bin/qa-verdict" "$SHA"   # no marker, so ERROR
  "$LOOP/bin/qa-specs" "$SHA" "$Q/specs"
fi

touch "$Q/finished"
exec "$LOOP/bin/qa-verdict" "$SHA"
```

فرضنا كل حكم بـ branch حقيقي.

تغيير في الـ README لا يلمس أي مسار:

```term title="SKIP"
$ qa-one readme-note
SKIP
$ echo $?
0
```

إصلاح الهاتف من الفصل 15، بعد أن وُضع في commit على branch خاص به، يلمس `styles.css`، فيُصوَّر المساران بالعرضين:

```term title="PASS"
$ qa-one phone-price
PASS
$ ls qa/3058c251*/after/*.png | wc -l
4
```

والآن صفحة فارغة. يضع آدم بعض الـ markup القديم داخل تعليق وينسى أن يغلقه، فيبتلع المتصفّح بقية الصفحة. هذه هي الحالة التي كُتبت لها قاعدة اللقطة الفارغة.

```term title="FAIL, on a blank page"
$ qa-one blank-page
FAIL
$ echo $?
1
$ cat qa/ae821a01*/why
contact-laptop: did not render
contact-phone: did not render
home-laptop: did not render
home-phone: did not render
specs did not pass
$ cat qa/ae821a01*/after/home-laptop.json
{"rendered":false,"errors":[]}
```

انظر إلى ذلك الـ JSON. لا أخطاء فيه. الصفحة أعادت 200 ولم ترمِ شيئًا. والصور الأربع موجودة، كل واحدة نحو 2 إلى 5 KB، وكلها بياض. الفحص الذي يعدّ الملفات كان سيرى أربعة ملفات.

احذف صورة واحدة من تشغيل جيد واسأل مرة أخرى، من دون تغيير أي شيء آخر:

```term title="FAIL, on a missing picture"
$ rm qa/3058c251*/after/home-phone.png
$ qa-verdict 3058c25116a5af3aa37b8c255c9c631802640a22
FAIL
$ cat qa/3058c251*/why
home-phone: no picture
```

هذا هو الـ commit نفسه الذي نجح قبل قليل. الحكم يتبع الملفات.

وأخيرًا الصحن الذي وقع. وجّهنا Playwright إلى مجلد لا متصفّح فيه، فانكسر الـ runner نفسه، على الـ commit الجيد نفسه:

```term title="ERROR, on a crash"
$ PLAYWRIGHT_BROWSERS_PATH=/nonexistent qa-one phone-price
!! browserType.launch: Executable doesn't exist at /nonexistent/...
ERROR
$ echo $?
2
```

الـ code نفسه، والجواب الثالث، وكل جواب كان صحيحًا في وقته. قال PASS إن الصحن عاد. وقال FAIL إن صورة اختفت. وقال ERROR إن الجهاز انكسر، فلم يذهب أحد يبحث عن خطأ في المتجر.

::: note AQ Reviewer
بهذا أُبقي النتيجة الخضراء صادقة: لا مسار مختار، ولا صور له، فلا PASS. والتشغيل المنهار يُسمّى انهيارًا.
:::

::: try
1. اكتب `routing.json` لمشروعك، بمسار واحد والعنصر الواحد الذي يثبت أنه رُسم.
2. افرض الأحكام الأربعة كلها بنفسك. إن لم تستطع إحداث واحد منها، فأنت لا تعرف بعد أنه يعمل.
3. ابحث عن الملف الذي يكتبه الـ pipeline عندك في النهاية. إن لم يوجد، فقد يتشابه الانهيار والنجاح.
:::

::: stop يمكنك التوقف هنا: صارت عندك حلقة تحفظ صدقها بنفسها
الـ agent عندك يعمل في نسخته الخاصة، ويقرأ القواعد، ويأخذ قارئًا ثانيًا، ويصلح ضمن حدّ، ويُحكم عليه بالدليل. لمطوّر يعمل وحده على لابتوب، **هذه مهارة كاملة.**

**توقّف هنا إن** كنت تشغّل هذه الفحوص باليد وهذا يناسبك.

**أكمل إلى الجزء الثالث إن** أردت أن يحدث هذا على server، وحده، حين يظهر pull request، وأن تصل الصور إلى المكان الذي يُتّخذ فيه القرار.
:::

::: key
الحكم يُحسب من الملفات، ولا يُؤخذ أبدًا من رأي الـ agent في عمله. SKIP وPASS وFAIL وERROR، كل واحد يعني شيئًا واحدًا شوهد. لا بد أن يُرسم المسار قبل أن تُحسب صورته، والتشغيل الذي لم يبلغ نهايته ERROR، وهذا لا يقول شيئًا عن الـ code.
:::

::: ahmed
لا أريد من agent أن يقول لي إنه يعمل. أريد الصورة. وإن لم توجد صورة، فالجواب «لا أعرف بعد»، وهذا جواب جيد تمامًا.
:::
