%% track: devops
%% kicker: الدليل يذهب إلى حيث يُتّخذ القرار
# نشرها على الـ pull request

بقيت صور الفصل 17 في مجلد على server آدم. ولكي تراها رونزا، كانت ترسل رسالة، فينسخ آدم ملفين ويعيد إرسالهما إليها. يأخذ هذا أربع دقائق من وقته، في يوم جيد.

سألته رونزا: «لماذا هي هناك؟ الـ pull request هو المكان الذي أقول فيه نعم.»

كانت على حق. الدليل في مجلد لا يفتحه أحد يعيدنا إلى الأيام الثلاثة الضائعة في الكتاب الثالث. القرار يُتّخذ في صفحة واحدة، فلا بد أن يصل كل ما يحتاجه إلى تلك الصفحة، من دون أن يحمله أحد.

في هذا الفصل نبني هذا التوصيل. وهو أيضًا الفصل الذي فيه أكبر نقص في هذه المسودة، فلنبدأ بالنقص.

::: warn لم يُشغَّل لهذه المسودة
لم يلمس شيء في هذا الفصل GitHub. لم يكن عندنا repository للتدريب، فلا يوجد pull request حقيقي، ولم يُنشر أي status، ولم يُكتب أي تعليق. كل ما يخص `gh` أدناه مأخوذ من وثائق GitHub الرسمية. وكل المخرجات أدناه من بديل. يعد عنوان هذا الكتاب الفرعي بـ QA agent ينشر صور ما قبل التغيير وما بعده على الـ pull request عندك. هذا الوعد **لم يثبت بعد**، ولا بد أن ينتهي هذا الفصل على صفحة حقيقية قبل أن يكتمل الكتاب.
:::

## مكانان في الصفحة

في صفحة الـ pull request مكانان تتكلم فيهما الآلة.

**قسم الـ checks** سطر لكل فحص، بعلامة صح أو خطأ. قصير، وتستطيع branch protection أن تشترطه (الكتاب الثاني، الفصل 11). وقد تكون تلك السطور commit statuses، وهي API بسيط عرّفك به الكتاب الثاني في الفصل 17.

و**المحادثة** مكان التعليقات. تحمل نصًّا وصورًا، وهناك تنظر رونزا.

نريد الاثنين: status للآلة ولزر الدمج، وتعليقًا للإنسان.

وفي الكتاب الخامس قصة تشرح لماذا يستحق الأول أن تعرفه جيدًا (الفصل 14). في 4 أكتوبر 2026 أقفل GitHub خدمة Actions على حساب أحمد بسبب دفعة مالية فشلت، فمات كل تشغيل عند البداية. commit statuses منفصلة عن Actions ولم يشملها القفل، فصار للأسطول في نحو خمس عشرة ساعة CI خاص به يُبلغ عبرها. ويقولها التعليق الافتتاحي في الأداة في جملة واحدة: <span dir="ltr">"Commit statuses are a plain API and the boxes are ours"</span>، أي أن commit statuses واجهة API بسيطة، والأجهزة أجهزتنا. وهل استمر ذلك القفل بعد 5 أكتوبر؟ لا يعرف الكتاب الخامس ولا هذا الكتاب.

ومن الفصل نفسه نأخذ التسمية. ينشر `fleet-ci` status واحدًا لكل job، باسم `fleet-ci / <job>`، وواحدًا إجماليًّا باسم `fleet-ci`. وعندنا `qa / <route>` و`qa`.

ونأخذ التحذير أيضًا. ينقله الكتاب الخامس من الكتاب السابق: «العلامة الخضراء ادّعاء، وليست دليلًا.» الـ status كلمة يستطيع أن يضعها أي شخص له صلاحية push. وكلمتنا لا تعني شيئًا إلا بما يقف خلفها، فلا بد أن يحمل التعليق الصور. ويذكر الكتاب الخامس ثلاثة أشياء يرفضها CI المحلّي الصنع ليبقى صادقًا: لا يتخطّى إلا ما هو آمن تخطّيه، ولا يعطي الاختبارات أي أسرار، ويفشل علنًا عند ما لا يفهمه. احتفظ بهذه الروح هنا: إن لم يستطع `qa-post` أن ينشر، قال ذلك بـ exit code. ولا يتظاهر أبدًا.

## ماذا تقول الوثائق

في مرجع REST الخاص بـ GitHub، الـ status طلب واحد:

```text title="From docs.github.com, REST API, commit statuses"
POST /repos/{owner}/{repo}/statuses/{sha}

state        required: error, failure, pending or success
target_url   the link behind the status
description  a short description
context      the label; the default is "default"
```

وتقول الصفحة نفسها إن من لهم صلاحية push يستطيعون إنشاء statuses، وتضع حدًّا من 1,000 لكل commit و context. وصلاحية `repo:status` تمنح الوصول إلى الـ statuses من دون الوصول إلى الـ code، وهذه هي الهوية الضيقة التي يطلبها الكتاب الثاني في الفصل 18.

أحكامنا الأربعة تقابل هذه الحالات واحدًا لواحد، والمقابلة تحمل قاعدة الفصل 16. PASS وSKIP هما `success`، وFAIL هو `failure`، وERROR هو `error`، وهي حالة مستقلة عند GitHub. مشكلة الجهاز ليست حمراء.

## السؤال المفتوح: أين تعيش الصور؟

التعليقات نص. وحين وضعنا مخطط هذا الكتاب، كنا نظن أن `gh pr comment` لا يحمل غير النص. فالصورة تحتاج إلى مكان يستطيع التعليق أن يشير إليه، فنظرنا فيما تعرضه الوثائق اليوم.

| الطريقة | ماذا تقول الوثائق | على هذا الجهاز |
|---|---|---|
| `gh pr comment --attach` | يذكرها دليل `gh` على الإنترنت: <span dir="ltr">"Attach an image or video file"</span>، أي أرفق صورة أو فيديو، حتى 50 ملفًا في الأمر الواحد | غير موجودة في `gh` على هذا الجهاز، الإصدار 2.96.0. ولا ذكر لها في `--help` |
| سحب ملف إلى مربع التعليق | <span dir="ltr">"Only people with access to the repository can view the uploaded files"</span>، أي لا يرى الملفات إلا من له وصول إلى الـ repository | يد إنسان، فلا تفيد الـ script |
| branch في الـ repository نفسه، ورابط إليه من التعليق | يعطي دليل Markdown من GitHub الصيغة `../blob/main/path/image.png?raw=true` للـ issues والـ pull requests والتعليقات | هذا ما يفعله `qa-post`. لم يُختبر على repository خاص |

فبنينا على الطريقة الثالثة، لأن الأداة المثبّتة تقدر عليها. الطريقة الأولى مذكورة في الدليل على الإنترنت، لكن `gh` على هذا الجهاز، الإصدار 2.96.0، لا يعرفها، فلم نشغّلها قط. تأكّد بـ `gh pr comment --help` على جهازك. لا تأخذ كلام الجدول كما هو: المصدران اختلفا يوم كتبناه، وهذا النوع من الأمور يحسمه تشغيل حقيقي.

وما لم نستطع حسمه هو الجزء الأهم: هل تظهر تلك الصور فعلًا على repository خاص، لرونزا، وهي مسجّلة الدخول على هاتفها؟ لا يعد هذا الكتاب بشيء في هذا الأمر. يحذّر دليل Markdown من الصور الخاصة في الروابط بين repositories فقط، وهي تعمل هناك <span dir="ltr">"only if the viewer has at least read access"</span>، أي فقط إن كان للمشاهد صلاحية قراءة على الأقل. ولا يقول شيئًا نستند إليه في حالتنا. هذا يحتاج إلى pull request حقيقي واحد.

## الـ script

```bash title="bin/qa-post"
#!/bin/bash
# qa-post <pr>: put the evidence where the decision is made.
# exit 0 posted, 1 not posted
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
GH=${GH:-gh}
PR=${1:?usage: qa-post <pr>}
SHOP=$LOOP/shop
cd "$SHOP" || exit 1

SHA=$("$GH" pr view "$PR" --json headRefOid --jq .headRefOid) || exit 1
Q=$LOOP/qa/$SHA
VERDICT=$(cat "$Q/verdict" 2>/dev/null) || { echo "no verdict"; exit 1; }

status() {  # status <state> <context> <description>
  "$GH" api "repos/{owner}/{repo}/statuses/$SHA" \
    -f state="$1" -f context="$2" -f description="$3" > /dev/null
}

case $VERDICT in
  PASS|SKIP) STATE=success ;;
  FAIL)      STATE=failure ;;
  *)         STATE=error ;;
esac

# One status per route, then one that rolls them all up.
while read -r route; do
  if grep -q "^$route-" "$Q/why"; then
    status failure "qa / $route" "$(grep -m1 "^$route-" "$Q/why")" || exit 1
  else
    status "$STATE" "qa / $route" "$VERDICT at laptop and phone" || exit 1
  fi
done < "$Q/routes"
status "$STATE" "qa" "$VERDICT for ${SHA:0:8}" || exit 1

# A change that touched no page stays quiet. So does a broken box:
# ERROR is ours to fix, and there are no pictures to show.
case $VERDICT in
  SKIP)  report result "PR $PR: SKIP, no page touched"; exit 0 ;;
  ERROR) report error "PR $PR: ERROR, the run broke, not the change"; exit 0 ;;
esac

# The pictures go on a branch of their own, so a comment can link them.
TREE=$(mktemp -d "$LOOP/work/qa-XXXXXX") || exit 1
trap 'set -e; rm -rf "$TREE"' EXIT
URL=$(git remote get-url origin)
if ! git clone -q --branch qa-evidence "$URL" "$TREE" 2> /dev/null; then
  git -C "$TREE" init -q -b qa-evidence
  git -C "$TREE" remote add origin "$URL"
fi
mkdir -p "$TREE/$SHA"
cp -r "$Q/before" "$Q/after" "$TREE/$SHA/" 2>/dev/null
rm -f "$TREE/$SHA"/*/*.json
git -C "$TREE" add -A
git -C "$TREE" diff --cached --quiet \
  || git -C "$TREE" -c user.name=qa -c user.email=qa@localhost \
       commit -q -m "qa evidence for ${SHA:0:8}" || exit 1
git -C "$TREE" push -q origin HEAD:qa-evidence || exit 1

# Relative image links, in the form GitHub's docs give for comments.
IMG=../blob/qa-evidence/$SHA
{ echo "**QA $VERDICT** on \`${SHA:0:8}\`, compared with \`$(cut -c1-8 "$Q/base")\`"
  echo
  [ -s "$Q/why" ] && { sed 's/^/- /' "$Q/why"; echo; }
  echo "| Route and width | Before | After |"
  echo "|---|---|---|"
  while read -r route; do
    for w in laptop phone; do
      echo "| $route, $w | ![before]($IMG/before/$route-$w.png?raw=true)" \
           "| ![after]($IMG/after/$route-$w.png?raw=true) |"
    done
  done < "$Q/routes"
} > "$Q/comment.md"

"$GH" pr comment "$PR" --body-file "$Q/comment.md" \
  --edit-last --create-if-none > /dev/null || exit 1
report result "PR $PR: $VERDICT, posted for ${SHA:0:8}"
```

الترتيب مهم. الـ statuses أولًا، لأنها صغيرة وهي ما تقرؤه قاعدة الدمج. ثم الصور، ثم التعليق أخيرًا، فلا يشير تعليق أبدًا إلى صور فشل وصولها. ويبقي `--edit-last --create-if-none` تعليقًا واحدًا لكل pull request، وهذا ما يحتاجه الفصل القادم: من دونه سينشر commit اختُبر ثلاث مرات ثلاثة تعليقات.

والحالات الساكتة مأخوذة من الكتاب الخامس أيضًا. يبقى المراجع المجدول ساكتًا حين لا يوجد ما يستحق الذكر (الفصل 12)، لأن الصوت الذي يتكلم دائمًا لا يسمعه أحد.

## ما اشتغل، وما حلّ محلّه بديل

وُجد `GH=${GH:-gh}` في هذه المسودة لسبب واحد. ضبطنا `GH` على `fake-gh`، بديل من أحد عشر سطرًا كتبناه. يجيب عن `pr view` من الـ bare repository، ويكتب طلبات الـ status والتعليق في ملفات. وهو يثبت أن الـ script يرسل الطلبات الصحيحة بالترتيب الصحيح. ولا يثبت شيئًا عن GitHub. أما دفع branch الـ `qa-evidence` فحقيقي، إلى الـ bare repository.

الـ branch المسمّى `pr/12` يقوم مقام pull request رقم 12 في المختبر.

```term title="Against the stand-in, not GitHub"
$ GH=fake-gh qa-post 12
$ echo $?
0
$ git --git-dir=remote/shop.git ls-tree --name-only qa-evidence
460c6e9a0e76b65b0943e8b7368aa544c6b4b691
```

```text title="The three calls for T7, as fake-gh logged them"
-f state=success -f context=qa / contact -f description=PASS at
laptop and phone
-f state=success -f context=qa / home -f description=PASS at
laptop and phone
-f state=success -f context=qa -f description=PASS for 460c6e9a
```

وللصفحة الفارغة من الفصل 16، تحمل الفشلات سببها:

```text title="The same calls for the blank page"
-f state=failure -f context=qa / contact -f description=contact-laptop:
did not render
-f state=failure -f context=qa / home -f description=home-laptop:
did not render
-f state=failure -f context=qa -f description=FAIL for ae821a01
```

وهذا نص التعليق الذي كتبه، بعد اختصار رقم الـ commit ذي الأربعين حرفًا إلى `<sha>`:

```text title="qa/<sha>/comment.md, shortened"
**QA PASS** on `460c6e9a`, compared with `c740c555`

| Route and width | Before | After |
|---|---|---|
| home, phone |
  ![before](../blob/qa-evidence/<sha>/before/home-phone.png?raw=true) |
  ![after](../blob/qa-evidence/<sha>/after/home-phone.png?raw=true) |
```

وأفشلنا طلب الـ status عن قصد، كما يفعل خطأ في الشبكة.

```term title="When posting fails"
$ FAKE_GH_FAIL=1 GH=fake-gh qa-post 12
!! HTTP 503
$ echo $?
1
```

هذا هو العقد: 0 نُشر، 1 لم يُنشر، والطرف المستدعي يعرف النتيجة.

## ما يجب أن يحدث قبل الطباعة

هذه هي الخطوات، لمن يحمل repository التدريب. كل خطوة تحتاج إلى موافقة أولًا، ولم تُنفَّذ أي منها.

```flow dir=v caption="لإنهاء هذا الفصل"
أنشئ | repository تدريب خاص واحد، وعليه pull request حقيقي.
شغّل | `qa-post` مع `gh` الحقيقي، مرة واحدة.
انظر | افتح الصفحة على هاتف، مسجّل الدخول كقارئ ليس هو الكاتب. هل تظهر الصور؟
قرّر | إن ظهرت، فأبقِ الـ branch. وإن لم تظهر، فجرّب `--attach` على `gh` أحدث، أو ابحث للصور عن مكان آخر.
استبدل | ضع الصفحة الحقيقية مكان كل مخرجات البديل هنا.
```

كلمة عن branch الـ `qa-evidence`، إن صمد في ذلك الاختبار. إنه يكبر مع كل تشغيل، والصور لا تنضغط جيدًا. بلغ الـ bare repository في مختبرنا 15 MB في صباح واحد من التغييرات الصغيرة. خطّط لتقليمه.

::: try
1. اقرأ `gh pr comment --help` على جهازك. هل `--attach` موجود؟
2. على repository خاص لك، انشر تعليقًا واحدًا بصورة واحدة بكل طريقة، وافتحه من حساب آخر.
3. اكتب `fake-gh` خاصًا بك، ثم اجعل `qa-post` يفشل عند كل خطوة بالدور. هل يقول الـ exit code الحقيقة دائمًا؟
:::

::: key
الـ status لزر الدمج والتعليق للإنسان، والقرار يحتاج إليهما معًا في صفحة واحدة. يقابل `qa-post` الأحكام الأربعة بحالات GitHub الأربع، ويُبقي ERROR منفصلًا عن الفشل، ويسكت حين لا يمسّ شيء أي صفحة. وفي هذه المسودة لم يشتغل إلا على بديل: النشر على GitHub الحقيقي غير مثبت حتى يُظهر pull request حقيقي الصور.
:::

::: ahmed
فشلت دفعة مالية فتوقف خط التسليم عندي كله. ثم انتبهت: قائمة الفحص ملكي، والآلات ملكي، والشيء الوحيد الذي كنت أستأجره هو الختم.
:::
