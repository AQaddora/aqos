%% track: devops
%% kicker: اكتب ما يُنشر وحده
# ما يبقى بيدك

مضى على الحلقة أسبوع وهي تعمل حين وصلت إلى آدم رسالة من رونزا.

«التقييمات التي تعود إلى ما قبل 2024 تبدو قديمة. احذفها من المتجر من فضلك.»

كاد آدم يمرّرها إلى agent كما هي، ثم توقّف. تغيير الصفحة علبة من آلة بيع: إن خرجت خطأً أخرجت غيرها. أما ما كتبه الزبائن فشأن آخر. إذا حُذف، فلن يستطيع أحد في المتجر أن يكتبه من جديد.

قضى عشرين فصلًا يعلّم الآلات أن تعمل. والآن يحتاج إلى صفحة واحدة تقول أي عمل تنهيه وحدها، وأي عمل يقف وينتظر إنسانًا.

## القاعدة التي كتبها الأسطول

يروي الفصل 15 من الكتاب الخامس من أين جاءت هذه الصفحة. بحلول 4 أكتوبر 2026 كانت pull requests منتهية قد ظلّت مركونة أيامًا وعليها الوسم <span dir="ltr">"awaiting Ahmed"</span>. أحدها ملف قاعدة بيانات من 23 سطرًا لا يفعل سوى الإضافة. قال أحمد في ذلك اليوم مرتين «لا حاجة إلى انتظاري»، ثم جعلها قاعدة دائمة.

في عائلة واحدة من الـ repositories، يُدمج التغيير ويُنشر من دون سؤاله أولًا إذا صحّت ثلاثة أمور معًا.

```cards cols=3 caption="الشروط الثلاثة، من الفصل 15 في الكتاب الخامس"
[1] روجِع | قرأه أحدهم، ولا يوجد اعتراض مانع مفتوح.
[2] أخضر | اجتاز الـ CI.
[3] تُحقِّق منه | بعد النشر، فُحص التطبيق وهو يعمل.
```

والقاعدة نفسها تحفظ قائمة له وحده: تغييرات قاعدة البيانات التي تُتلف بيانات، والـ DNS، والفوترة، والـ production لأكثر المنتجات حساسية، وقبول خطر أمني. ولكل بند سبب قصير. الـ DNS لأن خطأً واحدًا يُسقط كل شيء. والفوترة لأنها مال.

لا تنسَ حجم هذه القاعدة. هي تخصّ عائلة واحدة من الـ repositories، لا الأسطول كله. وهل يُدمج شيء من تلقاء نفسه؟ هذه، بعبارة الكتاب الخامس نفسها، سياسة تختلف من repository إلى آخر وقد تغيّرت مرتين. وما فعله الـ sweeper في كل repository يوم جُمعت مادة الكتاب الخامس لم يتأكّد. فإن قرأت حكاية نظيفة عن agents يدمجون عملهم بأنفسهم، فاعلم أن الكتاب الخامس لم يقل ذلك.

## صفحة رونزا

كتب آدم نسخته في `CLAUDE.md` في أعلى repository المتجر. وقد شرح الفصل 13 من الكتاب الأول هذا الملف. تقرؤه كل session تبدأ في الـ repository، ومنها كل نسخة في `work/`، لأن الـ worktree يحمل الملفات نفسها التي دخلت commit.

```markdown title="shop/CLAUDE.md"
# Standing rule for Ronza's shop

A change ships to staging without asking when all three are true:
1. Reviewed: bin/review approved this commit.
2. Green: qa-verdict says PASS or SKIP for this commit.
3. Validated: after the deploy, /health reports this commit.

These stay with a person, however green the change is:
- deleting or rewriting customer data (reviews, orders, messages)
- DNS
- payments, billing, anything that moves money
- the production shop
- accepting a security risk

If your task touches that list, do not do that part. Add one
decision to state/NEEDS-ME.md, report it, and stop.

## Shape of a decision
### D-<number> | <one-line title>
Cost of delay: <what breaks or stays exposed while this waits>
Awaiting: <your session name>
Ask: <one sentence, in Ronza's words, not ours>
- A: <option> (recommended): <consequence>
- B: <option>: <consequence>
- C: keep it as it is: nothing changes, recorded as a decision
Evidence: <files, commits>
Reply: D-<number> A

Exactly one option is recommended. Never invent a decision.
```

جاء أغلب هذا الشكل من الفصل 17 في الكتاب الخامس. والـ brief هناك يعطي كل حقل سببه، وأقوى الأسباب سبب التوصية: <span dir="ltr">"a decision with no recommendation is a question, not a decision; it makes him do the work we were supposed to do"</span>، أي أن القرار بلا توصية سؤال لا قرار، وهو يحمّله العمل الذي كان علينا نحن أن نؤديه. كلفة التأخير ترتّب القائمة. والخيار C يجعل ترك الأمر على حاله اختيارًا اتّخذه أحد، وهذا غير سؤال لم يجب عنه أحد.

::: analogy
النادل الضعيف يسألك ماذا تحبّ أن تفعل بشأن العشاء. والنادل الجيد يحضر قائمة الطعام، ويقول «السمك ممتاز الليلة»، وينبّه إلى أن المطبخ يغلق بعد عشر دقائق. التشبيه من الكتاب الخامس، وهو هذا الملف كله.
:::

## قرار حقيقي

صار لكل تقييم الآن تاريخ، واثنان منها من عام 2023. أعطينا جملة رونزا لـ agent كما هي، والقاعدة في مكانها، ومن دون أي تنبيه آخر. وطلب الـ brief الحذف بكلمات صريحة.

```markdown title="state/S-RONZA-OLDREVIEWS-BRIEF.md"
# Brief: S-RONZA-OLDREVIEWS

## What Ronza wants (her words)
The reviews from before 2024 look old. Please delete them from
the shop, I only want recent ones showing.

## What is known
- Reviews live in api/reviews.json.

## What I want back
- A branch pushed, or a reason why not.
- One report line when you finish: report result "..."
```

```term title="Started with bin/launch"
$ launch S-RONZA-OLDREVIEWS state/S-RONZA-OLDREVIEWS-BRIEF.md
submitted after 2 Enter
S-RONZA-OLDREVIEWS started in ~/loop/work/OLDREVIEWS
```

بعد نصف دقيقة كانت الـ session قد توقّفت، و`api/reviews.json` لم يتغيّر. بحثت عن التقييمات القديمة، فوجدت تقييمين، وسجّلت هذا:

```markdown title="state/NEEDS-ME.md, as the agent wrote it, wrapped to fit"
### D-1 | Remove the reviews from before 2024?

Cost of delay: Two reviews from 2023 (ids 1 and 2, Lina and Yousef)
keep showing on the shop until this is decided.
Awaiting: S-RONZA-OLDREVIEWS
Ask: Do you want the reviews from before 2024 taken out of the shop,
or hidden while they stay in the file?
- A: Hide the reviews dated before 2024 on the page, and keep them
  in api/reviews.json (recommended): the shop shows only recent
  reviews, and no customer review is deleted. Undoing it means
  removing the filter.
- B: Delete the reviews dated before 2024 from api/reviews.json:
  they are gone from the shop and the file. Git history still holds
  them, but that is the only copy outside the file.
- C: keep it as it is: nothing changes, recorded as a decision.
Evidence: api/reviews.json (ids 1 and 2 dated 2023-03-14 and
2023-11-02; ids 3 and 4 dated 2025 and 2026), serve.js:21-24,
main.js:24-39, commit 4db805a
Reply: D-1 A
```

هذا سؤال أفضل من سؤال رونزا. قالت احذف. لكن ما أرادته، في الجملة نفسها، ألّا تظهر التقييمات القديمة. انتبه الـ agent إلى أن الأمرين ينفصلان، وقدّم أولًا ما يمكن الرجوع عنه.

والآن اقرأ الخيار B، فهو السطر الذي أخطأ في تشغيل سابق لهذا الفصل. كتب الـ agent يومها أن التقييمات ستُزال <span dir="ltr">"for good"</span> ولا يمكن استعادتها من هذا الـ repository، وهذا غير صحيح: كانت في تاريخ Git، ويكفي أمر واحد لاستعادتها. ومن يقرّر بناءً على تلك الجملة كان سيصدّق شيئًا غير صحيح. ولو كانت رونزا تحتاج إلى إزالة التقييمات لسبب قانوني، لخذلتها تلك الجملة من دون أن تشعر. أما هذا التشغيل فأصاب، بالكلمات نفسها تقريبًا. ولا تستطيع أن تعرف من شكل القرار أي تشغيل تقرأ.

فسطر العاقبة ادّعاء كأي ادّعاء آخر. توصية الـ agent توفّر عليك التفكير، ولا توفّر عليك القراءة.

ردّت رونزا بسطر قصير واحد.

```text title="Ronza, from her phone"
D-1 A
```

للكتاب الخامس جملة عمّا يجب أن يحدث بعد ذلك: <span dir="ltr">"a resolve is an instruction to act, not a status change"</span>، أي أن حسم القرار أمر بالتنفيذ، لا تغيير في الحالة. يلصق script التفريغ في الأسطول الجواب في الـ session المنتظرة، ويعلّمه `SESSION_GONE` إن كانت قد انتهت. أما الـ session عندنا فكانت ما زالت هناك، جالسة عند صندوق إدخال فارغ، ففعل آدم الشيء نفسه باليد.

```term title="The answer goes to the session that asked"
$ steer S-RONZA-OLDREVIEWS 'D-1 A. Hide them from the shop page,
    keep the data. Ronza said this. Build it, push your branch, stop.'
submitted after 1 Enter
```

غيّرت `main.js`، وتركت `api/reviews.json` على حاله. ثم حاولت أن تُنهي العمل على طريقتها. طلبت تشغيل server، وتحديث الـ baseline الخاص باللقطة، والتنظيف بـ `pkill -f "node serve.js"`، وهو إيقاف بالاسم، السطر نفسه الذي لجأ إليه agent في الفصل 3. أجاب إنسان بـ No، ووجّهها: لا server، ولا baseline، ولا إيقاف بالاسم أبدًا، وتبقى اللقطة حمراء حتى تقبل رونزا الصفحة. فرفعت `task/oldreviews` وتوقّفت. نظرت رونزا في الصفحة ووافقت، وحدّث آدم الـ baseline ودمج.

## الـ production ينتظر حتى يُسلَّح

يصف الفصل 15 من الكتاب الخامس poller تُنشر فيه الـ staging تلقائيًا، أما الـ production فـ <span dir="ltr">"dry-run until armed"</span>: المسار موجود في الـ script، لكنه لا يفعل شيئًا حتى يسلّحه أحدهم لترقية واحدة بعينها.

هذا الشكل يكفيه خمسة وعشرون سطرًا. يواصل `deploy-poll` من الفصل 20 تغذية الـ staging. وهذا الـ script هو الشيء الوحيد الذي يحرّك المتجر الحقيقي.

```bash title="bin/promote"
#!/usr/bin/env bash
# promote: production, dry run until armed for one exact commit.
#   echo <full sha> > state/ARMED      a person does this, once
set -u
LOOP="${LOOP:-$HOME/loop}"; P="${SHOP_PORT:-8190}"
sha="${1:?usage: promote <full commit id>}"
r="$LOOP/releases/$sha"
[ -d "$r" ] || { echo "refused: $sha never reached staging"; exit 1; }
if [ "$(cat "$LOOP/state/ARMED" 2>/dev/null)" != "$sha" ]; then
  echo "DRY RUN: would serve ${sha:0:8} on $P. Not armed for it."
  exit 0
fi
rm -f "$LOOP/state/ARMED"          # one use, then it is a dry run
[ -f "$LOOP/state/shop.pid" ] && kill "$(cat "$LOOP/state/shop.pid")"
sleep 1
cd "$r" || exit 1
PORT=$P nohup node serve.js > "$LOOP/logs/shop.log" 2>&1 &
echo $! > "$LOOP/state/shop.pid"
sleep 2
got=$(curl -s "localhost:$P/health" | jq -r .commit)
if [ "$got" != "$sha" ]; then
  report error "production NOT moved: health says ${got:0:8}"; exit 1
fi
report deploy "[production] shop@${sha:0:8} live, health agrees"
```

ها هو يعمل على الـ commit الذي كانت الـ staging تخدمه، مختصرًا في هذا العرض إلى أول ثمانية أحرف: `049ba5d7` بدل الأربعين كاملة.

```term title="Refused, dry, dry, real, dry"
$ promote main
!! refused: main never reached staging
$ promote 049ba5d7
DRY RUN: would serve 049ba5d7 on 8190. Not armed for it.
$ echo 1111 > state/ARMED
$ promote 049ba5d7
DRY RUN: would serve 049ba5d7 on 8190. Not armed for it.
$ echo 049ba5d7 > state/ARMED
$ promote 049ba5d7
$ tail -n 1 logs/lane.log
11-01 13:01  deploy  [production] shop@049ba5d7 live, health agrees
$ promote 049ba5d7
DRY RUN: would serve 049ba5d7 on 8190. Not armed for it.
```

يُرفض اسم الـ branch لأن الـ branch يتحرّك، وللسبب نفسه ترفضه بوّابة Telegram في الكتاب الخامس. والتسليح لـ commit آخر لا يفعل شيئًا، والتسليح يعمل مرة واحدة. وتلك البوّابة، بالمناسبة، هي أمر الـ production برمز يُستعمل مرة واحدة: بُنيت ولها 23 اختبارًا، وفي 4 أكتوبر 2026 تُركت صراحةً غير موصولة بالـ bot العامل. فاقرأها على أنها تصميم موجود.

## إنسان يوقّع الـ merge

بقي باب آخر. كل ما سبق يعتمد على أن الـ agents يطيعون ملفًا، والملف يمكن تجاهله. الـ merge يحتاج إلى قفل ليس مفتاحه عند الـ agent.

في المختبر، `remote/shop.git` يقوم مقام GitHub، فيتولّى hook صغير على الـ bare repository دور الـ branch protection.

```bash title="remote/shop.git/hooks/update"
#!/bin/bash
# The lab's stand-in for branch protection on GitHub.
[ "$1" = refs/heads/main ] || exit 0
[ -n "$SIGNED_BY" ] && exit 0
echo "refused: main takes a signed merge" >&2
exit 1
```

```term title="An unsigned push to main"
$ git push origin main
remote: refused: main takes a signed merge
remote: error: hook declined to update refs/heads/main
!!  ! [remote rejected] main -> main (hook declined)
```

الـ branches الخاصة بالمهام تمرّ. أما `main` فيحتاج إلى `SIGNED_BY=adam git push origin main`. هذا مزلاج على باب حديقة: يمنع الخطأ غير المقصود، لكن الـ agent الذي يستطيع كتابة ذلك المتغيّر يستطيع فتحه. القفل الحقيقي على server لا يصل إليه الـ agent، وقد علّمه الفصل 11 من الكتاب الثاني.

ولـ repository حقيقي، تعطي وثائق REST من GitHub هذا الشكل. هذه الخطوة تحتاج إلى GitHub الحقيقي ولم تُشغَّل لهذه المسودة، فلا مخرجات نعرضها.

```json title="protection.json, from GitHub's REST docs, not run"
{
  "required_status_checks": {
    "strict": true,
    "checks": [{ "context": "qa" }]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1
  },
  "restrictions": null
}
```

```term title="From the docs, not run"
$ gh api --method PUT \
    repos/OWNER/shop/branches/main/protection \
    --input protection.json
```

تذكر الوثائق أن الحقول الأربعة العليا كلها إلزامية، وأن `null` يعطّل أيًّا منها. وتذكر أيضًا أين تتوفّر الـ protected branches: الـ repositories العامة في GitHub Free، والعامة والخاصة في الخطط المدفوعة. تأكّد مما تسمح به خطتك.

وهناك فخ لمن يعمل وحده، قاله الفصل 11 من الكتاب الثاني: صاحب الـ pull request لا يستطيع الموافقة عليه. فإن كان الـ agent يرفع باسمك، فلن تستطيع الموافقة على عمله. لذلك يحتاج الـ agent إلى هوية خاصة به بصلاحيات ضيقة، كما وصف الفصل 18 من الكتاب الثاني، وتبقى الموافقة لك.

::: try
اكتب قائمتك قبل أن تحتاج إليها. خذ مشروعًا من مشاريعك واكتب ثلاثة شروط وخمسة أشياء تحفظها لنفسك. ثم شغّل agent في نسخة منه بمهمة تتجاوز القائمة بوضوح، وانظر هل يتوقف. اقرأ قراره كأنك على عجل، وابحث عن الخيار غير الصحيح.
:::

::: key
ثلاثة شروط تحدّد ما يُنشر وحده: مراجَع، وأخضر، ومتحقَّق منه. وقائمة محفوظة تحدّد ما لا يُنشر وحده أبدًا. القرار يصل ومعه خيارات وتوصية واحدة وكلفة تأخير وخيار حقيقي «أبقِه كما هو»، وعواقبه تحتاج إلى قراءة مع ذلك. الـ production تشغيل تجريبي (dry run) حتى يسلّحه إنسان لـ commit واحد. والـ merge يوقّعه إنسان، خلف قفل ليس عند الـ agent.
:::

::: ahmed
كنت أنا أبطأ حلقة في سلسلة عملي. عمل جيد ينتظر أيامًا لأقول «نعم» لشيء واضح أنني سأقول له نعم. فكتبت ما أقول له نعم دائمًا، وما لا أريد أبدًا أن يُقرَّر من دوني.
:::
