# The desktop app

The desktop app is a window over the same tools Claude Code and the shell use. It comes as an
installer (below) or runs from a checkout ([`app/README.md`](../app/README.md)). This page is what
each screen does. The look is in [`design/`](design/README.md).

The first time you open it on a computer with no profile, a short wizard sets *The other door* up
([First launch](#first-launch)). "Find new jobs" runs the whole search from the app (below). [Profile](#profile) edits every setting of your profile, and Settings holds your [connections](#settings) (Claude, Google Drive and your phone) and the data folder. The app opens on Matches. When something needs you (Claude, your Claude plan's window, your CV, new search terms that could not be made, Google Drive, something that keeps going wrong), a short line under the sidebar's menu says so and, except for the plan's window, which has nothing to fix, opens where it is fixed.
Preparing an application needs the `claude` command line and a Chromium headless shell, which prints the PDFs. The installed app
brings Chromium (and the Python it runs on) with it; the first screen of the wizard installs Claude and
signs you in when it is missing. From a checkout, `./door doctor` checks them all. Should Chromium be missing all
the same, Prepare and Revise say "The browser that prints your CVs is not installed yet." and change nothing;
`./door doctor --fix` installs it. Should Claude be missing, Prepare and Revise say "Claude is not installed yet." and change nothing; from a shell, `jobs prepare` adds the `./door doctor --fix` line.

<!-- toc -->
**Contents**

- [How it works](#how-it-works)
- [Installing the app](#installing-the-app)
  - [Opening it on macOS the first time](#opening-it-on-macos-the-first-time)
- [First launch](#first-launch)
- [Finding new jobs](#finding-new-jobs)
  - [Stop](#stop)
  - [A run started somewhere else](#a-run-started-somewhere-else)
  - [When the run is done](#when-the-run-is-done)
  - [In the sandbox](#in-the-sandbox)
- [Matches](#matches)
- [A posting](#a-posting)
- [Prepare](#prepare)
- [Ready to send](#ready-to-send)
- [Revise and Undo](#revise-and-undo)
- [Status](#status)
- [Add a job](#add-a-job)
- [Applications](#applications)
- [Notifications](#notifications)
- [Profile](#profile)
  - [Master CV](#master-cv)
  - [Style](#style)
  - [Your stories](#your-stories)
- [Settings](#settings)
- [Analytics](#analytics)
- [On your phone](#on-your-phone)
<!-- /toc -->

## How it works

1. **Set up once.** The wizard reads your CV and asks what work you want. Profile keeps it all, and
   you can change it any time ([First launch](#first-launch), [Profile](#profile)).
2. **Find new jobs.** The button at the foot of the sidebar searches the job boards and employers' own
   career pages, then scores every new ad against your profile. It takes
   minutes ([Finding new jobs](#finding-new-jobs)).
3. **Pick from Matches.** The best fits come first. Open one to read it, or drop it with "Not for me"
   ([Matches](#matches)).
4. **Prepare.** Claude writes a CV and a letter for that job from your Master CV and your stories. Read
   them, ask for changes, then save the PDFs and send them yourself ([Prepare](#prepare)).
5. **Record what happened.** Once you have sent it, mark it Applied. After each interview, record it
   with how it went. Applications shows where each one stands, and a mark tells you when one has been
   quiet too long ([Status](#status), [Applications](#applications)).

## Installing the app

The installer carries everything *The other door* needs except Claude: its own Python with the pipeline's packages,
the pipeline itself and a Chromium headless shell (which prints the CVs and letters). Nothing else has to be installed. On the
first launch the wizard offers to install the `claude` command line if it is missing (Anthropic's
own installer, into `~/.local/bin`, for you only and without a password; it keeps itself up to date)
and signs you in to your Claude plan.

- **macOS** (Apple silicon, 12 or later): open the `.dmg` and drag
  *The other door* into Applications. The first time you open it, macOS refuses: allow it once as in
  [Opening it on macOS the first time](#opening-it-on-macos-the-first-time). The `claude` installer
  needs macOS 13 or later; on 12, install Claude Code another way first.
- **Windows** (10 or 11): run the installer (`-Windows.exe` for Intel and AMD, `-Windows-arm64.exe` for ARM machines such as a Surface Pro 11); it installs for you only, without an admin prompt.
  SmartScreen may warn the first time: More info → Run anyway.
- **Linux** (x64): the AppImage (make it executable and run it; on Ubuntu 24.04 and later it needs FUSE 2
  first: `sudo apt install libfuse2t64`) or the `.deb` (`sudo apt install ./the-other-door-….deb`).

**Updating**: an installed app looks for a newer published version when it starts and once a day while
it is open; there is nothing to press. Settings → Help shows the version you have. The Windows installer, the AppImage and a signed macOS build download it in the
background and install it when you quit; Settings shows "Downloading X", then a "Restart to update to X" button
that installs it at once. When the app installs an update itself, a running phone server is stopped first, and the phone needs setting up again with a new code. Your data stays where it is. A macOS build that is not signed, and the `.deb`, cannot
replace themselves (a phone server the older version left is stopped at the next start, and the phone needs a new code): Settings says "Version X is available" with a Download button that opens the release page, and
you install the download over this one. The check sends no information about you; offline, or when the release
cannot be reached, it shows nothing and writes one line to the problem log. The unsigned Windows installer may
show SmartScreen's warning again on an update. Only a published release counts, not a draft or a pre-release. A
checkout, staging and the sandbox never check, and then Settings' Help shows no version. The app and the pipeline inside it are always one version: an app that finds another says so
("Install the app again").

**Your data** (profile, jobs, applications, backups) lives in your user folder, never inside the
app: `~/Library/Application Support/The other door` on macOS, `%APPDATA%\The other door` on Windows, `~/.config/The other door`
on Linux (the same folder as the app's own settings). Settings → Your data shows it.
Uninstalling the app leaves it; delete that folder to remove your data too.

### Opening it on macOS the first time

The app is not yet signed by a registered Apple developer, so macOS will not open it the first time.
Allow it once:

1. Open *The other door* from Applications. macOS says it could not verify the app and does not open it.
   Click **Done**, not Move to Trash.
2. Open **System Settings → Privacy & Security** and scroll down to **Security**. Beside the line saying
   *The other door* was blocked, click **Open Anyway**.
3. Confirm with your password or Touch ID, then click **Open Anyway** once more.

From then on it opens like any other app. macOS may ask again after you install a new version.

On macOS 12 to 14 there is a shorter way: Control-click *The other door* in Applications, choose **Open**,
then **Open** again.

## First launch

With no `profile/config.json`, the app opens a wizard instead of Matches. It is the app's
version of `/onboard` in Claude Code and of `./door init` in a shell, and it follows the same
three rules: nothing is written before you press Save, your CV is never overwritten without
your say (the old one is kept as `cv.md.bak`), and Claude is installed only after your yes.

**Connect Claude** comes first, and only if Claude is missing or signed out: "Install Claude…" after
one yes, and "Sign in with Claude", which runs Claude's own sign-in: your browser opens on
claude.ai, you approve, and the wizard moves on by itself. If the page shows a code instead of
finishing by itself, click "The page showed a code?" and paste it. The login is the one the `claude`
command line uses, kept where it keeps it (the Keychain on macOS); the app never sees or stores your
password or token, and *The other door* never uses an API key. The sign-in gives up after five
minutes. On Windows it starts the `claude.exe` that `doctor --fix` installs; a `claude` installed
with npm (`claude.cmd`) cannot be started from the app, so sign in from a terminal there with
`claude auth login`. "Check again" re-reads the sign-in if you signed in some other way.

1. **Tell me about yourself.** Drop your CV and your LinkedIn PDF on the dashed box, or click it to choose them (PDF, DOCX,
   Markdown or text, up to 25 MB each), and type any public page, such as a personal site or GitHub, in the field below it.
   LinkedIn pages cannot be read: save your profile as a PDF (More, then Save to PDF) and add that
   file. Chromium,
   needed only to make the PDFs, installs quietly by itself (from a checkout; the installed app brings it). Setup needs a source: a CV, a LinkedIn PDF
   or a public page. The example CV (Jane Doe's) is never used:
   nothing is scored or prepared while it is still in place.
   If you already use *The other door* on another computer, "Bring my profile from Google Drive" (a line under
   the title, on a first set-up only) connects Drive, which opens your browser once, and brings your
   profile, jobs and history here. You land on Matches: there is no review and no first run, and
   "Find new jobs" starts one. If Drive holds nothing yet, or the sign-in is refused, the line says so and
   the steps go on as usual. The Claude plan folder (`claude_config_dir`) does not travel: this computer
   keeps its own.
2. **Reading your CV.** A few minutes on your Claude plan: Claude drafts the CV, reads your details,
   finds titles that fit and chooses search terms; on a first set-up it also writes one example story from your CV.
   The running step shows its time so far. It asks nothing: what it could not find
   (your name, email, city or titles) is left for the review. A failed draft offers "Try again" or going on
   without one. The draft is a scratch file, `profile/cv.draft.md`.
3. **Check your answers.** Everything on one page, editable in place, with the list of its parts on the right to jump to one. A note at the top names what
   could not be found in your sources, and Save waits until it is filled in; a city in a country not
   covered yet is named, and you choose a city or keep yours under Other, where only the worldwide
   boards are searched:
   the same parts, names and controls as [Profile](#profile), fewer of them:
   **About you** (name, email, city, hybrid, remote only or on site, a photo for your CV where your city's country may carry one, held until you save, the job-ad languages);
   **What to look for** (the role targets, the best titles found already picked, and your own to add, as pills you can remove; changing them
   chooses the search terms again, which are shown nowhere; and what matters to you, optional, a text box: the kind of employer and job you want and anything you rule out, in your own words; when in doubt, scoring still shows the job);
   **Master CV**, folded (the CV formatted, with a switch to its Markdown text; what the draft could not find is marked "to fill in", and a click on a marker selects that gap in the text; a PDF with no text, such as a scan, is read from pictures of its pages, and a file still with no text is named (with no other source, the draft stops and says so);
   the pages you used become the profile's enrich sources);
   **Stories** (on a first set-up: one story drafted from your CV, to show what a story is. Your CV lists
   what you did; a story tells what was behind it, and the tailor draws on your stories for every application.
   Fill in what the CV could not say, usually what you learned, or untick "Keep this story"; Save waits for one or the other.
   More stories go in Profile → [Stories](#your-stories));
   **Where to find employers** (LinkedIn, and profession.hu, HelloWork or Jobbsafari where they serve your city:
   each stays off unless you tick it, because their terms forbid automated access; see the
   [legal disclaimer](../LEGAL_DISCLAIMER.md), which opens from there; Settings → Where to find employers changes it later).
   "Save and start searching" writes the profile and the CV and opens [Finding jobs](#finding-new-jobs)
   on a first search of the boards. Without a CV of your own or Claude, it saves and opens Matches,
   and a line under the sidebar's menu says what is missing.

Companies and words to skip and "Match fit" are not asked: they keep their defaults, and
Profile changes them.

If you have no CV yet, a line under the sidebar's menu says so and opens Profile on the CV. (The example CV needs no line: a run refuses it and says why.)
While your CV is still the example one, "Draft it from your CV file or pages" in Profile's CV opens
the same screens with your answers filled in: your sources are read, with new titles to choose
from. Your answers stay, and Save starts no search.

`npm run dev:sandbox:empty` tries all of this on an empty folder, with a simulated first run; `npm run dev:staging` tries it
for real (real runs too) on a throwaway folder (see Environments in [`app/README.md`](../app/README.md)).

## Finding new jobs

"Find new jobs" (the button at the foot of the sidebar; in a window narrower than 900 px, where
the sidebar is a tab bar, a text button beside "Add a job…" on Matches) starts a run: the same five steps as `./door find`. The window shows them one under
the other. Hovering the button says when the last run ended ("Last run 2 h ago"); after two days with no run, or
before the first one, a warning sign beside it says so ("No run in 4 days").

1. **Search** reads the job boards for your country.
2. **Discover** finds employers on LinkedIn (slow: it is paced, so it can take minutes).
3. **Follow** finds the career pages of those employers.
4. **Collect** reads the career pages you follow.
5. **Match** scores every new ad against your CV.

A finished step has a check, what it found and how long it took; the running step has a ring
with its number, a line on what it is doing ("Reading Novo Nordisk · 23 of 57 employers"), a bar
when the total is known and, under it, the postings found per site; the steps to come say
what they will do. A step left out shows "Skipped".

While Search runs, the boards it reads are listed in small type under its bar: they are read at
the same time, each with a spinner until it answers, then a green check (or a red cross when it
failed), with the number of postings it has brought so far beside its name once there are any ("Jobindex · 14"),
and what a board at work is doing ("Jobindex · 40 · reading ads for 'data' (12 of 40)"): Jobindex reads
each on-topic ad's own page, so its count can stand still for half a minute while it works; the
bar counts the boards that answered ("3 of 8 boards"). A board resting after it
refused *The other door* is not listed. Discover lists its sources
(LinkedIn, profession.hu, …) the same way; they are read one after the other, and Discover
starts at once and works beside the other steps. While a source is read, Discover shows how many
of the run's requests it has made ("12 of 150 requests") with a bar, and beside the source what it
is doing: "searching", "reading job pages", or "waiting 3 s" in the pause it keeps between requests
(a longer one when the site asks it to slow down). A list goes away once everything in it is read.
A source serving your city that you never turned on is listed there too, with a warning mark:
"LinkedIn (not enabled, enable)"; "enable" opens Settings at Where to find employers, where it is switched on.

You can switch screens while it runs: the button then reads "Finding jobs…" and takes you
back (on the Finding jobs screen itself it is greyed out), and Matches says above its list which
step is running ("Finding new jobs: scoring and setting out the new ads (12 of 40)"). Quitting *The other door* stops the run.
Which discovery sources run is your choice in Profile, not something asked per run.

### Stop

"Stop", beside the title, ends the run at once and takes you back to the screen you started it from. Nothing is lost: the postings already read stay on disk and are
scored by the next run, which picks up where this one stopped. A stopped run writes no run
record, so the last run's time does not move. If your data is synced with Google
Drive, the push happens at the next run that finishes. A run that makes no sign of life for 15
minutes is stopped the same way.

### A run started somewhere else

A `./door find` in a terminal, or one Claude Code started, is shown in the same window,
read-only and without Stop ("A run started elsewhere is in progress (started 09:12)"), and
"Find new jobs" is off until it ends. It is also off while Prepare is writing an application,
and says so when you point at it.

### When the run is done

A card says how many new matches the run found ("2 new matches": the ads this run scored at or above your "Match fit" setting; a match an earlier run found is not counted again) and lists the best (click one to open its posting). It says nothing
about what did not work, because nothing there needs you: a site that could not be read is read
again on the next run, and a posting that could not be scored is scored then. Every site's outcome
and error is in the run record. "View matches" opens Matches on
"New only". Matches and the last run's time are refreshed.

When no match is new, the card says what the run did in one line ("917 jobs found, 40 close enough to
score, none scored 65% or better", then on its own line "Match fit: Balanced") and offers what you can do about it: "Show broader matches" opens Profile at What to look for, where "Match fit" is. When the
run skipped Discover, Follow or Collect, it adds that the next full run also reads employers' own career sites.

After the first run, if it found fewer than three new matches and every employer discovery source
serving your city is off, the card adds one line: *The other door* can also find employers on
LinkedIn (and the other discovery sources serving your city), at your own risk, with the
[legal disclaimer](../LEGAL_DISCLAIMER.md) and "Turn it on in Settings", which opens Settings at
Where to find employers. It is said only on that card, never again, and not on the phone.

### In the sandbox

`npm run dev:sandbox` plays a simulated run of about twenty seconds: nothing reaches the network or
your Claude plan. It finishes with two new made-up matches, one site that returned nothing and one
resting, so every part of the screen can be seen. Stop works as in a real run.

## Matches

The ranked list of postings that reached your "Match fit" setting, best first. A dot marks a
posting you have not opened yet; opening it makes it seen, and the dot goes. The "New only"
switch shows only the unopened ones. The header says how many are new, and shows a note for a
board that failed on the last run.

An empty list says why: "Nothing scored yet. Find new jobs to start." only when nothing has been
scored; "Nothing has scored 65% or better yet.", then on its own line "Match fit: Balanced" (with "Show broader matches", which opens Profile at "Match fit") when ads were scored but none cleared it; "Nothing new since your last review." only after a review,
on "New only".

Until the first posting has reached that setting, that empty list also shows the three best ads below it as ordinary rows
marked "Weak match" (open, prepare or discard them like any other), under one line: "3 weak matches found." with
"Show broader matches" right after it and, when a discovery source serving your city is off, that the app can also find employers on LinkedIn and the other discovery sources, at your own
risk, with the legal disclaimer and "Turn it on in Settings" (opens Where to find employers); with every source on, the line is only the count and "Show broader matches". On the phone the line is plain text. Once any
posting has reached your "Match fit" setting, they are never shown again.

Choosing a row opens the posting on the whole page, as a card does in Applications, with a
"← Matches" link back (or Esc). Above the posting, "2 of 14" and ‹ › step to the previous and
next match without going back (or the k and j keys). Back in the list, it is where you left it,
and the row you last opened is marked.

In a window narrower than 900 px the sidebar becomes a tab bar and steps aside while a posting
is open. Ready to send is one more pushed screen ("← Posting", or "← Applications" from a Prepared card) that shows one document at a
time behind a switch ("CV · 2 pages", "Letter · 310 words"), with Save and I've applied in a
bar at the bottom.

## A posting

Choosing a row shows the posting: title (and its English translation), company and place,
the score (the reason for it behind the info icon beside it: hover or focus it), the skills that fit and the gaps, the ad's language and
what it asks of you, the salary to expect once the job is prepared (below), and the ad itself, with its headings and lists set out once the job has reached your "Match fit" setting or you are applying for it (a plain text flow until then, and whenever Claude could not set it out; the next run tries again). When part of an ad was hidden from readers or written for an AI, a line with the warning mark under the score says so and that it was left out of the score, and "See what was found" shows the text; a link that names one site and opens another has its own line. The buttons:

- **Prepare application** (the one dark button while nothing is prepared and the job is not
  yet applied) tailors a CV and a cover letter for this posting (below).
- **See the application** (the dark button once something is prepared) shows them. For a job
  you have already applied to, it is the only prepare button left.
- **Prepare again…** (a text button, next to it, only before you apply) tailors them anew; it asks
  first, because it replaces the CV and letter and any revisions.
- **Apply** opens the employer's application page when the board's ad links to one (most LinkedIn and some Jobindex ads); otherwise **Open in browser** opens the ad where it was found.
- **Status…** changes where the job stands (below).
- **Not for me…** is the quick way to drop a job: it asks why, the job leaves the list, and the next match opens in its place. Once an application is prepared it is under **Status…** instead.

## Prepare

**Prepare application** takes a few minutes: Claude tailors the CV and writes the letter, and
*The other door* builds the PDFs. The pane shows the latest step, how long it has run, and "You can
leave this open; it takes a few minutes." Its other buttons wait. You may look at other
jobs meanwhile; coming back shows it is still preparing.

The CV and letter are written in the language the ad is written in (English when it cannot be told), whatever language your CV is in: what is kept from it is translated, headings, the letter's date and sign-off included. A link whose address your CV does not write is printed as plain text, never as a link.

- Only one run goes at a time. If a search or another prepare is on, it says "Another run is
  in progress. Try again when it finishes." and the pane looks for the result by itself.
- A job that is already prepared is not redone: the app just opens it.
- If preparing fails, the pane shows what *The other door* said, and nothing changes.
- Closing the app stops a prepare; the next one starts that job over.

When it is done the app shows the result (below), and the job moves to Applications as
Prepared.

Preparing also estimates the salary to expect, by itself: there is nothing to press. The posting and
Ready to send then show a **Salary** line ("55,000–70,000 DKK a month, gross"), the pages it was
read from as links under it (each named by its site, once, the page's title on hover), the ad's own figure when it states one, and, behind the info icon, where
your experience puts you and why. It is an estimate from public pages, not advice. It is one quick web
search on your Claude plan, done once per job and again only when the saved one is more than 90 days
old at the next prepare; it is skipped while the plan is close to its limit. When the search finds no
page to cite, there is no Salary line.

## Ready to send

The prepared application, one document at a time: a switch ("CV · 2 pages", "Letter · 310
words") picks the CV or the letter, shown large enough to read. It opens on the CV, or on the letter when the first thing it warns about is in the letter.
Its pages scroll in their own column, so the second page of the CV is one scroll away and the
column on the right stays in view; the wider the window, the larger the page. On a phone the
column comes under the pages.

- Under the title, the **Salary** line, when preparing found one (above).
- Under that, a line marked with the warning triangle names the numbers, employers, skills,
  certifications or degrees of the CV and letter that your `cv.md` and story bank do not back
  ("Not in your CV: 87%, Nordwind. Check them before you send it."). A claim the tailor kept as true shows its reason in brackets after the name. Revise can take them out (on the computer).
- A second marked line says "Some text runs off the page in your CV. Ask for a shorter version." (with
  "Switch to the CV" while the letter is shown) when words of the CV never reached its PDF (Chromium cuts what runs past the
  page); on materials that cannot be revised, and on the phone, it says "Prepare it again to fix it." Prepare already
  asked the tailor once to trim the CV before it shows this.
- A CV is meant to be within its page limit, as your profile stands now (the job country's convention, usually 2), a letter 1 page and 250 to 350 words. When one is over,
  a note under the page says so in words ("(limit is 2)", "(aim for 250–350)").
- **Save CV…** or **Save letter…** under the page saves the document shown, named for you
  ("Jane Doe - CV.pdf", "Jane Doe - Cover letter.pdf": what an employer sees when you upload
  it). On the computer a save dialog opens in your Downloads folder; on the phone the browser
  saves it.
- **I've applied** records the job as applied in one click and takes you back to the list; it
  moves to Applied on the Applications board, where its status can be changed later.

The link at the top returns to where you came from: the posting ("← Posting"), or the board ("← Applications").

Once you have applied, the posting's button reads **See what you sent** and the screen is
**What you sent**: the CV and letter exactly as they were when you first marked the job applied
(the copy kept in `jobs/output/<job>/sent/`; for a job sent before that copy was kept, the files as
they are now), read only, with no Revise and no I've applied; the page takes the whole
width. Save saves that copy.

## Revise and Undo

Beside the pages, **Anything to change?** takes an instruction in your own words, for the
document the switch shows (the CV first). **Revise** sends it to Claude,
which takes up to a few minutes; the pages dim and the buttons wait. Then the pages are
rebuilt and shown, and a line says so. Revise also brings the document's layout up to your current template, so earlier materials pick up a template change on their next Revise.

- **Undo last change** puts back the version before the last revision. It goes one step back
  only. With nothing to undo it says "Nothing to undo."
- If the change was made but the PDF could not be rebuilt, the pages still show the previous
  version and a line says so; **Undo last change** puts the old text back.
- If Revise fails, it shows what went wrong and the pages stay as they were.

Change a prepared document only this way. Editing its files by hand leaves the PDF and the
pages out of date.

## Status

**Status…** asks what happened, with the eight states in words: Not yet applied, Prepared, Applied,
Had an interview, Ghosted, Rejected, Offer and Not for me. The current one is chosen.

- **Had an interview** asks which kind, one per round: Screening (a pre-screening or recruiter
  call), First impression (the first non-technical interview), Assessment (a personality or
  cognitive test) or Technical (a technical interview, case or take-home). Save waits for
  your choice. Record each round once it has taken place, not before; Rejected or Ghosted ends the last one.
- **Notes** are optional, and say why or how it went; for an interview the box asks "How did it go?". For Not for me a reason is required.

After saving, a line says what happened ("Applied: ... It is in Applications now.") and any
warning from *The other door*, for example that the ad is only a snippet, above the list, which
refreshes. After Not for me the next match opens instead, with the line above it. A job set back
to Not yet applied stays in Matches.

## Add a job

**Add a job…** (in Matches) brings in a posting you found yourself.

- **Link**: paste the address. *The other door* reads the page and finds the title and company. When
  it cannot (a page behind a sign-in, one built only with JavaScript, or one that names no title and
  company), the dialog turns to Paste text and says why; the link is kept with the ad.
- **Paste text**: the ad's text alone. *The other door* reads its title, company and location the same way; only when
  the title or company cannot be found in the ad does the dialog ask for that one, by name.

The ad is scored on the spot, which takes a little while (a spinner says so; **Cancel** leaves). The result shows its score and the
reason; **Open** shows the posting even if it scored below your minimum. Without a profile
yet, it says "Not scored yet. It is scored on the next run." (**Why?** unfolds the reason).
Importing an ad you already imported asks first: "Import again anyway" replaces it.

## Applications

A board of five columns, Prepared, Applied, Interviewing, Offer and Closed, each headed by
its count, the most recently changed job first. A card is the job's title and company and one
line: when it last moved, its interview rounds as dots (ink for a round passed, a blue ring for
the one now) with the round's name, or how it ended. Closed holds the applications that ended,
rejected, ghosted or withdrawn after you prepared or sent them (a match you dismissed with
"Not for me" is not one). A card quiet for too long has a warning sign beside its title, its words on hover: a prepared job not
sent in 14 days ("Not sent in 14 days"), an application with no answer in 45 days ("No answer in 45 days"), an
interview round with no news in 21 days; open it and choose Ghosted under Status to record one that went quiet. The line under the title counts
the jobs in play and in interviews. Clicking a card opens its posting across the whole window,
where you change its status; "← Applications" goes back. A card in Prepared opens Ready to send
instead, with "See the posting" under the title for its status and Prepare again.
When nothing is in play, the screen says so. On a narrow window
the board scrolls sideways in its own box.

## Notifications

When a long job finishes while *The other door* is not the window in front, your system shows a
notification, and clicking it brings *The other door* forward on the screen with the result. Nothing is
shown while the window is in front (the screen already says it), and not for quick actions
like changing a status, for a run you stopped yourself, or for "a run is in progress".

| Title | When | A click opens |
|---|---|---|
| New jobs found | a search finished with new matches ("3 new matches") | Matches, New only |
| No new matches | a search finished with none | the run summary |
| The search stopped | *The other door* heard nothing for 15 minutes | the run screen |
| The search didn't finish | the search failed (the first line of the reason) | the run screen |
| A run finished | a run started from a terminal or Claude Code ended while the app was open | Matches, New only |
| Application ready | Prepare finished | that job's Ready to send |
| Preparing didn't finish | Prepare failed | that job's posting |
| Revision done | a Revise finished | Ready to send, on the CV or the letter you changed |
| The PDF could not be rebuilt | a Revise left a document that did not compile | Ready to send ("Undo last change" puts it back) |
| Ad imported | an ad imported by link was read and scored (a pasted ad is quick and is not announced) | that posting |

Notifications are always on for now; the Settings screen will get a switch. In development
on macOS they are shown as coming from "Electron" until the app has its own name.

## Profile

Who you are and the jobs you want (how the app works is in [Settings](#settings)). One page: the settings below,
then your [Master CV](#master-cv), the [Style](#style) of your tailored CVs and letters, and your [Stories](#your-stories). The list on the right names its sections, the one you
are reading marked; a click jumps to it (a window narrower than 900 px leaves the list out). Nothing here has a Save
button: a setting you type is saved a second after you stop and when you leave the field, a choice at once, and what is
still waiting when you leave Profile or close the app; your CV and your stories save themselves too.

The everyday settings of `profile/config.json` ([Configuration](configuration.md)), in sections:
About you (name, email, city, whether you need a visa or work permit there, where you would work, the languages of the job ads), What to
look for (role targets, what matters to you, as free text that applies from the next run, Match fit: Broad,
Balanced or Strong), and What to skip (companies and words).
The settings for tuning a run (how many sites at once, the limits, how old an ad may be, when to stop following
a quiet employer, asking Claude where a careers page is, the Claude config folder for people with two plans, the prescreen, the
models) and the template paths are
left to `profile/config.json`; the form keeps any you set there and never sends them. The employers
*The other door* follows are its own business: it finds and follows them, and an employer you never want to
hear from goes under Companies to skip.

What the job boards are searched for follows your role targets, and is not on screen: when you leave Profile after
changing your role targets or the languages of the ads, Claude proposes the search keywords and the words a job title
must contain again from those, in each ad language, in the background, and they are saved (if that call fails, the
terms you had stay and a line under the sidebar's menu, "Search not updated to your role targets",
opens What to look for; leaving Profile tries again; the line also shows on the next start if the window was closed before Claude answered). They aim wide: a term that is off brings in some ads that score low, nothing worse. Claude Code ("expand my search
keywords") and `profile/config.json` can still change them by hand. Each setting is checked on its own before it is
written: a value *The other door* refuses is explained in a sentence under its field, stays in the field and is not
written, and your other settings are saved as usual.

**Photo** (in About you): where CVs in your city's country may carry one (Denmark, France, Hungary and Sweden:
optional), "Choose a photo…" opens the file dialog (a JPEG or PNG), and the picture is saved at once:
it is checked, stripped of its camera and location data and scaled to CV size, and the preview shows what is kept.
A picture it refuses is explained under the field. "Remove" deletes it. The same question is on the setup
review, held until you save. A photo is only put on the CVs for jobs in a country that allows one; the cover letter
never has one. It is not on the phone.

### Master CV

Everything about your work, in one place (the ⓘ beside the heading says so too). It is never sent as it is: each
application gets its own CV, tailored from this one, so put in more than one CV would hold.

Under the heading are what your Master CV is read from, your CV file and each page as a chip (a page's × forgets it),
and under them **Replace CV file…** (**Add a CV file…** when there is none), **Add a page** and **Check again**. A source only
ever adds: a new CV file, like a page, is read in one Claude call on your plan (a minute or two), and what it has that
your Master CV does not is proposed, all ticked; what you keep is added, tinted blue, and nothing is taken out or
rewritten (what changed, such as an end date, you change yourself in the text). With no Master CV yet, a CV file is
drafted into it whole. A new CV file is your CV file from then on.

Under them `profile/cv.md` as it reads, the **Preview** switch on its right on, with each gap (`TODO`) a blue "to fill
in" pill: a click on one shows the text in an editor ("Written in Markdown" beside it), with that gap selected, as Preview off does;
an empty CV opens in the editor. There is no Save: what you type is saved a second after you stop, when you leave
the editor and when you close the app ("Saving…", then "Saved", beside Preview). The first save after you open Profile keeps the CV as it was as `cv.md.bak` (adding from a source keeps the
CV as it was just before the addition instead), so that is one step back; ⌘Z (Ctrl+Z) undoes typing. An empty CV is never saved. With no CV yet, a line above says so
and offers "Draft it from your CV file or pages", the wizard's screens. A `cv.md` that cannot be read as text
(another encoding, a Word file renamed) is said above an empty editor; what you write there replaces it, the file
kept as `cv.md.bak`.

- **Add a page…** (the `/expand` skill as a button): a dialog asks for one page (your portfolio, GitHub,
  a publication list, a course page) and "Read it". One Claude call on your plan (a few minutes)
  proposes what the page shows and your CV does not, grouped by the section each would go into.
  Untick what should not go in and "Add … to my Master CV": they go under their sections, and the old CV
  is kept as `cv.md.bak`. The page is remembered among your pages.
- **Check again** reads all your pages for what is new on them since, each proposal naming its page.
  What the CV already says, even worded or punctuated a little differently, is not proposed again,
  so checking twice adds nothing twice.

What you typed is saved before either reads, since they rewrite the CV. What was added is tinted in the editor and
the preview, brought into view, until you next type.

### Style

How your tailored CVs and cover letters look: an accent colour and a pair of fonts. Left is a sample of your CV's first
page (your own CV, or the example one until you have yours) in the choice, fading at its foot; right are the pickers.
**Colour** is a row of nine tiles: blue (the default, the app's own blue), no colour (ink headings and a hairline rule) and navy, teal, forest, burgundy, plum, slate and
rust, which colour the section headings and the rule under your name; entry titles stay ink. **Fonts** is four blocks
showing a heading letter and a text letter: The other door (the default), Editorial, Friendly and Plain. The arrow keys
move within a group. A choice is saved at once (nothing to Save) and the sample is printed again, a second or two; your tailored CVs and cover letters are printed with it from the next one you prepare or revise. The choice is `cv_accent` and `cv_fonts` in
`profile/config.json` ([Configuration](configuration.md)). Style is not on the phone and not part of set-up.

### Your stories

The story bank the tailor draws on when it prepares an application (`profile/story_bank.md`): each story is CARL: the context (what happened and what was asked), what you did (action), what came of it (result) and what you learned. Every story is shown whole: its title, then its four parts, each name beside its text, with **Edit**, which opens it in a dialog and changes it in place (renaming it too), and **Remove**, which asks first.

- **Write a story…**: in a dialog, describe something you did in your own words and "Draft it". One Claude call (a minute or two) turns what you wrote into a story, read beside your CV, and the same dialog shows it in its four parts, to check like a story you edit: where your text and the CV differ it keeps your text and says what differs; a part it could not fill is left empty and marked, and you fill it before **Save**, which adds it and goes back to your stories. One text is one story: your CV only fills in facts, it never adds stories of its own.

Stories are not on the phone.

## Settings

How *The other door* works for you (who you are and what you want is in [Profile](#profile)). One column of
sections: **Connections**, **Where to find employers**, **Your data**, **Appearance** and, last, **Help**: the version you have (installed builds), the **User guide** (this page,
opened in your browser), the documents (the legal disclaimer) and **Save logs…** to report a problem. A page this short has no list of its parts.
Opening it checks Claude's sign-in again; nothing else runs until you click.

**Connections** lists what *The other door* is connected to, each with its state in words (a ✓ when it is
fine, an empty ring when not) and what you can do about it.

- **Claude** (required): *The other door* scores jobs and writes applications with your Claude Pro or Max
  plan. Signed in, it says as whom and on which plan, with "Use another account" to switch accounts.
  Signed out (or signed in with an API key, which *The other door* never uses), "Sign in with Claude" runs
  the same sign-in as the first launch. If the Claude command line is missing, "Install…" puts it
  in for you only, after you say yes.
- **Google Drive** (optional, off until you connect it): keeps this computer and another one in
  step through one archive in `My Drive/The other door/`. "Connect" opens your browser to allow access
  (it waits up to five minutes); the app never connects by itself. There is nothing to press to
  sync: it syncs as it connects, each time the app opens, around every change to your data, and
  before it disconnects. Connected, it shows the account, the last sync and the last error, with
  "Disconnect…". After you install a newer version on one computer, install it on the others that share
  Drive too: an older one shows "Google Drive has data from a newer version of The other door; install it on
  this computer too" and neither pulls nor pushes until it is upgraded. After a sync that brought Drive's data here, the screens read it again. When this
  computer and Drive both changed since the last sync, nothing is replaced until you choose
  ("Google Drive needs a choice" under the sidebar's menu opens it): "Keep this computer" (its data
  replaces the copy on Drive) or "Keep Drive" (Drive's data replaces this computer's, which is
  kept in `backups/`). "Disconnect…" asks first, sends the last changes, and the copy on Drive stays. In staging
  and the sandbox Drive is not available (their throwaway data never reaches your Drive),
  and a build without *The other door*'s Google client says so.
- **Your phone** (optional): "Set up your phone…" starts a Cloudflare quick tunnel and shows a QR code to scan
  with the phone ([On your phone](#on-your-phone)). One phone is paired at a time. Connected, the row says so
  with "Disconnect…" (it unpairs the phone and stops serving); to use a different phone, or after this computer
  restarts, disconnect first and set it up again. In staging and the sandbox it is not available.

**Where to find employers**: sites whose terms forbid automated reading (LinkedIn and the others),
which *The other door* can still read for employers to follow, if you choose to. Only the ones serving your city
are listed, each with what its terms say. Off until you tick one; a tick is saved at once.

When Claude is not signed in or not installed, or a Drive sync failed or needs a choice, a short line under the sidebar's menu
says so and opens Settings (your CV's line opens Profile). Nothing is said when all is
well or when Drive is simply off. A site a run could not read is not said: the next run reads it again (its error is in the run record).

When your Claude plan's window is nearly full, a line says so too, with when it resets: **"Claude's usage limit is
reached, resets 15:30"**, or **"Claude can prepare 2 more, resets 15:30"** once there is room
for three or fewer (an estimate). It opens nothing, and goes by itself when the window has room again. It is read
when the app opens, after a run and after a Prepare, never in between. The phone shows it too, as plain text.

Three more lines are about your data folder, when this version cannot open it. Every screen then refuses to work with it
(nothing is changed), and only Settings (with its Help part) still answers:

- **"Your data could not be upgraded. Send a report"** (opens Settings at Help's report button): an upgrade step failed and put your
  data back as it was. Save the logs and send them; the next start tries again.
- **"Install the latest version of The other door"** (opens Settings): the data was written by a newer version, for
  instance after you used a newer version on this computer or on Google Drive. Install the latest version.
- **"Your data is from an older version of The other door"** (opens Settings): the data was written by an earlier
  major version, which this one does not upgrade. Either keep using that version, or start a new profile: quit the app,
  rename the data folder (Settings → Your data shows where it is, for instance `The other door` to `The other door old`;
  never delete it), and open the app again for the first-launch set-up. Rename the folder back to return to the old data
  with the old version.

**Your data** says where your profile and jobs are stored; click the folder's path to open it. It also moves them to another computer without a terminal. "Export…" asks
where to save one archive (`door-export-<date>.tar.gz`; it never replaces a file that is there,
so choose a new name) and says how many files went in. On the other computer, "Import…" asks for
the archive, then says in words what it replaces before anything happens: your profile and jobs
there are replaced by the archive's, and what was there is moved to `backups/` first. After the
import it says where that backup is and names anything worth checking (a template path the other
computer had and this one does not), and the screens read the new data. Google Drive, when
connected, keeps two computers in step without this; after an import on a connected computer,
the next sync sends the imported data to Drive, replacing the copy there (if Drive changed in the
meantime, it asks which side to keep first). On macOS the save panel may offer to replace a file that is there; the
export still refuses it and writes nothing.

**Appearance** picks the theme: the same as the system (the default), light or dark. The choice
is this computer's.

**Help** shows the version you have and, once the app has found a newer one, what comes next: "Downloading X",
"Restart to update to X" or a Download button (see Updating above).

Its report, last, is for when something does not work and the screens do not say why (they show
an error only when it stops a mistake or you can fix it). "Save logs…" asks where to save one
file (`door-report-<date>.zip`; it never replaces a file that is there) and then says to send it to
enys.mones@gmail.com. It holds no personal data: what went wrong
lately (the log in `logs/door.log` of the data folder: failed actions, job sites that could not be
read, ads left unscored, a crash of *The other door*'s server), the last five runs' counts and errors,
the checks of this computer, and the version and system. Your CV, profile, the job ads and your
applications are never in it, and emails and folder names are replaced by `<email>`,
`<data folder>` and `~`. Nothing is sent by itself: you attach the file to an email. The phone
does not offer it.

A failure that happens once is said nowhere: the next run tries again. When the same thing keeps
going wrong (a job site failed in each of its last three runs, ads could not be scored in each of
the last two runs, *The other door*'s server stopped or would not start, or the same action failed
three times in a day), a line under the sidebar's menu says **"Something keeps going wrong. Send a
report"**. It opens Settings at Help, at its report button. Once you save a report the
line goes (only what goes wrong after it counts again), and it also goes by itself when the problem
stops. The phone does not show it.

## Analytics

How it is going, as figures: nothing here changes anything, but a suggestion carries a button to the place where the change is made. Not on the phone.

**Applications** is your interview rate: how many of your applications with an outcome (an
interview, a rejection or no reply) led to an interview (offers count, since they passed one), with
how many that is. It says how well the matches *The other door*
finds fit you. An application with no change for 45 days counts as no reply, whether or not you
marked it ghosted (the Applications board offers to); once you record what happened next, it counts as that. Until an application has
an outcome it says only that the rate shows here then. Under it, once at least 5 applications in each
half have an outcome, the same rate for the better-scored half of your sent applications and for the
half near your "Match fit" setting (split near the median score), and a line suggesting you raise that setting only when
the near-minimum half led to an interview clearly less often; its button, **Open "Match fit"**, opens Profile at that setting. Where each application stands is on the
Applications board, and your matches are on Matches.

**Claude usage** estimates what Claude's work in the last 7 days would cost at Claude's API prices.
You don't pay it: your plan covers it, and the screen says so under the total. It shows the total,
with about what one search and one prepared application cost under it, then each activity (finding
jobs, preparing applications, everything else) with a bar for its share, what it did (postings
scored, applications prepared, other requests). Your plan is not
charged per call: this is what the same calls would cost on the API, a figure that is the same
whatever your plan. Before the first search it says only that the figures show here after it.

**Market** lists the eight skills the ads of the last 30 days ask for most, each with its share of the ads:
in two columns as on a job: those your CV has, with a check, and those it does not, with a cross. It counts the ads once, when you open
Analytics (new skill names may take one short Claude call on your plan), and writes no report. When a skill is crossed, **Add the missing skill to your CV** under the list opens your CV in Profile.

## On your phone

The phone app is this app's screens in your phone's browser, installed like an app (no app store).
The computer running *The other door* does all the work: it keeps your data, runs the searches and Claude, and serves the app;
the phone shows it and holds no data of its own.

Set it up in the desktop app: **Settings → Connections → Your phone → Set up your phone…**. It starts a
Cloudflare quick tunnel (free, no account, no router port opened), which gives this computer an
`https://<random>.trycloudflare.com` address your phone can reach from anywhere. Finding that new
address can take a minute or two; it starts as the dialog opens, so it is mostly ready when you press
**Continue**. Then it shows a QR code that pairs your phone once, for five minutes. The address and the
pairing last until this computer restarts or you press **Disconnect**: then set it up again and scan a
new code (the app on your phone's home screen keeps the old address, so add it again and remove the old one).

Without the desktop app, the same by hand: `cd app && npm run build:web`, then `./door serve`
(this machine only, port 8765), `cloudflared tunnel --url http://localhost:8765` for the address, and
`./door serve pair --device "My phone" --url https://<that address>`, which prints a code and a QR code.

On the phone: scan the QR code (or open the address and type the code). The app opens on your matches
and offers to install itself: on Android an **Install the app** button, on an iPhone the words "tap Share,
then Add to Home Screen". **Not now** hides the line for good. On Android, a code opened in another
browser (Brave, Firefox, …) first offers **Open in Chrome**: only Chrome installs the app without its own
badge on the icon; **Continue here** pairs in that browser instead.

When the phone cannot reach the computer (it is off, *The other door* is closed, or the tunnel's address
changed), the app says **Can't reach your computer** with **Try again**. A new address means setting the
phone up again on the computer and scanning the new code.

The phone is for what you do on the road: find new jobs (the run goes on while the phone is locked),
read postings, import an ad, prepare an application, and keep Applications up to date. It
has two tabs, Matches and Applications, and is always light: the settings are the computer's.
Everything else is done on the computer running *The other door*: first-time setup, your profile and
CV (Profile is not on the phone), signing in to
Claude, connecting Google Drive and moving your data. A data
folder that has no profile yet says to set it up there first.

**What a paired phone can do.** It cannot revise a CV or letter or change your profile (do that on the
computer), and a day allows 10 prepares, 30 imported ads and 6 runs to find jobs (a rolling 24 hours; try
again tomorrow, or do it on the computer). What it can reach, and what Cloudflare sees on the way:
[Security and privacy](security.md#the-phone); each limit with its reason: [what these protections cost you](security.md#what-these-protections-cost-you).

**Share an ad to The other door.** On Android, Share → **The other door** from Chrome, the LinkedIn app or an email
imports the ad and scores it against your CV, then opens it, with Prepare and Not for me as usual. On an
iPhone (which does not offer web apps in the share sheet), copy the link and paste it in Matches →
**Add a job…**.

One phone is paired at a time: pairing another is refused until the first is unpaired.
`./door serve devices` shows the paired phone; `./door serve unpair "My phone"` takes it away
(it shows the pairing screen again).
