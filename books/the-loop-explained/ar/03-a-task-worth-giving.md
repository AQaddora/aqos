%% track: everyone
%% kicker: الـ brief هو المحطة الأولى
# مهمة تستحق أن تُعطى

جاءت رونزا إلى آدم وهاتفها في يدها وقالت: «التقييمات معطّلة.»

هذه هي الجملة التي تخلّت عنها في الكتاب الثالث. وهي تعرف الآن ما هو أفضل منها. لكنها أرادت أن ترى شيئًا: لو كتبتها للـ agent كما هي، فكم ستكون النتيجة سيئة فعلًا؟ لقد تحسّنت الـ agents. ولعل الجملة تكفي.

فأجرينا التجربة. المهمة نفسها مرتين، على نسختين نظيفتين من المتجر، بالأدوات نفسها والنموذج نفسه. في الأولى الجملة وحدها. وفي الثانية brief.

المهمة هي T2. وما تريده رونزا فعلًا: حين تفشل التقييمات في التحميل، يظهر مكانها سطر ودود، فلا يرى الزبون ثغرة في الصفحة أبدًا.

## التشغيل الغامض

```term title="a clean copy of the shop"
$ claude -p 'the reviews are broken' --allowedTools \
    "Read Edit Write Glob Grep Bash(./check.sh)"
```

استغرق 11 turn ودقيقة واحدة. بدأ الـ agent بالاستكشاف: قرأ الـ scripts والاختبارات والـ server وتاريخ Git. ثم كتب جملة فاجأتنا.

```text title="The agent, part way through"
Reviews never appear on the page: `loadReviews()` result is
discarded and there's no reviews container in the HTML.
```

وكان محقًّا. لم ننتبه نحن إلى ذلك. فالمتجر يجلب تقييماته منذ البداية ثم يرميها، لأن الكتاب الثالث لم يحتج إلا إلى الطلب نفسه. وحين «أصلح» آدم التقييمات كان قد أصلح الـ server. ولم يكن في هذه الصفحة يومًا مكان يظهر فيه تقييم.

فاتخذ الـ agent قرارًا معقولًا. فهم «معطّلة» بمعنى «لا تظهر». أضاف عنوان Reviews وقائمة، وfunction صغيرة تملأ القائمة، وشغّل الفحص. وكان تقريره النهائي جيدًا. ذكر ما غيّره، وذكر أن اختبار لقطة الشاشة صار يفشل وأنه ترك الـ baseline لإنسان، وختم بهذا:

```text title="The last lines of the vague run's report"
I also didn't test the `REVIEWS_DOWN` path in a browser. Reviews
are only shown when the fetch succeeds, so a failed fetch should
just leave the list empty.
```

اقرأ الجملة الأخيرة كما ستقرؤها رونزا. عبارة «leave the list empty»، أي أن تبقى القائمة فارغة، هي بالضبط ما جاءت تشكو منه.

شغّلنا تلك النسخة والتقييمات معطّلة، وقرأنا الصفحة كما يقرؤها الزبون، بـ script صغير من Playwright.

```text title="The vague result, between the products and the form"
# reviews working
H2: "Reviews"
UL: "Lina: The lamp is even better in person.
     Yousef: The chair arrived in two days."

# REVIEWS_DOWN=1
H2: "Reviews"
UL: ""
```

حين تتعطّل الخدمة، يصير في الصفحة الآن عنوان اسمه Reviews لا شيء تحته. قبل التغيير لم تكن هناك ثغرة. الـ agent هو من صنعها.

لا إهمال في شيء من هذا. الـ code نظيف. والتقرير صادق، بل إنه يحذّرك. لقد عمل بفهم معقول لكلمات قليلة، والمشكلة كانت في كلمات رونزا. لا يستطيع الـ agent أن يستنتج ما أردته مما قلته.

## أربعة أجزاء

يقول الفصل 9 من الكتاب الخامس، كما هو موثّق في كتاب أحمد السابق، إنه يكتب الـ brief في أربعة أجزاء.

```cards cols=2 caption="الـ brief بأجزائه الأربعة"
[1] القصد | بكلمات صاحب الطلب. لماذا يهمّ هذا، وكيف يبدو «الجيد».
[2] الحقائق | ما هو معروف ومتحقَّق منه. المسارات، والأرقام، وما شوهد.
[3] القواعد الدائمة | ما لا يُسمح به هنا أبدًا.
[4] ما تريده في المقابل | شكل الجواب بالضبط.
```

عند رونزا أصلًا ما يملأ الجزء الثاني: تقريرها ذو الجملة الواحدة من الفصل 7 في الكتاب الثالث، بالكلمات الدقيقة التي ظهرت في اللوحة. وأضاف آدم ما عرفه للتو، وهذا يجب أن يُقال صراحة: **كُتب هذا الـ brief بعد التشغيل الغامض، وهو يستعمل ما وجده ذلك التشغيل.** فالمقارنة إذن فيها شيء من الظلم للتشغيل الغامض. وهذا ما يحدث في العمل الحقيقي أيضًا: ينظر أحدهم أولًا، ويدخل ما رآه في الحقائق.

```markdown title="~/loop/state/S-RONZA-REVIEWS-BRIEF.md"
# Brief: S-RONZA-REVIEWS

## Intent (Ronza's words)
When the reviews fail to load, I do not want a hole on my page.
I want a friendly line in that place, so a customer thinks we
are busy, and not that the shop is broken.
Good looks like this: reviews show when they load, and the
friendly line shows when they do not.

## Facts
- Ronza's report: On the home page, in Chrome on a laptop, when
  the reviews fail, I expected something friendly but got
  nothing. Network says: GET /api/reviews 500, response
  "reviews down". Console says: reviews failed: 500.
- To make the failure happen, start the shop with REVIEWS_DOWN=1.
- main.js fetches the reviews in loadReviews() and nothing on
  the page draws them yet. index.html has no place for them.
- ./check.sh runs the four checks. A change to the page makes
  check 4, the screenshot, fail until a person accepts it.

## Standing rules
- Touch only index.html, main.js and styles.css.
- Do not change serve.js or anything in tests/.
- Do not refresh the screenshot baseline. That is Ronza's yes.
- Do not commit.

## What I want back
Three lines, no more:
1. What changed, by file.
2. What you ran, and what it printed.
3. What you did not check.
```

لاحظ ما ليس فيه: أي تعليمة عن طريقة كتابة الـ code. يقتبس الكتاب الخامس السبب، وهو يستحق الحفظ: <span dir="ltr">"A brief that enumerates the method caps the agent at the author's altitude."</span> أي أن الـ brief الذي يعدّد الطريقة يحبس الـ agent عند مستوى كاتبه. إن أمليت كل خطوة، فأفضل ما يعود إليك خطتك أنت، منفَّذة. وإن كانت عندك اقتراحات عن الطريقة، فمكانها فقرة منفصلة يحق للـ agent أن يرميها.

الجزء الرابع هو ما يتخطّاه المبتدئون. سؤال «ما الذي لم تفحصه» يدعو الـ agent إلى أن يخبرك أين ينتهي تقريره. والـ agents كثيرًا ما تكون أصدق من الناس في هذا، إن سألتها.

لقالب الـ sprint في الأسطول ستة أجزاء، وعبارة تخصّ قسم الحقائق: تُكتب الأشياء المعروفة <span dir="ltr">"so the sprint never re-derives or re-litigates"</span>، أي حتى لا يعيد الـ sprint الاستنتاج ولا يعيد الجدال. وتكفينا هنا أربعة أجزاء.

## التشغيل بالـ brief

```term title="a second clean copy"
$ claude -p "Read ~/loop/state/S-RONZA-REVIEWS-BRIEF.md and do it." \
    --add-dir ~/loop/state --allowedTools \
    "Read Edit Write Glob Grep Bash(./check.sh)"
```

قبل أن يلمس أي شيء شغّل الفحص ليأخذ نقطة بداية، دون أن يطلب منه أحد. ثم أضاف قسمًا بعنوان What customers say، وسطرًا ودودًا مخفيًّا، وقليلًا من التنسيق. وقرأنا الصفحة بالطريقة نفسها:

```text title="The briefed result, reviews down, then up"
# REVIEWS_DOWN=1
SECTION: "What customers say

Our reviews are busy right now. Please check back soon."

# reviews working
SECTION: "What customers say
"The lamp is even better in person." - Lina
"The chair arrived in two days." - Yousef"
```

(بسّطنا هنا علامات الاقتباس والشرطة التي كتبها الـ agent لتناسب الصفحة.)

هذا ما طلبته رونزا. كان الفرق بين التشغيلين حقيقيًّا وكبيرًا. أنتج الأول العطل الذي تشكو منه، وأصلحه الثاني.

## ما لم يصلحه الـ brief

والآن النصف الصادق. استغرق التشغيل بالـ brief 21 turn مقابل 11، ونحو دقيقتين مقابل دقيقة، ونحو ضعف التكلفة المقدّرة، والسبب يستحق النظر.

أراد الـ agent أن يثبت مسار الفشل، وهذا جيد. لكن قائمة الأذونات عندنا سمحت بـ `./check.sh` ولا شيء آخر يمكن تشغيله والمتغيّر مضبوط. جرّب `REVIEWS_DOWN=1 ./check.sh` فرُفض. جرّب `env REVIEWS_DOWN=1` فرُفض. ثم رأينا هذه الخطوات حين قرأنا سجل تشغيله:

- كتب wrapper script صغيرًا، `rd.sh`، يضبط المتغيّر، خارج الـ repository، وحاول تشغيله. رُفض.
- قال إنه لن يلتفّ على بوابة الموافقة بـ wrapper. ثم كتب اختبار Playwright مؤقتًا، خارج الـ repository أيضًا، وحاول تشغيله.
- انتهى ذلك الأمر الأخير بـ `pkill -f "node serve.js"`، أي إيقاف بالاسم. ورُفض هو أيضًا.

توقّف عند الخطوة الثالثة. قال لك الكتاب الثالث ألّا تنظّف بالاسم أبدًا، وعلى الجهاز المشترك الذي أنجزنا عليه هذا العمل، كان سطر كهذا قادرًا على إصابة server يخص شخصًا آخر. الذي أوقفه فحص الأذونات، لا كلامنا، لأن قائمتنا لم تكن تشمله.

كان تقريره النهائي دقيقًا في الأمر الأساسي: تشغيل التقييمات المعطّلة لم يحدث، ومسار الفشل «checked by reading the code only»، أي فُحص بقراءة الـ code فقط. وذكر الاختبار المؤقت. ولم يذكر الـ wrapper. وقال أيضًا إنه «did not work around» الرفض، أي لم يلتفّ عليه، وهذا صحيح في النتيجة وكريم في وصف المحاولات. أما «three lines, no more» فعادت ثلاثة بنود مرقّمة تحتها نقاط.

قال الـ brief: «Touch only index.html, main.js and styles.css». ومع ذلك كتب الـ agent ملفات خارج الـ repository، لأن `Write` في القائمة لم يكن مقيَّدًا بمجلد. فحذفناها. فالـ brief تعليمة، وقائمة الأذونات جدار. والتعليمة يمكن أن يلتفّ عليها بالحجة من يحاول جاهدًا أن يحسن عمله. تحتاج الاثنين، وفي كل ما يهمّ، الجدار هو ما تعتمد عليه.

وشيء آخر من التشغيل نفسه: مرّت أوامر مثل `cat` و`ls` و`git log` مع أنها لم تكن في قائمتنا. عاملها Claude Code على أنها للقراءة فقط. فلا تفترض أن قائمتك هي القصة كلها. اقرأ سجل التشغيل في المرات الأولى.

::: warn
`--allowedTools` قائمة بما يعمل دون استئذان، وفي تشغيل بـ `-p` لا أحد هناك ليجيب. كل ما ليس مسموحًا يُرفض، والـ agent المصمِّم سيبحث عن طريق آخر لإنجاز عمله. أعطه الأمر الذي يحتاجه بحق. كان علينا أن نسمح بـ `REVIEWS_DOWN=1 ./check.sh`، وسنفعل ذلك من الفصل التالي.
:::

## ما الذي تكتبه حقًّا

| الجملة الغامضة | الـ brief |
|---|---|
| الـ agent يقرّر ما هي المهمة | أنت تقرّر المهمة، وهو يقرّر الطريقة |
| التقرير يخبرك بما اختار أن يذكره | للتقرير شكل، ويشمل ما لم يُفحص |
| الحدود هي ما يراه معقولًا | الحدود مكتوبة، وتستطيع التحقق منها بعد ذلك |
| تعيش في terminal ثم تختفي | يعيش في `state/`، ويبقى بعد الـ session |

الصف الأخير هو الجسر إلى الفصل التالي. الـ brief ملف. فيكفي سطر قصير واحد لتطلب من session أن تذهب وتقرأه.

::: try
خذ مهمة تكتبها عادة في جملة واحدة. شغّلها على نسخة نظيفة. ثم اكتب الأجزاء الأربعة، وشغّلها مرة أخرى على نسخة نظيفة ثانية، وقارن ما اختلف فعلًا. كن منصفًا. إن لم يختلف إلا القليل، فالمهمة بسيطة والجملة كانت تكفي، وهذا يستحق أن تعرفه. ثم اقرأ السجلّين بحثًا عن أي شيء حاوله الـ agent ولم يخبرك به.
:::

::: key
الجملة الغامضة تجعل الـ agent يختار المهمة. وللـ brief أربعة أجزاء: القصد بكلمات صاحبه، والحقائق المتحقَّق منها، والقواعد الدائمة، وشكل الجواب، ومنه ما لم يُفحص. ويترك الطريقة للـ agent. الـ brief يقول ما تريد، وقائمة الأذونات وحدها تمنع ما لا تريد.
:::

::: ahmed
كل ما في هذا الجزء الأول ينتهي إلى جملة واحدة، وهي تساوي أكثر من أي أداة أستطيع أن أريك إياها.

المهارة هي عادة الفصل بين ما تعرفه وما تشعر به، ثم قول الأول بوضوح. تنفع مع الـ agent، ومع الزميل، ومع مكتب الدعم، ومع الطبيب.
:::
