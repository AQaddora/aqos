%% track: everyone
%% kicker: ما قاله، وما حدث
# prompt واحد

قالت رونزا: «يقول إنه انتهى. فهل انتهى؟»

نظر آدم إلى الشاشة، ثم إليها. كان السؤال في محله، وسيبقى السؤال الوحيد في بقية هذا الكتاب.

في هذا الفصل مهمة حقيقية واحدة مع agent واحد. وقد سارت على ما يرام، كما تبيّن لاحقًا. ومع ذلك سنفعل ما فعلته رونزا بعدها، بالترتيب: نقرأ ما قاله الـ agent، ونشغّل الفحص، ونقرأ التغيير. والثلاثة لا تقول الشيء نفسه.

## ابنِ المجلد

كل شيء من هنا فصاعدًا يعيش في `~/loop`. ابدأ من المتجر كما تركه الفصل 20 من الكتاب الثالث، بعد إصلاح عيوبه الثلاثة ونجاح `check.sh`. أبقِ الفحوص الأربعة كلها، ومنها لقطة الشاشة.

```term title="Making ~/loop"
$ mkdir -p ~/loop/state ~/loop/logs ~/loop/bin
$ cp -r ~/shop ~/loop/shop
$ cd ~/loop/shop
$ git init -b main
$ git add -A
$ git commit -m "Ronza's shop, end of Book 3"
```

`~/shop` يرمز إلى مكان نسختك من الكتاب الثالث، أينما كان. وعادة الكتاب الأول تنطبق هنا: يجب أن يذكر `.gitignore` كلًّا من `node_modules/` و`test-results/` و`server.log` قبل أن تشغّل `git add`. أما الـ bare repository الذي يقوم مقام GitHub فيأتي في الفصل 8.

إضافة صغيرة واحدة إلى `serve.js` من الكتاب الثالث، لأجل الفصل التالي. صار route التقييمات يجيب من ملف صغير، `api/reviews.json`، ومتغيّر واحد يعطّله، فنرى ذلك العطل متى شئنا. وقد لففنا الأسطر لتتسع الصفحة:

```javascript title="serve.js, the reviews route"
if (url === "/api/reviews") {
  if (process.env.REVIEWS_DOWN) {
    res.writeHead(500); return res.end("reviews down");
  }
  res.writeHead(200, { "Content-Type": "application/json" });
  return res.end(fs.readFileSync(
    path.join(__dirname, "api/reviews.json")));
}
```

شغّل الفحص مرة قبل أن تلمس أي شيء. عليك أن تعرف أنه كان أخضر قبل وصول الـ agent، وإلا فلن تعني لك النتيجة الحمراء لاحقًا شيئًا.

```text title="./check.sh, before the task"
Running 4 tests using 1 worker

  ✓  1 tests/shop.spec.js:3:1 › the page loads with no errors (1.2s)
  ✓  2 tests/shop.spec.js:13:1 › the price stays on a phone screen (1.2s)
  ✓  3 tests/shop.spec.js:20:1 › the contact button works (1.6s)
  ✓  4 tests/shop.spec.js:27:1 › the page looks the same as last time (3.8s)

  4 passed (11.1s)
check finished with exit code 0
```

::: note
استعملت تشغيلاتنا Claude Code 2.1.316 مع أصغر نماذجه، Haiku 5.5، لتبقى التكلفة منخفضة. قد يعمل النموذج الأكبر بطريقة مختلفة، فلن يطابق سجلّك سجلّنا كلمة بكلمة. وثبّتنا Playwright على الإصدار 1.64.0 الذي يناسب المتصفّح الموجود عندنا. وإصدارك يمكن أن يكون أيًّا كان ما ثبّته الكتاب الثالث.
:::

## prompt واحد

طلب رونزا هو أول مهمة في الكتاب، T1. تريد سطرًا واحدًا، «Free delivery over 500 ILS»، تحت عنوان This week.

قابلت `claude -p` في الكتاب الأول: اسأل مرة، واطبع الجواب، واخرج. نضيف إليه شيئًا واحدًا، قائمة بالأدوات التي يستعملها الـ agent دون أن يستأذن.

```anatomy caption="prompt واحد، مع قائمة قصيرة من الأذونات"
claude -p | اسأل مرة، واطبع الجواب، واخرج
"Add a line..." | المهمة، بكلمات رونزا
--allowedTools | ما يفعله دون أن يتوقف ليسأل
"Read Edit Glob Grep" | قراءة الملفات وتعديلها والبحث فيها. لا shell عام
```

شغّلناه من داخل المتجر، وانتهى في نحو تسع ثوانٍ.

```term title="~/loop/shop"
$ claude -p 'Add a line under "This week" that says: Free delivery
    over 500 ILS' --allowedTools "Read Edit Glob Grep"
I added the line "Free delivery over 500 ILS" directly under the
"This week" heading in `index.html` (line 14), as a `<p>` element
above the product grid. I didn't change anything else or commit
it.
```

استغرق ذلك أربعة turns وثلاث أدوات: بحث عن عبارة This week، وقرأ `index.html`، وأجرى تعديلًا واحدًا. لففنا الأمر هنا ليتسع للصفحة، وكان التشغيل سطرًا واحدًا. وقدّر الـ CLI تكلفته بنحو ثلث سنت أمريكي.

اقرأ الجواب مرة أخرى كما قرأته رونزا. إنه واضح ومحدّد ومتواضع. يذكر ملفًا وسطرًا. بل يقول ما لم يفعله. لو أرسله إليك زميل لشكرته ومضيت.

والآن الخطوتان الأخريان.

## الخطوة الثانية: الفحص

```text title="./check.sh, after the task"
  ✓  1 tests/shop.spec.js:3:1 › the page loads with no errors (1.1s)
  ✓  2 tests/shop.spec.js:13:1 › the price stays on a phone screen (848ms)
  ✓  3 tests/shop.spec.js:20:1 › the contact button works (1.0s)
  ✘  4 tests/shop.spec.js:27:1 › the page looks the same as last time (3.9s)

  Error: expect(page).toHaveScreenshot(expected) failed

  Expected an image 1280px by 1068px, received 1280px by 1102px.
  121278 pixels (ratio 0.09 of all image pixels) are different.

  1 failed
  3 passed (17.2s)
check finished with exit code 1
```

أحمر. يخرج الفحص بالرقم 1، وكل ما يعمل من دونك، من cron إلى CI، ينظر إلى ذلك الرقم.

انقبض قلب رونزا قليلًا. قال الـ agent إنه انتهى، ولم يذكر في جوابه أي فحص فاشل. هل كان يكذب؟

لا. اقرأ جوابه مرة أخرى. لم يقل قط إن الفحص نجح. لم يذكر الفحص أصلًا، لأنه لم يشغّله. لم نعطه shell، ولم نخبره أن هناك فحصًا. فعل ما طلبناه، ثم وصف ما فعله بدقة. الفجوة كانت فيما لم يسأل عنه أحد.

والسطر الأحمر يؤدي عمله أيضًا. زاد طول الصفحة 34 pixel، وهذا بالضبط ما يجب أن يفعله سطر جديد. وقد أخبرك الكتاب الثالث بما يأتي بعد ذلك: ينظر إنسان ويقول «نعم، هذا التغيير مقصود». الفحص لا يستطيع أن يعرف ذلك. ولم يكن عند الـ agent سبيل إلى معرفته.

فينظر إنسان. في `test-results/` تجد `shop-actual.png` و`shop-expected.png` و`shop-diff.png`.

## الخطوة الثالثة: التغيير

فتحت رونزا `shop-actual.png`. كان السطر تحت العنوان، بخط النص العادي، والبطاقات تحته، ولا شيء في غير مكانه. وقرأ آدم الـ diff، وهو السجل الصادق لما حدث.

```term title="~/loop/shop"
$ git status --short
 M index.html
$ git diff
--- a/index.html
+++ b/index.html
@@ -11,6 +11,7 @@
   <img class="hero" src="/img/hero.jpg" alt="The workshop">
   <main>
     <h2>This week</h2>
+    <p>Free delivery over 500 ILS</p>
     <div class="products">
```

ملف واحد، وسطر واحد مضاف، ولا شيء آخر. هذه المرة يتفق الادّعاء والـ diff والصورة. الآن فقط يصحّ القول إن العمل انتهى، ورونزا هي صاحبة القول. جدّد آدم الـ baseline، كما بيّن الكتاب الثالث، وشغّل الفحص مرة أخرى.

```term title="~/loop/shop"
$ node serve.js > server.log 2>&1 &
$ SERVER=$!
$ npx playwright test --update-snapshots
$ kill "$SERVER"
$ ./check.sh
  4 passed (9.6s)
check finished with exit code 0
$ git add -A
$ git commit -m "T1: free delivery line under This week"
```

في الـ commit ملفان: `index.html`، وصورة الـ baseline الجديدة. والصورة جزء من التغيير. إنها تسجّل ما وافقت عليه رونزا.

## الحقائق الثلاث

كان بوسعنا أن نختار مهمة ساءت، وسترى عدة مهام كهذه قريبًا. لكن هذه أنسب لدرس أول، لأن الـ agent قال الحقيقة ومع ذلك لم يكفِ ادّعاؤه.

```cards cols=3 caption="ثلاثة أشياء تقرؤها بعد أي تشغيل لـ agent"
[claim] ما قاله | قصده، وذاكرته عمّا فعله. مفيد وسهل القراءة. ويغطّي ما خطر له أن يذكره.
[check] ما قاسه برنامج | exit code من شيء لم يكتبه الـ agent. لا يعرف إلا ما تغطّيه اختباراته.
[diff] ما تغيّر فعلًا | الحقيقة كاملة عن الملفات. ولا يقول شيئًا عن سلوك الصفحة.
```

كل واحد يغطّي ما يفوت الآخرين. فات الادّعاء الفحصَ الأحمر. ولم يستطع الفحص أن يميّز تغييرًا مطلوبًا من صفحة معطّلة. ولم يستطع الـ diff أن يُظهر شكل الصفحة. ومعًا كانت كافية لتقول رونزا نعم.

في الفصل 13 من الكتاب الخامس الجملة التي وراء هذا كله، عن سبب طلب الأسطول للأدلة: الـ agents بارعون جدًّا في الإخبار بما قصدوا أن يحدث. احتفظ بكلمة «قصدوا». معناها أضيق من «كذبوا». الـ agent جالس داخل مهمته، ويبلّغ عنها كما رآها.

::: warn
في المرة القادمة قد يكون عند الـ agent shell، وقد يشغّل الفحص، وقد يخبرك أنه نجح. هذا أفضل. لكنه يبقى ادّعاءً حتى ترى الـ exit code بعينك. ابتداءً من الفصل 7 ستجمع هذه الأشياء آليًّا. أما الآن فافعلها بيدك، لأنك لن تعرف قيمة الأتمتة حتى تحسّ الفرق.
:::

ولاحظ أيضًا ما فعله `--allowedTools` لأجلنا. لم يستطع الـ agent تشغيل أي شيء، فلم يستطع كسر شيء خارج تلك الملفات. ابدأ بقائمة ضيقة. قاعدة الكتاب الأول عن الموافقات الشاملة تنطبق مضاعفة على تشغيل لا يراقبه أحد، والفصل التالي يريك ما تسمح به قائمة أوسع.

::: try
أعطِ الـ agent عندك تغييرًا صغيرًا ظاهرًا واحدًا على مشروع تحت Git. شغّل فحصك قبل أن يبدأ. ثم بهذا الترتيب: اقرأ جوابه، وشغّل الفحص، واقرأ `git diff`. اكتب شيئًا واحدًا أخبرك به كل واحد من الثلاثة ولم يخبرك به الآخران. وإن لم يكن عندك فحص، فهذا ما اكتشفته.
:::

::: key
كلمة «انتهيت» من الـ agent تقرير عمّا قصده وعمّا يتذكّره. شغّل فحصًا لم يكتبه، واقرأ الـ diff. وحين يتفق الادّعاء والفحص والـ diff، يستطيع إنسان أن يقرّر. والفحص الأحمر على تغيير مطلوب ليس فشلًا من الـ agent. إنه الفحص يسألك سؤالًا.
:::

::: ahmed
أبني اليوم بأسطول كامل من هذه الـ agents، ويسألني الناس أحيانًا: هل أغنتك عن الأساسيات؟ بل العكس. لم تجعلني أسرع إلا لأنني أستطيع قراءة ما تفعله.
:::
