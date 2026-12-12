%% track: devops
%% kicker: The evidence goes where the decision is
# Posting it on the pull request

The pictures from Chapter 17 sat in a folder on Adam's server. To see them, Ronza sent a message, Adam copied two files, and he sent them back. It took him four minutes, on a good day.

"Why are they over there?" Ronza asked. "The pull request is where I say yes."

She was right. Evidence in a folder nobody opens is the three lost days from Book 3 all over again. A decision is made on one page, so everything needed to make it has to arrive on that page, without anyone carrying it.

This chapter builds that delivery. It is also the chapter with the largest hole in this draft, so here is the hole first.

::: warn Not run for this draft
Nothing in this chapter touched GitHub. We had no practice repository, so no real pull request exists, no status was posted, and no comment was written. Everything from `gh` below comes from GitHub's official documentation. Every output below comes from a stand-in. This book's subtitle promises a QA agent that posts before-and-after screenshots on your pull request. That promise is **not yet proven**, and this chapter must end on a real page before the book is finished.
:::

## Two things a page can carry

A pull request page has two places for a machine to speak.

The **checks section** is one line per check, with a tick or a cross. It is short, and branch protection can require it (Book 2 Chapter 11). Those lines can be commit statuses, a plain API. Book 2 Chapter 17 introduced them.

The **conversation** is where comments go. It holds text and pictures, and it is where Ronza looks.

We want both: a status for the machine and the merge button, a comment for the person.

Book 5 has a story about why that first one is worth knowing well (Chapter 14). On 4 October 2026 GitHub locked Actions on Ahmed's account over a failed payment, and every run died at the start. Commit statuses are separate from Actions and were not locked, so in about fifteen hours the fleet had its own CI reporting through them. The tool's opening comment puts it in a sentence: "Commit statuses are a plain API and the boxes are ours". Whether that lock still held after 5 October is not known to Book 5 or to this book.

From the same chapter we take the naming. `fleet-ci` posts one status per job, as `fleet-ci / <job>`, plus one roll-up named `fleet-ci`. Ours are `qa / <route>` and `qa`.

We also take the warning. Book 5 quotes it from the earlier book: "A green tick is a claim and not evidence." A status is a word that anyone with push access can set. Ours means something only because of what stands behind it, so the comment has to carry the pictures. Book 5 lists three refusals that keep a home-made CI honest: skip only what is safe to skip, give tests no secrets, fail loudly on what you do not understand. Keep the spirit here: if `qa-post` cannot post, it says so with an exit code. It never pretends.

## What the docs say

From GitHub's REST reference, a status is one call:

```text title="From docs.github.com, REST API, commit statuses"
POST /repos/{owner}/{repo}/statuses/{sha}

state        required: error, failure, pending or success
target_url   the link behind the status
description  a short description
context      the label; the default is "default"
```

The same page says users with push access can create statuses, and sets a limit of 1,000 per commit and context. The `repo:status` scope grants access to statuses without granting access to code, which is the narrow identity Book 2 Chapter 18 asks for.

Our four verdicts map onto those states one to one, and the map carries the rule from Chapter 16. PASS and SKIP are `success`, FAIL is `failure`, and ERROR is `error`, which GitHub keeps as a separate state. A box problem is not red.

## The open question: where do the pictures live?

Comments are text. When this book was outlined, we believed `gh pr comment` could carry only text. So a picture needs a home that a comment can link to, and we looked at what the documentation offers today.

| Way | What the docs say | On this box |
|---|---|---|
| `gh pr comment --attach` | The online `gh` manual lists it: "Attach an image or video file", up to 50 files per command | Not in the `gh` on this box, version 2.96.0. Its `--help` has no such flag |
| Drag a file into the comment box | "Only people with access to the repository can view the uploaded files" | A person's hands, so no use to a script |
| A branch in the same repository, linked from the comment | GitHub's Markdown guide gives the form `../blob/main/path/image.png?raw=true` for issues, pull requests and comments | What `qa-post` does. Not tested on a private repository |

So we built on the third way, because the installed tool can do it. The first way is listed in the online manual, and the `gh` on this box, version 2.96.0, does not have it, so we have never run it. Check with `gh pr comment --help` on your own box. Do not take the table's word for it: the two sources disagreed on the day we wrote it, and that is the kind of thing a real run settles.

What we could not settle is the part that matters most: whether those images really display on a private repository, for Ronza, logged in on her phone. This book makes no promise about that. The Markdown guide warns about private images only for links between repositories, where they work "only if the viewer has at least read access". It says nothing we can lean on for our case. It needs one real pull request.

## The script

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

The order matters. Statuses first, because they are small and they are what a merge rule reads. Pictures next, and the comment last, so a comment never links to pictures that failed to arrive. `--edit-last --create-if-none` keeps one comment per pull request, which the next chapter needs: without it, a commit tested three times would post three comments.

The quiet cases come from Book 5 as well. The scheduled reviewer stays quiet when nothing is notable (Chapter 12), because a voice that always speaks gets ignored.

## What ran, and what stood in

`GH=${GH:-gh}` exists for one reason in this draft. We set `GH` to `fake-gh`, an eleven-line stand-in of ours. It answers `pr view` from the bare repository and writes the status and comment calls to files. It proves our script makes the right calls in the right order. It proves nothing about GitHub. The push of the `qa-evidence` branch is real, to the bare repository.

A branch named `pr/12` stands for pull request 12 in the lab.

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

For the blank page from Chapter 16, the failures carry their reason:

```text title="The same calls for the blank page"
-f state=failure -f context=qa / contact -f description=contact-laptop:
did not render
-f state=failure -f context=qa / home -f description=home-laptop:
did not render
-f state=failure -f context=qa -f description=FAIL for ae821a01
```

And this is the comment body it wrote, with the 40-character commit shortened to `<sha>`:

```text title="qa/<sha>/comment.md, shortened"
**QA PASS** on `460c6e9a`, compared with `c740c555`

| Route and width | Before | After |
|---|---|---|
| home, phone |
  ![before](../blob/qa-evidence/<sha>/before/home-phone.png?raw=true) |
  ![after](../blob/qa-evidence/<sha>/after/home-phone.png?raw=true) |
```

We also made the status call fail on purpose, as a network error would.

```term title="When posting fails"
$ FAKE_GH_FAIL=1 GH=fake-gh qa-post 12
!! HTTP 503
$ echo $?
1
```

That is the contract: 0 posted, 1 not posted, and the caller finds out.

## What has to happen before print

Here are the steps, for whoever holds the practice repository. Each one needs a yes first, and none of them has been run.

```flow dir=v caption="To finish this chapter"
Create | One private practice repository, and a real pull request on it.
Run | `qa-post` with the real `gh`, once.
Look | Open the page logged in as a reader who is not the author, on a phone. Do the images display?
Decide | If they do, keep the branch. If not, try `--attach` on a newer `gh`, or find the images another home.
Replace | Swap every stand-in output here for the real page.
```

A word on the `qa-evidence` branch, if it survives that test. It grows with every run, and pictures do not compress well. Our lab's bare repository reached 15 MB in a morning of small changes. Plan to prune it.

::: try
1. Read `gh pr comment --help` on your box. Is `--attach` there?
2. On a private repository of your own, post one comment with one image by each method and open it from another account.
3. Write your own `fake-gh`, then make `qa-post` fail at each step in turn. Does the exit code always tell the truth?
:::

::: key
A status is for the merge button and a comment is for the person, and the decision needs both on one page. `qa-post` maps the four verdicts onto GitHub's four states, keeps ERROR apart from failure, and stays quiet when nothing touched a page. In this draft it ran only against a stand-in: posting to real GitHub is unproven until a real pull request shows the pictures.
:::

::: ahmed
A payment failed and my whole delivery line stopped. Then I realised the checklist was mine, the machines were mine, and the only thing I had been renting was the stamp.
:::
