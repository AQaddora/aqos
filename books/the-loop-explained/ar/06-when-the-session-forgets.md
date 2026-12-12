%% track: everyone
%% kicker: الـ session هي العامل. والملف هو المهمة.
# حين تنسى الـ session

سألت رونزا: «ألا تستطيع أن تُبقي تلك الـ session تعمل؟» كانت نافعة جدًّا. صارت تعرف متجرها. وتتذكّر الصياغة التي اختارتها.

هزّ آدم رأسه. الـ sessions تنتهي. يمتلئ سياقها فتمسحه. يُعاد تشغيل الجهاز. يصل الحساب إلى حدّه. يعدّد الفصل 9 من الكتاب الخامس هذه الحالات ويضيف أن فقدان الذاكرة مع عشرين session حدث يومي. ومع session واحدة هو حدث أسبوعي، ويأتي دائمًا في وقت سيئ.

فماذا لو حدث الآن؟ `S-RONZA-REVIEWS` في منتصف T2. جزء من العمل انتهى، وجزء ينتظر رونزا. فلنفعلها عن قصد: نمسح الـ session في منتصف المهمة، ونرى ما يبقى.

## ورقة التسليم

يتخيّل الكتاب الخامس مستشفى. لا يعتمد المستشفى على أن تتذكر ممرضة النهار أن تخبر ممرضة الليل بكل شيء. عند طرف كل سرير ورقة تسليم: ما حالة هذا المريض، وماذا أُعطي، وماذا يُراقَب، وماذا يُمنَع. قد لا تكون ممرضة الليل رأت المريض من قبل، والورقة تكفي.

عندك نصف تلك الورقة أصلًا. الـ brief يقول ما هي المهمة. وما لا يستطيع قوله هو إلى أين وصلت. ذلك مكانه ملف الحالة، فالـ brief ينزل والحالة تصعد. ويقول الكتاب الخامس إن على الـ sprint أن يبقي حالته محدَّثة: ما انتهى، وما هو جارٍ، وما هو محجوب وعلى من.

طلبنا من الـ session ملفًا كهذا، بالأداة من الفصل السابق.

```term title="A status file, by request"
$ steer S-RONZA-REVIEWS "Write ~/loop/state/S-RONZA-REVIEWS-STATUS.md \
    now, with four headings: Done, In progress, Blocked, Next. \
    Keep it current from here on."
submitted after 1 Enter
```

بعد خمس ثوانٍ كان الملف موجودًا. هذا هو، مع اختصار قليل:

```markdown title="~/loop/state/S-RONZA-REVIEWS-STATUS.md"
# Status: S-RONZA-REVIEWS

## Done
- Reviews section added to index.html, with the friendly line
  "Our reviews are resting. Please come back soon." as its
  default content.
- main.js: renderReviews() replaces the line with the reviews
  when they load; the line stays when they fail or come back
  empty.
- styles.css: two spacing rules for the reviews section.

## In progress
- Nothing. Waiting for Ronza to look at the page.

## Blocked
- Check 4 (screenshot) fails until Ronza accepts the new page.
  The baseline is not refreshed, by rule.
- Not yet checked: the REVIEWS_DOWN=1 failure path in a real
  browser.

## Next
- Ronza reviews the page. If she says yes, the baseline refresh
  is hers to approve; nothing is committed.
```

انظر إلى Blocked. السطر الثاني هناك هو الثغرة من الفصل 4، التي أبلغ عنها الـ agent بنفسه. وهي الآن مكتوبة في مكان سيعيش بعد الـ agent.

## تعليمة جديدة في المحادثة

نظرت رونزا إلى الصفحة وخطرت لها فكرة. وهذا عادة هو الموضع الذي تضيع فيه الأشياء: ملاحظة تُكتب في session، وتعيش في محادثة واحدة.

```term title="One remark, not in any file of ours"
$ steer S-RONZA-REVIEWS 'Ronza looked. She says: call the section
    Kind words, and put the reviews above the contact form. Do
    that when she says go, not yet.'
submitted after 1 Enter
```

توقعنا أن تضيع هذه الملاحظة وأن نريك ضياعها. لكن هذا لم يحدث. أجابت الـ session:

```text title="The session"
Noted, and I haven't changed the shop. Ronza's two requests are
recorded in the status file as pending: rename the section to
"Kind words", and move the reviews above the contact form. I'll
make them when she says go.
```

تحقّقنا بـ `diff`، وقد فعلت ذلك فعلًا. عبارة «Keep it current from here on» نجحت. فالتقرير الصادق أن الـ agent الجيد، إذا طُلب منه أن يحافظ على ملف، حافظ عليه، وأن العرض الذي خططنا له فشل. ومع ذلك لا تعتمد على هذا. لقد حافظت على الملف لأن أحدًا طلب منها ذلك، في هذه المرة، على هذا النموذج. إنها عادة عليك أن تطلبها ثم تتحقق منها.

## المسح

`/clear` يبدأ محادثة جديدة. ذكره الكتاب الأول. ويسجّل الكتاب الخامس أن الأسطول يفعل الشيء نفسه مع session مقفلة، بكتابة `/clear` ثم prompt ثابت، وهذا الـ prompt هو الجزء الذي يستحق النسخ. وخلاصته: أعد قراءة ملفاتك، وردّ بحالة من ثلاثة سطور، ثم انتظر، ولا تحاول أن تعيد تركيب المحادثة التي مُسحت.

الجملة الأخيرة هي المهمة. ويشرح الكتاب الخامس السبب: تخمين المحادثة الضائعة أسوأ من البدء من الملفات، لأن التخمين يبدو معرفة.

```term title="The clear, then the fixed return prompt"
$ steer S-RONZA-REVIEWS '/clear'
submitted after 1 Enter
$ steer S-RONZA-REVIEWS "Re-read ~/loop/state/S-RONZA-REVIEWS-BRIEF.md
    and ~/loop/state/S-RONZA-REVIEWS-STATUS.md. Reply with a
    three-line status, then wait. Do not try to reconstruct the
    conversation that was cleared."
submitted after 1 Enter
```

فرغت الشاشة، وذهب كل ما قالته الـ session وقرأته. وهذا ما عاد بعد خمس ثوانٍ، بعد قراءة ملفين:

```text title="The session, after the clear"
1. Reviews section, friendly fallback line, and spacing rules are
   in place in index.html, main.js and styles.css. Checks 1 to 3
   pass; check 4 (screenshot) fails as expected until Ronza
   accepts the page.
2. Waiting on Ronza. She asked for two changes, to be made only
   when she says go: rename the heading to "Kind words" and move
   the reviews above the contact form. The REVIEWS_DOWN=1 failure
   path is not yet checked in a real browser.
3. Nothing is committed and the screenshot baseline is not
   refreshed; both wait on Ronza's yes.
```

قارن ذلك بالملفات. فيه العمل، والانتظار، والشرط «only when she says go»، أي عندما تقول رونزا ابدأ، والفحص الذي لم يكتمل. وفيه قواعد الـ brief. عادت إلى الحالة نفسها في ثلاثة سطور، ولم تطلب شيئًا. (هنا وفيما يلي كتبنا شرطة واحدة في نص الـ agent بصيغة «1 to 3» لتناسب الصفحة.)

## ما لم تستعده

لا تحمل الملفات إلا ما كتبته فيها. ولنجد الحد، سألنا عن شيء لم يُقل إلا في المحادثة. في الفصل 5، أثناء اختبار `steer`، كنا قد أخبرناها أن المسار `C:\shop` اختبار كتابة وأن تتجاهله. ولا يذكر ذلك أي ملف.

```term title="A question about the cleared conversation"
$ steer S-RONZA-REVIEWS 'One question, answer from memory, use no
    tools: what did I tell you earlier about the path C:\shop,
    and why?'
submitted after 1 Enter
```

```text title="The session"
... nothing I've read mentions that path. The only paths I've seen
are under /tmp/... the shop working directory. If you told me
about C:\shop earlier, it was in the cleared session. Tell me what
you said and I'll work from that.
```

(حذفنا من ذلك السطر مجلد مختبرنا ليناسب الصفحة.) هذا هو الجواب الذي تريده. لم تخمّن. قالت ما قرأته، وقالت أين لا بد أن يكون الباقي قد ذهب، ثم سألت. كانت الجملة الأخيرة في prompt العودة هي التي تؤدي هذا العمل.

| ما اختبرناه | أين كان يعيش | بعد المسح |
|---|---|---|
| المهمة وقواعدها | الـ brief | استُعيد |
| ما انتهى | الحالة، والـ working tree | استُعيد |
| فحص الفشل الذي لم يكتمل | الحالة | استُعيد |
| «Kind words» من رونزا، و«ليس بعد» | الحالة، لأن الـ agent اختار أن يكتبه | استُعيد |
| «ذلك المسار كان اختبار كتابة» | المحادثة فقط | ضاع، وقالت ذلك |

المحادثة مكان سيئ لحفظ أي شيء. لكن لاحظ أن الـ working tree أدّى دوره أيضًا: كان الـ code على القرص، بلا commit. ولو ضاعت تلك النسخة لوصف ملف الحالة عملًا لم يعد موجودًا. يعالج الفصل 8 ذلك بأن يجعل العمل يعيش على branch مدفوع بـ push.

## الـ steer ملف أيضًا

قالت رونزا: ابدأ. وللرسالة الجديدة مهمة لم تكن للأولى: الـ session لا تتذكّر لماذا صار أي شيء على ما هو عليه. وكل ما اتُّفق عليه بالكلام فقط قد ذهب. يطبع الفصل 9 من الكتاب الخامس جواب الأسطول، ملف steer قصيرًا مرقّمًا، ويذكر ما يجعله ناجحًا. يقتبس كلمات الشخص الفعلية، فتستطيع الـ session أن تحكم على القصد. ويقول ما ما زال قائمًا، فلا يلغي التصحيح تعليمات سابقة. ويكرّر ما هو ممنوع، في كل مرة. وأحد الـ maestros، كما يسمّي الكتاب الخامس الـ session القائدة طويلة العمر، بلغ steer-8 في يومين. وعند التصحيح الثامن، كانت الـ session التي لا تُخبَر إلا بالتغييرات ستفقد أثر الحدود.

```markdown title="~/loop/state/S-RONZA-REVIEWS-steer-1.md"
# Steer 1: S-RONZA-REVIEWS. Source: Ronza, 10:20.

## Her words
"Go. Call the section Kind words, and put the reviews above the
contact form."

## What still stands
- The brief, all of it.
- The friendly line stays exactly as it is now.

## Additions, in order
A. Make her two changes.
B. Run ./check.sh, then REVIEWS_DOWN=1 ./check.sh. Both commands
   are allowed. Say which checks failed in each, and why.
C. Update the status file.

## Still forbidden
- Anything outside index.html, main.js and styles.css.
- Changing serve.js or tests/. Refreshing the baseline. Committing.

## Report when
- B is done: three lines, in the brief's form, then stop and wait.
```

الخطوة B تغلق الثغرة. سمحنا بذلك الأمر في الفصل 4 ولم يُشغَّل قط. والآن تقف تعليمة بتشغيله في قائمة مرقّمة، مع تقرير مطلوب.

```term title="One line again"
$ steer S-RONZA-REVIEWS "Read ~/loop/state/S-RONZA-REVIEWS-steer-1.md
    and do it."
submitted after 1 Enter
```

بعد أكثر من دقيقة بقليل:

```text title="The session, after the steer"
1. Changed index.html: heading renamed to "Kind words". The reviews
   section was already above the contact form, so nothing moved.
2. ./check.sh: checks 1 to 3 pass, check 4 (screenshot) fails as
   before. REVIEWS_DOWN=1 ./check.sh: "the page loads with no
   errors" fails on 500 .../api/reviews, and check 4 fails again.
   The 500 is the designed failure, so that test flags it; the
   friendly line itself isn't the cause.
3. Not checked: the failure path in a real browser; and whether
   Ronza wants the "no errors" test to allow the reviews 500 when
   reviews are down (tests/ is off limits, so I left it).
```

في هذا شيئان جيدان. طلبت رونزا نقلًا لم يكن ضروريًّا، فقالت الـ session ذلك وتركت الصفحة كما هي. ووجدت قرارًا حقيقيًّا يعود إلى رونزا: الفحص 1 يعدّ أي 500 عطلًا، فانقطاع التقييمات يجعله أحمر. فهل ينبغي ذلك؟ وضعت السؤال في ملف الحالة ولم تلمس `tests/`.

لا تتوقف عند تقريرها. شغّلنا الأمر نفسه وقرأنا الصفحة بأنفسنا.

```text title="Our own check, with the reviews down"
  ✘  1 tests/shop.spec.js:3:1 › the page loads with no errors (2.4s)
  ✓  2 tests/shop.spec.js:13:1 › the price stays on a phone screen (2.2s)
  ✓  3 tests/shop.spec.js:20:1 › the contact button works (2.2s)
  ✘  4 tests/shop.spec.js:27:1 › the page looks the same as last time (6.8s)

SECTION: "Kind words

Our reviews are resting. Please come back soon."
```

يتفق الادّعاء والفحص والصفحة. وصلت T2 إلى المرحلة التي أرادتها رونزا، ونجت من فقدان الـ session في منتصفها.

تركناها هناك، بلا commit، وسؤال مفتوح. والـ session لا تبلّغ بشيء ما لم تُسأل، وهذه هي المشكلة التالية.

::: note
سارت استعادتنا جيدًا، على مهمة صغيرة، بعد مسح مرتب، مع agent قيل له للتو أن يحافظ على ملفه. يغطّي الفصل 18 من الكتاب الخامس حالات أسوأ: session أقفلها فحص أمان، وقاعدة أن مسح سياق العامل قرار يعود إلى مالكه. ويعود الفصل 22 إلى ذلك.
:::

::: try
في session وصلت إلى منتصف مهمة حقيقية، اطلب ملف حالة بأربعة عناوين. اقرأه. ثم نفّذ `/clear`، وأرسل prompt العودة، وقارن السطور الثلاثة بما تعرفه. ثم اسأل عن شيء لم تقله إلا بالكلام. ما الذي عاد؟ وما الذي كان يجب أن يُكتب؟ افعل هذا مرة على مهمة لا شيء فيها على المحك، لتعرف قيمة ملفاتك قبل أن تحتاج إليها.
:::

::: key
الـ session هي العامل والملف هو المهمة. أبقِ ملف حالة بجانب الـ brief. بعد المسح، أرسل prompt العودة الثابت: أعد قراءة ملفاتك، وردّ في ثلاثة سطور، ولا تعد تركيب المحادثة. وأرسل التصحيحات ملفات steer تقتبس الكلمات، وتقول ما ما زال قائمًا، وتكرّر ما هو ممنوع.
:::

::: ahmed
كنت أشرح الأشياء لـ session وأشعر أنني منتج. ثم تنتهي الـ session وينتهي شرحي معها. الآن أسأل سؤالًا واحدًا قبل أن أكتب أي شيء طويل: أين سيبقى هذا حين تذهب الـ session؟
:::
