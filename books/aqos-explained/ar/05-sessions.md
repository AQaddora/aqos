%% track: all
%% kicker: الاسم هو العنوان
# الـ sessions: CONTROL و M-CONTROL والـ maestros والـ sprints

كل agent في AQOS هو في حقيقته الشيء نفسه: برنامج Claude Code يعمل داخل session (جلسة) في `tmux` لها اسم. ما يجعل واحدة <span dir="ltr">"maestro"</span> وأخرى <span dir="ltr">"sprint"</span> هو اسمها، والملف الذي وُلدت معه، والمدة المتوقّع أن تعيشها.

## لماذا tmux

الكتاب الأول قدّم `tmux` كطريقة لإبقاء الـ terminal حيًّا بعد أن تغلق النافذة. هذه الخاصية الواحدة هي الأساس هنا. الـ session التي تبدأ داخل `tmux` على server تواصل العمل حين ينقطع من بدأها، أو ينام، أو يفقد الإشارة.

ويمنح `tmux` قدرتين يعتمد عليهما بقية AQOS. أي script يستطيع أن **يكتب داخل** session باسمها (`tmux send-keys`) وأن **يقرأ شاشتها** باسمها (`tmux capture-pane`). والـ dispatch والـ watchdogs وأزرار القرارات كلها مبنية من هذين الفعلين.

::: analogy
تخيّل عمارة تبقى أضواء غرفها مشتعلة بعد أن تخرج منها. على باب كل غرفة اسم. تستطيع أن تدسّ ورقة تحت أي باب دون أن تدخل، وتستطيع أن تنظر من النافذة لترى ما على المكتب. هذا هو `tmux` للأسطول: غرف بأسماء، وأوراق تحت الأبواب، ونوافذ تنظر منها.
:::

## عُرف التسمية

لأن الـ scripts تخاطب الـ sessions بأسمائها، فالأسماء تتبع نمطًا صارمًا.

| الاسم | النوع | العمر | المهمة |
|---|---|---|---|
| `CONTROL` | قائد فريق الجهاز | طويل | يملك آلة واحدة. يمسح، ويصنّف، ويُنشئ، ويوجّه، ويبلّغ. لا ينفّذ العمل. |
| `M-CONTROL` | الـ lane الأعلى | طويل | تعمل على box-1. الـ session الوحيدة التي تصل إليها رسائل أحمد من Telegram، والوحيدة التي تقرأ الـ lane كله. |
| `CONTROL-<NAME>` | control جانبي | مهمة واحدة | control ثانٍ على الجهاز نفسه لمهمة موازية. لا يستطيع إنشاء controls جانبية أخرى. يتقاعد حين تكتمل المهمة. |
| `M-<PROJECT>` | maestro | طويل | يملك مشروعًا أو خط عمل، مثل خط الـ staging. يوجّه الـ sprints، ويراجع، ويحمل السياق. |
| `S-<TOPIC>` | sprint | مهمة واحدة | يولد مع brief، ويعمل في نسخته الخاصة من الـ code، ويفتح pull request، ويبلّغ، وينتهي. |

فحين ترى `S-SHOP-SWIFT` تعرف ثلاثة أشياء فورًا: هو sprint، ويخصّ منتج <span dir="ltr">"shop"</span>، وموضوعه جانب Swift. وحين ترى `M-SHOP-STAGING` تعرف أنه قائد طويل العمر لخط الـ staging في المنتج نفسه.

والمشروع الواحد قد يحمل عدة maestros في وقت واحد. الـ doctrine تقول ذلك مباشرة:

<blockquote dir="ltr" style="text-align:left"><p>One project can carry several maestros at once ... that is normal and correct, not a duplication bug. What is a bug is two maestros silently editing the same branch.</p></blockquote>

أي: وجود عدة maestros لمشروع واحد طبيعي وصحيح، وليس تكرارًا خاطئًا. الخطأ هو أن يعدّل اثنان منهم الـ branch نفسه في صمت.

## القاعدة التي تعرّف الـ control

في الـ doctrine، بكلمات أحمد وبتاريخ 24 سبتمبر 2026، سطران عن معنى session الـ control.

<blockquote dir="ltr" style="text-align:left"><p>A CONTROL that cannot describe its own machine is not a CONTROL. It is a tab.</p></blockquote>

<blockquote dir="ltr" style="text-align:left"><p>CONTROL steers. It does not execute. When CONTROL finds itself doing the work, it has already failed. Spawn a maestro and steer it instead.</p></blockquote>

السطر الأول يقول: الـ control الذي لا يستطيع أن يصف آلته ليس control، بل مجرد تبويب. والثاني يقول: الـ control يوجّه ولا ينفّذ، وحين يجد نفسه ينفّذ العمل فقد فشل، وعليه أن يُنشئ maestro ويوجّهه.

والسطر الثاني يفسّر لماذا تبقى الـ session العليا نافعة أيامًا. الـ session التي تكتب code تملأ سياقها بالـ code. والـ session التي تقرأ التقارير وتكتب التعليمات فقط تحتفظ بذهن صافٍ. مدير الموقع الذي يحمل مطرقة يكفّ عن الرد على الهاتف.

## الجهاز بنظرة واحدة: `aq box`

على الـ control أن يكون قادرًا على وصف آلته. وأداة ذلك هي `aq box`. رأس الملف نفسه يصفها بأنها أمر <span dir="ltr">"cheap shell"</span> بلا <span dir="ltr">"model calls"</span>: تشغيلها لا يكلّف شيئًا.

```term title="box-1"
$ aq box
BOX box-1  |  2026-10-05T19:20:00Z  |  up 20 days
  load 1.12 0.98 0.87   disk 31G free   mem 9.1Gi free

SESSION                    PANES    IDLE      WINDOW
M-CONTROL                  1        live      claude
M-SHOP-STAGING             1        4m        claude
S-SHOP-SWIFT               1        11h       claude
CONTROL                    1        38m       claude
```

عمود `IDLE` هو المفيد. الـ session التي أخرجت شيئًا في الدقائق الخمس الأخيرة تظهر `live` بالأخضر. بعد ذلك تظهر الدقائق، حتى ساعتين. وما فوق الساعتين يظهر بالساعات، وبالأحمر. والـ sprint الذي بقي ساكنًا إحدى عشرة ساعة إما انتهى ونُسي، وإما علق، وفي الحالين لا بد أن ينظر فيه أحد. والفصل 18 يشرح من يكون هذا الأحد في الثالثة فجرًا.

## الأمر `aq`

على الـ runner، `aq` موزّع صغير جدًّا: كلمة واحدة، ثم فعل.

| الأمر | ماذا يفعل |
|---|---|
| `aq box` | يصف هذه الآلة وما عليها من sessions |
| `aq lane [n]` أو `aq lane --all` | يقرأ آخر سطور الـ lane (الفصل 10) |
| `aq up "<line>"` | يرفع سطرًا واحدًا إلى الـ lane |
| `aq side <name> "<mission>"` | يُنشئ control جانبيًّا لمهمة موازية |
| `aq doctrine` | يطبع الـ doctrine |
| `aq ls` | يسرد الـ sessions |

::: note
على الـ Mac الذي يتحكّم نسخة أوسع من `aq` فيها معارض مرئية للـ panes والتبويبات. ذلك الـ Mac كان غير متصل يوم البحث، فتلك الميزات معروفة هنا من التوثيق فقط، ولا نصفها بالتفصيل.
:::

## كيف تولد الـ session

تحتاج الـ session إلى ثلاثة أشياء: اسم، وحساب تعمل عليه، وتعليمة أولى.

**الحساب.** الأسطول يعمل على عدة حسابات اشتراك في Claude (الفصل 19). والـ session تبدأ عبر مُطلِق صغير، `aqos-claude-as <account>`، يثبّتها على حساب واحد بأن يوجّه Claude Code إلى المجلد الخاص بذلك الحساب. في ذلك المجلد تسجيل دخول الحساب، ونصوص محادثاته، وملفات ذاكرته، وإعداد النموذج. والـ sessions تعمل باسم مستخدم بلا صلاحيات اسمه `aqos`، وليس باسم المدير أبدًا.

ويترتب على ذلك أمر يجدر حفظه: **الـ session تبقى على الحساب الذي بدأت به**. إن نفد ذلك الحساب، فلن يفيد تعديل ملف إعدادات في شيء. يجب نقل الـ session، مع محادثتها، إلى حساب آخر. والأداة التي تتولى هذا النقل من أكثر أدوات النظام عنايةً في كتابتها.

**الإطلاق.** الـ sprints التي تبدأ من الطابور تستعمل script واحدًا:

```term title="box-1"
$ /opt/aqos/sprints/launch-sprint.sh S-SHOP-WEB brief.md auto
```

الـ arguments هي اسم الـ session، والملف الذي فيه الـ brief، وحساب. مع `auto` يختار الـ script الحساب النشط الأقل استعمالًا مؤخرًا، فيدور العمل بين الحسابات بدل أن يستنزف واحدًا. والـ token الخاص بالحساب يُقرأ من ملف. ولا يُمرَّر أبدًا على سطر الأمر، فهناك كان سيظهر في قائمة الـ processes.

**التعليمة الأولى.** الـ sprint يولد مع مواصفة مكتوبة. وقالب الأسطول لهذه المواصفة من ستة أجزاء.

```flow dir=v caption="قالب مواصفة الـ sprint"
الرأس | أي مشروع، وأي repositories، وأي branch.
السياق المتحقَّق منه | كل ما هو معروف سلفًا، حتى لا يعيد الـ sprint استنتاجه ولا يعيد الجدال فيه.
متطلبات البناء | ما الذي يجب أن يكون موجودًا في النهاية.
بوّابات الجودة | الاختبار أولًا. مرّتان من مراجعة الـ code. واختبار قبول لما يراه المستخدم.
المسار | commits صغيرة، ثم push للـ branch، ثم pull request. لا merge أبدًا إلا إن منحته المواصفة صراحة.
التقرير الأخير | الحالة الصادقة: "Blocked/partial beats cosmetic done."
```

جملتان من ذلك القالب تستحقان قراءة متأنّية. الأولى: <span dir="ltr">"NEVER merge unless the spec explicitly grants merge-on-green with a named acceptance gate."</span> أي لا merge أبدًا إلا إن نصّت المواصفة عليه مع بوّابة قبول مسمّاة. مهمة الـ sprint تنتهي عند الـ pull request. والثانية: <span dir="ltr">"If a request is TOO BIG for one sprint, it is DECOMPOSED into multiple dispatches."</span> أي أن الطلب الأكبر من sprint واحد يُفكَّك إلى عدة dispatches. الـ sprint صغير عن قصد.

## الـ controls الجانبية

أحيانًا يجب أن تجري مهمة مستقلة كاملة على جهاز دون إزعاج الـ control الرئيسي فيه: ترحيل، أو تحقيق، أو تأليف كتاب. لهذا يوجد **الـ control الجانبي**:

```term title="box-1"
$ aq side BOOKS "write and render the three books, do not publish"
```

هذا يُنشئ session اسمها `CONTROL-BOOKS` مع ورقة ميلاد من تسعة سطور: مهمتك، ومن أنشأك، واقرأ الـ doctrine، ونفّذ `aq box`، وأنت تملك مهمة واحدة، وبلّغ عند المحفّزات الأربعة، ولا تقتل session أبدًا، ولا تُنشئ controls جانبية أخرى، وتقاعد حين تكتمل المهمة. والقيد على الإنشاء مقصود. الـ control الذي يُنشئ controls تُنشئ controls: هكذا يتحوّل الأسطول المرتَّب إلى زحام.

## الشيء الواحد الذي لا يفعله أحد

قاعدة واحدة في الـ doctrine معلَّمة بأنها مطلقة:

<blockquote dir="ltr" style="text-align:left"><p>Never <code>tmux kill-session</code>. Ever.</p></blockquote>

قد تحمل الـ session عملًا لا يوجد في أي مكان آخر: تعديلًا لم يدخل commit بعد، أو خطة نصف مكتوبة، أو النسخة الوحيدة من خيط تفكير. وقتلها بدعوى «التنظيف» قد يضيّع ساعات. لذلك تُوجَّه الـ sessions، وتُنقل بين الحسابات، وتُمسح وتُنعَش، أو تُترك لتتقاعد. لا تُقتل. والقاعدة الجديدة أو الـ skill الجديدة تنطبق على الـ session القادمة، أما الـ sessions العاملة فتُوجَّه، ولا يُعاد تشغيلها أبدًا لتأخذ بها.

::: key
الـ session هي Claude Code داخل غرفة `tmux` لها اسم. الاسم يخبرك بنوعها. الـ controls توجّه ولا تنفّذ. الـ maestros تحمل سياق المشروع. الـ sprints تؤدي مهمة واحدة وتنتهي عند pull request. ولا أحد يقتل session.
:::

::: ahmed
كسرتُ هذه القاعدة مرة، و session كان فيها عمل جارٍ هي التي دفعت الثمن. منذ ذلك اليوم وهي مكتوبة بحروف كبيرة في ثلاثة مواضع. إن لم تكن متأكدًا أن الـ session انتهت، فهي لم تنتهِ.
:::
