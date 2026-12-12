%% number: no
%% track: ref
%% kicker: الحلقة كلها في صفحتين
# ورقة الأوامر

المسارات نسبةً إلى `~/loop`. والـ scripts في `bin/`.

## المحطات

```text
task -> agent -> review -> deploy -> lesson
  ^                                    |
  +------------------------------------+
```

## الـ scripts

| الـ script | الاستعمال | رموز الخروج | الفصل |
|---|---|---|---|
| `steer` | `steer <session> "<message>"`، يطبع `submitted after N Enter` | 0 أُرسل، 3 ما زال معلَّقًا، 1 لا توجد session بهذا الاسم | 5 |
| `report` | `report <kind> "<one line>"` | 0 دائمًا | 7 |
| `launch` | `launch <S-NAME> <brief-file>` | 0 بدأ، 1 رُفض | 8 |
| `review` | `review <branch>`، يكتب `qa/<sha>/review.md` | 0 موافقة، 1 طلب تغييرات، 2 تعذّرت المراجعة | 13 |
| `fixloop` | `fixloop <branch>` | 0 أخضر، 1 صُعِّد بعد جولتين | 14 |
| `qa-verdict` | `qa-verdict <sha>`، يطبع كلمة واحدة | 0 PASS أو SKIP، 1 FAIL، 2 ERROR | 16 |
| `qa-shots` | `qa-shots <branch>`، يكتب `qa/<sha>/` | مثل `qa-verdict` | 17 |
| `qa-post` | `qa-post <pr>`، ينشر الـ status والتعليق | 0 نُشر، 1 لم يُنشر | 18 |
| `qa-watch` | بلا معاملات، دورة واحدة | 0 | 19 |
| `deploy-poll` | بلا معاملات، دورة واحدة | 0 | 20 |
| `promote` | `promote <full commit id>` | 0 تم أو تشغيل تجريبي، 1 رُفض | 21 |
| `guard` | بلا معاملات، دورة واحدة | 0 | 22 |

## الـ scripts المساعدة

| المساعد | ما يفعله | الفصل |
|---|---|---|
| `fix-agent <check-log>` | تشغيل واحد محدود لـ agent، يستدعيه `fixloop` | 14 |
| `qa-routes <base> <head>` | يطبع الـ routes التي مسّها التغيير | 16 |
| `shoot.js <url> <dir> <route...>` | صورة واحدة وملف JSON واحد لكل route وعرض | 16 |
| `qa-one <branch>` | أول wrapper حول الحكم، وقد حلّ `qa-shots` محلّه | 16 |
| `qa-photo <commit> <dir> <route...>` | يخدم commit واحدًا ويصوّره | 17 |
| `qa-specs <sha> <out-file>` | يشغّل `check.sh` على commit، ويحتفظ برمز خروجه | 17 |
| `deploy-step <sha>` | يبدأ release، ويوقف القديم بالـ PID الخاص به | 20 |

## الملفات

| المسار | ما فيه |
|---|---|
| `shop/` | الـ repository، الـ branch `main` |
| `shop/CLAUDE.md` | القاعدة الدائمة، تقرؤها كل session |
| `remote/shop.git` | الـ bare repository الذي يقوم مقام GitHub |
| `work/<TASK>/` | نسخة من الـ code لكل مهمة |
| `state/S-*-BRIEF.md` | ما وُلدت به session المهمة |
| `state/S-*-STATUS.md` | ما تمّ، وما يجري، وما تعطّل |
| `state/M-RONZA-MISSION.md`، `M-RONZA-STATUS.md` | مهمة الـ session القائدة وحالتها |
| `state/*-CONTRACT.md` | ما يبني عليه النصفان معًا |
| `state/NEEDS-ME.md` | القرارات التي تنتظر إنسانًا |
| `state/ARMED` | commit id واحد، لاستعمال واحد |
| `memory/` | `MEMORY.md` وملف لكل حقيقة |
| `logs/lane.log` | الـ bus |
| `qa/routing.json` | الملفات المتغيّرة وما يقابلها من routes |
| `qa/<sha>/` | اللقطات والحكم والمراجعة لـ commit واحد |
| `qa/seen/` | أي الـ commits جرّبها `qa-watch`، وكم مرة |
| `releases/<sha>/` | مجلد لكل commit نُشر |
| `RULES.md` | الدروس |

## الأنواع الستة

| النوع | قله حين |
|---|---|
| `plan` | تقرّر ما سيحدث تاليًا |
| `assign` | يذهب عمل إلى session |
| `result` | يكتمل شيء، ومعه الدليل |
| `error` | ينكسر شيء |
| `deploy` | يصل commit إلى نسخة تعمل |
| `note` | أي شيء آخر يستحق سطرًا |

## الأحكام الأربعة

| الكلمة | المعنى | رمز الخروج |
|---|---|---|
| PASS | رأيناه وهو أخضر: أُخذت كل اللقطات المتوقَّعة، ونجحت الـ specs | 0 |
| SKIP | لا شيء يُنظر إليه: لم تُمسّ واجهة المستخدم | 0 |
| FAIL | شيء خطأ: لقطة ناقصة، أو spec فشل | 1 |
| ERROR | انكسر الاختبار نفسه. وهذا لا يقول شيئًا عن التغيير. | 2 |

## ما يُنشر وحده

يُنشر التغيير إلى الـ staging حين يكون مراجَعًا وأخضر ومتحقَّقًا منه. وتبقى هذه عند إنسان: إتلاف بيانات الزبائن، والـ DNS، والمال، والـ production، وقبول خطر أمني.

## الـ brief

```markdown title="state/S-<NAME>-BRIEF.md"
# Brief: S-<NAME>
## What Ronza wants (her words)
## What is known
## Standing rules
## What I want back
```

## القرار

```markdown title="one entry in state/NEEDS-ME.md"
### D-<number> | <one-line title>
Cost of delay: <what waiting costs>
Awaiting: <session>
Ask: <one sentence, in her words>
- A: <option> (recommended): <consequence>
- B: <option>: <consequence>
- C: keep it as it is: nothing changes, recorded as a decision
Evidence: <files, commits>
Reply: D-<number> A
```

## القاعدة

```markdown title="one entry in RULES.md"
## <date>: <what happened, in a line>
Words: "<what was said>" (<who>)
Failure: <what went wrong, with names>
Rule: <what to do from now on>
Why: <the reason>
```

## أين يذهب الدرس

| هو | ضعه في |
|---|---|
| شيء يستطيع script أن يرفضه | الـ script، والتاريخ والسبب فوقه |
| حقيقة أو تفضيل | `memory/` |
| سلوك دائم | `RULES.md` أو `CLAUDE.md` |
| طريقة لأداء مهمة | skill |
| خبر لـ session عاملة | `steer` |

## الـ sessions يدويًّا

| الأمر | ماذا يفعل |
|---|---|
| `tmux new-session -d -s S-RONZA-X` | يبدأ session لها اسم، في الخلفية |
| `tmux send-keys -t =S-RONZA-X: -l "text"` | يكتب النص حرفيًا في تلك الـ session بالضبط |
| `tmux send-keys -t =S-RONZA-X: Enter` | يضغط Enter، مفتاحًا مستقلًا |
| `tmux capture-pane -p -t =S-RONZA-X:` | يقرأ الشاشة |
| `tmux capture-pane -e -p -t =S-RONZA-X: \| cat -v` | يقرأ الشاشة ورموزها الخفية |
| `tail -n 20 logs/lane.log` | يقرأ الـ lane |

## لا توقف إلا ما شغّلته

```term title="By number, never by name"
$ node serve.js > server.log 2>&1 &
$ SERVER=$!
$ kill "$SERVER"
$ tmux display-message -p -t =S-RONZA-X: '#{pane_pid}'
$ kill -HUP <that number>
```

احتفظ بالرقم حين تشغّل شيئًا، وتأكّد أنه الـ process الذي تظنه. لا `pkill`، ولا `killall`، ولا `tmux kill-session` على جهاز تشاركه مع غيرك.

## خمس جمل

- «أُرسل» لا تعني «استُلم».
- العلامة الخضراء ادّعاء.
- الأخضر ليس مراجعة.
- لا صورة، لا حكم.
- لا تثق أبدًا برمز الخروج: اسأل النسخة التي تعمل ما هي.
