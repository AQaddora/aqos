%% track: dev
%% kicker: القائد الذي يحمل المطرقة لا يعود يردّ على الهاتف
# قائد لا يؤدي العمل بنفسه

وصلت رسالة رونزا في أسوأ ساعة ممكنة، ودفعة واحدة.

```text title="state/ronza-message.txt"
the chair isnt moving. can we do 15 percent off till the end of the
month? show it on the page, old price crossed out maybe and a line
saying when it ends. adam says the prices come from the server?? not
sure. dont touch the lamp
```

قرأها آدم مرتين. هذه الرسالة بيع واحد وعملان على الأقل. البيانات يجب أن تتغيّر، والصفحة يجب أن تعرض ذلك. ولو أدّت session واحدة الاثنين، لامتلأ سياقها بهما معًا. ولو أدّتهما sessions اثنتان، لاضطرت كل واحدة إلى تخمين ما تبنيه الأخرى.

للكتاب الخامس شخص لهذه اللحظة، وهي لا تعالج أحدًا. يشبّه الـ session القائدة بممرضة الفرز: تصغي إلى وصف مرتبك، وتقرّر من يملك كل جزء، وتكتب التحويل بوضوح يغني الطبيب المختص عن أن يبدأ من جديد.

هذا الفصل يضع قائدًا فوق sprints اثنين، ويعطيهما ملفًا واحدًا يتفقان عليه.

## مهمة مكتوبة، لا خوارزمية

القائد عند الأسطول هو `M-CONTROL`. ويقول الفصل 8 من الكتاب الخامس إن ما يجعله القائد ملف يقرؤه حين يبدأ، يأمره بأن يوزّع ويتابع ويبلّغ، وألا يؤدي العمل أبدًا. أما التقسيم فحكم يصدره model يتبع مبدأ واحدًا، **التوجيه حسب الملكية**: كل جزء من الطلب يذهب إلى من يملك تلك القطعة من المنتج.

ويسجّل الكتاب الخامس آلية ثانية، توزيعًا مكتوبًا بالـ code يحلّل ترويسات ثابتة إلى مهام. هو موجود وله اختبارات، ولم يوجد دليل على أن التوزيع اليومي يمرّ به. نحن نبني المسار اليومي، وهو session وملف.

وفي الـ doctrine الجملة، بتاريخ 24 سبتمبر 2026:

<blockquote dir="ltr" style="text-align:left"><p>CONTROL steers. It does not execute. When CONTROL finds itself doing the work, it has already failed.</p></blockquote>

أي: الـ CONTROL يوجّه ولا ينفّذ. وحين يجد نفسه يؤدي العمل، يكون قد فشل.

الـ session التي تكتب الـ code يمتلئ سياقها بالـ code. والـ session التي لا تفعل إلا قراءة التقارير وكتابة التعليمات يبقى ذهنها صافيًا. وليس عند قائدنا أي نسخة من المتجر، فيسهل عليه الالتزام بالقاعدة.

```markdown title="From ~/loop/state/M-RONZA-MISSION.md"
# Mission: M-RONZA

You are the lead for Ronza's shop. You do not do the work.

- You never edit the shop. You have no copy of it. You read, split,
  write briefs, launch, and track.
- Split every request by ownership:
  PAGE owns index.html, main.js, styles.css.
  API owns serve.js and everything under api/.
  Tests: each sprint adds its own file under tests/.
- When a request has two halves, write one contract file first.
  Exact URLs, exact fields, exact example values, what each side does
  when the other fails. Both briefs point at it. Neither sprint
  changes it. A sprint that finds a fault in it writes the fault in
  its status file and reports a note, and you decide.
- Start each sprint with: launch S-RONZA-<TOPIC> <brief-file>
- Keep state/M-RONZA-STATUS.md current: who has what, what landed.
- Answer in three lines at most.
```

يعمل القائد في `state/`، بقائمة سماح قصيرة: `launch` و`report` و`steer` و`tail`، والقراءة والكتابة. وليس عنده `git` إطلاقًا، فعبارة «لا يؤدي العمل» تفرضها قائمة الأدوات كما تقولها الكلمات.

## أمر واحد نصلحه أولًا: الـ ports

يعطي `launch` كل نسخة port خاصًّا بها، وقد رأيت ذلك السطر في الفصل 8. وهذا سبب وجوده. قبل أن يوجد، شغّلنا `check.sh` في نسختين معًا، كلتاهما على الـ port رقم 8191. وكانت النسخة B معطوبة عن قصد: غيّرنا التسمية التي يبحث عنها اختبار نموذج التواصل.

```term title="Two copies, one port"
$ # in work/B, while work/A is checking
$ ./check.sh | tail -2
  5 passed (18.6s)
check finished with exit code 0
$ cat server.log | head -1
node:events:497
```

نجحت نسخة معطوبة في خمسة اختبارات من خمسة، وخرجت بـ 0. كان الـ server الخاص بها قد مات على الـ port المشغول، فواصل `check.sh` عمله مقابل server النسخة A. اختبر code غير الـ code المقصود، وجاء الـ exit code مثاليًّا. هذا أسوأ أنواع الفشل في الحلقة، ولهذا تحتاج كلمة «أخضر» إلى سؤال بعدها: أخضر لأي commit؟ يبني الجزء الثالث الجواب. وإلى ذلك الحين، port واحد لكل نسخة.

## العقد

أرسلنا إلى القائد سطرًا واحدًا يشير إلى ملف مهمته ورسالة رونزا. فذهب يبحث عن `launch` في `~/bin` و`/usr/local/bin`، خارج المشروع. أجبنا No عند طلب الإذن ووجّهناه: الأدوات في الـ `PATH` عندك، فابقَ تحت `~/loop`.

ثم لم يقسّم العمل. أطلق sprint واحدًا، `S-RONZA-SALE`، للصفحة فقط، وقال إنه سيقرّر في أمر الـ server لاحقًا. فكتب الـ sprint سعر التخفيض مباشرة في `index.html`، محسوبًا باليد: `<s>1,890.00 ILS</s>` و`1,606.50 ILS`. أوقفناه قبل الـ push.

كان ملف المهمة يقول قسّم حسب الملكية، لكن الـ model الذي يقرأ مهمة قد يقرّر مع ذلك أن الطلب له مالك واحد. هذا ثمن الاعتماد على التقدير بدل الخوارزمية. فأضفنا إلى ملف المهمة سطرًا، وبدأنا قائدًا جديدًا من الملفات.

```markdown title="Added to ~/loop/state/M-RONZA-MISSION.md"
- A price is data, and API owns it. The page never computes a price.
  So a sale always has two halves.
```

وهذه المرة كتب العقد قبل أن يطلق أي شيء. الملف طويل، فهذا لبّه.

```markdown title="From ~/loop/state/SALE-CONTRACT.md, written by M-RONZA"
# Contract: SALE (15 percent off the chair until 30 November)

Owner of this file: the lead (M-RONZA). Neither sprint changes it.

## The one endpoint
GET /api/sale. Always answers 200 with JSON.

Sale running:
{ "sale": { "ends_on": "2026-11-30",
            "ends_text": "Sale ends 30 November",
            "items": { "chair": { "was_text": "£120.00",
                                  "now_text": "£102.00" } } } }
No sale: { "sale": null }

## Rules for the fields
- items holds only products on sale. The lamp is never a key.
- was_text and now_text are display strings. The page shows them as
  they are and never does arithmetic on them.
- now_text is always 85 percent of the normal price.
- The sale is off once today is after ends_on.

## What each side does when the other fails
- Page, when /api/sale is slow, not 200, bad JSON or the network
  fails: normal price, no sale line, no error for the customer.
- API, when the sale data cannot be read: { "sale": null } with
  status 200. It never answers 500 for this.
```

انظر إلى ما يحسمه هذا الملف. كل طرف يعرف أسماء الحقول بالضبط من دون أن يكلّم الآخر. وكل طرف يعرف ما يفعل إن غاب الآخر، وهذا مهم لأنهما سينتهيان في وقتين مختلفين. والجملة التي تخصّ الحساب قرار كان سيُتخذ مرتين لولاها، وربما بطريقتين مختلفتين.

والتقط القائد ثلاثة أشياء من غير أن يُطلب منه. قال قسم <span dir="ltr">"Customer words"</span> عنده <span dir="ltr">"no exclamation marks"</span>، فقد وصلت memory الفصل 9 إلى القائد، وعبره إلى الـ briefs كليهما. وأرسل المنطقة الزمنية إلى sprint الـ API في صورة سؤال: يطلب العقد من ذلك الـ sprint أن يكتب المنطقة التي يستعملها، فاختار `Asia/Jerusalem` وقال في ملف حالته إن هذا اختياره هو. ووضع افتراضًا أيضًا. صارت «نهاية الشهر» 30 نوفمبر، ولم يسأل. كان ذلك سهلًا، وصحيحًا بالنسبة إلى التاريخ الذي شغّلناه فيه. لكنه يبقى قرارًا، فمكانه الملف الذي تراه فيه رونزا، وهو هناك فعلًا.

لكن أعد قراءة قيم المثال. العقد يكتب الأسعار بالجنيه، في متجر يبيع بالشيكل. وملف المهمة يقول إن السعر بيانات وإن الـ API يملكها، فلم يُضلَّل أي sprint، والصفحة تعرض `1,606.50 ILS`. لم ينتبه أحد إلى ذلك السطر. ولو كان العقد أقل إحكامًا لصار bug.

وفي الفصل 9 من الكتاب الخامس النسخة الحقيقية من هذا: في 5 أكتوبر أبقى ملف عقد واحد نصفًا للويب ونصفًا بـ Swift متطابقين على جهازين، وحين وجد sprint الـ Swift عيبًا في سطر واحد أعاد ما وجده عبر القائد، ولم يبنِ شيئًا آخر في صمت.

## ثلاث sessions

ثم كتب القائد brief لكل طرف وأطلق sprints اثنين.

```term title="The lane, one request becoming two tasks"
$ cat logs/lane.log
11:20 note   [shell] Ronza's sale message handed to M-RONZA
11:21 assign [M-RONZA] S-RONZA-SALE on task/sale: 15 percent off
             the chair until end of month
11:26 note   [shell] Adam: one sprint was wrong, the sale has two
             owners. Started the lead again
11:27 assign [M-RONZA] S-RONZA-SALE-API on task/sale-api: the
             server side of 15 percent off the chair until 30
             November
11:28 plan   [S-RONZA-SALE-API] Starting SALE API: reading
             contract, serve.js, api/ and checks
11:28 assign [M-RONZA] S-RONZA-SALE-PAGE on task/sale-page: show
             the 15 percent off the chair on the page
11:28 plan   [S-RONZA-SALE-PAGE] Sale on the chair card:
             data-product hook, /api/sale fetch with fallback,
             strike-through price, end line, own tests under
             tests/sale-page.*
11:30 result [S-RONZA-SALE-API] SALE API pushed to task/sale-api
             (0330187); check.sh exit 0, 11 passed; no server-side
             chair quote or charge found, noted; status file
             written
11:32 result [S-RONZA-SALE-PAGE] Sale shown on chair card, pushed
             task/sale-page (c5a2e68). Check 1 red: 404 /api/sale
             until task/sale-api lands. Status:
             state/S-RONZA-SALE-PAGE-STATUS.md
11:32 error  [S-RONZA-SALE-PAGE] check 1 (shop.spec 'page loads
             with no errors') fails: 404 /api/sale, server route
             is on task/sale-api not merged; decision needed
```

سطور `assign` مختومة بـ `[M-RONZA]` لأن `launch` عمل داخل تلك الـ session، و`report` سأل `tmux` أين هو. وقد قُصّت التواريخ لتناسب الصفحة.

احتجنا إلى أكثر من محاولة حتى نحصل على lane يمكن تصديقه. في تشغيل سابق لهذا الفصل حذف الـ wrapper الخاص بمختبرنا متغيّرًا لـ `tmux`، فخرج سطرا `assign` مختومين باسم session خطأ. كان الذنب ذنبنا لا ذنب الـ script، لكن الـ lane الذي يكذب في هوية المتكلم أسوأ من عدمه، فأوقفنا الـ sessions الثلاث بالـ PID وبدأنا من جديد.

انظر إلى ما نجا. كان العقد والـ briefs على القرص. قرأ القائد الجديد ملفَّي مهمته وحالته، وأطلق منهما. وأدّى درس الفصل 6 عمله: الـ session هي العامل، والملف هو المهمة. خسرنا بضع دقائق، ولم نخسر شيئًا من التفكير.

ولم يكن هذا عملًا بلا رقيب. في التشغيل أعلاه توقف القائد عند طلب الإذن ست مرات، والـ sprints ست مرات بينهما، وأغلبها لأوامر مركّبة لم يطابقها أي سطر في قائمة السماح. وحلّ script صغير من عندنا محل آدم عند طلبات الإذن: يقول Yes لكل ما يبقى داخل المختبر، ويتوقف عند أي شيء آخر، ويسجّل كل جواب. يشغّل الأسطول عمله بلا رقيب، وهذا يُكتسب سطرًا بعد سطر في قائمة السماح. لم نصل نحن إلى ذلك بعد، ونفضّل أن نريك العدد.

## أين التقى النصفان

نتيجة كل sprint لا تغطي إلا نصفه. كان sprint الـ API أخضر على server لم يعرضه أحد على الصفحة. واستعملت اختبارات التخفيض في sprint الصفحة `/api/sale` مختلقًا، وفشلت الصفحة الحقيقية في الفحص 1 بخطأ 404، لأن الـ route الذي تحتاج إليه كان على الـ branch الآخر. وقال الـ sprint ذلك في سطر `error`، وهذا صدق، وهو الصواب تمامًا. فلم يكن أحد قد عرض الصفحة بعد على الـ server الحقيقي. هذا هو السؤال الذي يقرّر هل نجح التقسيم، ولم يكن في وسع أيّ من الـ sprints الإجابة عنه.

دمج آدم الـ branches الاثنين في نسخة مؤقتة، بلا أي agent.

```term title="The two halves in one copy"
$ git merge --no-edit origin/task/sale-api
$ git merge --no-edit origin/task/sale-page
$ ./check.sh > check.txt
```

```text title="The end of check.txt"
  1 failed
    tests/shop.spec.js:35:1 › the page looks the same as last time
  21 passed (56.7s)
check finished with exit code 1
```

عمليتا merge، بلا أي تعارض. وسبب ذلك تقسيم الملكية في ملف المهمة: لم يلمس الطرفان ملفًا واحدًا، وكان لكل sprint ملف اختباراته. اختفى الـ 404 ونجح الفحص 1. والسطر الأحمر الوحيد هو لقطة الشاشة، تسأل السؤال الذي تسأله دائمًا. والفحص حقيقي، لكنه لا يثبت المطلوب بعد، فشغّلنا الـ server الحقيقي وقرأنا البطاقات بـ Playwright على عرض الهاتف.

```text title="Each card, read from the running page at 360 pixels"
Oak reading chair | 1,890.00 ILS 1,606.50 ILS | Sale ends 30 November | Add to cart
Brass desk lamp | 1,250.00 ILS | Add to cart
Clay vase | Sold out | 340.00 ILS | Add to cart
sale line right edge 312
```

التقى النصفان من المحاولة الأولى. جاء `1,606.50 ILS` من الـ server نصًّا، ولم يُمسّ المصباح، وبقي سطر التخفيض داخل الشاشة. نظرت رونزا إلى الصفحة وقالت نعم، فجدّد آدم الـ baseline، ونجح الفحص في الـ 22 كلها. ولم يجد أيّ من الـ sprints في العقد عيبًا يوقف العمل، فلم يعد شيء إلى القائد.

تشغيل نظيف واحد على عقد صغير يُظهر أن الطريقة قد تنجح، ولا يُظهر أنها ستنجح دائمًا، وعقد بعنوان واحد فيه مواضع قليلة للخطأ. تذكّر قصة 5 أكتوبر في الكتاب الخامس، حين كان في العقد نفسه سطر معيب.

## رسالة القائد الأخيرة

يذهب `result` من الـ sprint إلى الـ lane لا إلى القائد، فالقائد لا يعرف أن شيئًا اكتمل حتى يخبره أحد. وجّهناه بـ steer ليقرأ الـ lane، فتجاوز حدّ الأسطر الثلاثة، وذكر ما هو على الـ branches وما بقي لرونزا.

```text title="From M-RONZA, ending"
The sale is built on two branches, neither merged.
Ronza needs to decide three things:
1. Is 15% off the chair (1,890.00 ILS to 1,606.50 ILS, ending 30
   November, Asia/Jerusalem time) right, and is the sale go-live?
2. There is no cart or checkout on the server, so the sale price is
   shown but would not be charged. Does she want that built as
   separate work?
3. Should task/sale-api merge first so check 1 goes green? That
   merge is Adam's call, not hers.
```

السؤال الثاني هو الذي لم يفكر فيه أحد، طرحه الـ sprint الذي اصطدم به وحمله القائد إلى أعلى. والسؤال الثالث يعرف صاحبه. أما الـ merge فبقي لآدم، وقد نفّذه.

::: try
1. خذ تغييرًا يعبر ملفين لهما مالكان مختلفان. اكتب العقد بنفسك أولًا، واذكر فيه ما يفعله كل طرف إن غاب الآخر.
2. شغّل قائدًا بملف مهمة وبلا نسخة من الـ code. ولا تعطه أي أداة `git`.
3. أطلق منه sprints اثنين، واقرأ العمل كله من `tail`.
4. ادمج الاثنين في نسخة مؤقتة، واختبر مقابل الـ server الحقيقي لا الـ mocks. واكتب أين التقيا وأين لم يلتقيا.
:::

::: key
القائد يقرأ، ويقسّم حسب الملكية، ويكتب الـ briefs، ويتابع. وليس عنده نسخة من الـ code. حين يكون للطلب نصفان، يأتي ملف عقد واحد أولًا، ويعمل كل طرف منه وحده. كل `assign` يذهب إلى الـ lane. علامة الصح الخضراء عند كل نصف لا تثبت إلا ذلك النصف، فالاختبار الحقيقي هو الاثنان معًا، مقابل الـ server الحقيقي، يشغّله شخص لم يكتب أيًّا منهما.
:::
