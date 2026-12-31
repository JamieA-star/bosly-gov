BOSLY GOV — PLAN
Last updated: 24 November 2026

================================================================
THE SHAPE OF BOSLY  (read this first)
================================================================

Bosly Limited is the company. Five products, one platform. This
block is here so that, when you open this file and have forgotten
everything, the shape is the first thing you see. Every entry below
hangs from one of these.

  BOSLY LIMITED  (registered company, Companies House)
  │
  ├─ BOSLY ACCORD ........... THE PLATFORM. One app, three products.
  │    .vault  — public, encrypted, no assistant. The safe one.
  │    .manage — sold to small businesses: the base (£25/mo) plus
  │              toggles (the Executive, the receptionist).
  │    .founder — the founder's own instance: the whole ecosystem,
  │              the Custodian Executive, not for sale.
  │    A client logs into Accord and turns on the products they've
  │    paid for. Accord is the foundation; the rest are features of
  │    it. This is what the consultancy sells.
  │
  ├─ BOSLY EXECUTIVE ........ THE CHIEF OF STAFF. The conversation.
  │    Talk to it. Plan with it. It holds the whole of the digital
  │    side of the business — email, calls, clients, projects,
  │    leads, admin — so the founder's ADHD doesn't have to.
  │    The interface to everything. Acts, proposes, remembers.
  │    CANNOT verify its own work — see Bosly Custodian.
  │    Priority: build first. It's the founder's tool and the
  │    model for the client version.
  │
  ├─ BOSLY RECEPTIONIST ..... THE FIRST CLIENT TOGGLE. Bounded
  │    workflow: answer the call, transcribe, classify intent,
  │    book or route, log it. Built per client, priced against
  │    the human equivalent: £1,000–£1,500 build + £250–£500/mo
  │    ongoing, versus £1,200–£1,500/mo for a human receptionist.
  │    Priority: build second. January deadline.
  │
  ├─ BOSLY KEEP ............. WEALTH AND INVESTMENT. Personal now,
  │    product later. Your own portfolio tool. Cannot be sold
  │    until it is registered and compliant — years away. Needs
  │    spare money and proper testing. NOT on the critical path
  │    for January. Its bugs are interesting, not urgent.
  │
  ├─ BOSLY CUSTODIAN ........ (was Bosly Gov). THE CHECKS. The
  │    plan, the memory, the invariants, the verification.
  │    Reads what the Executive does and says whether it's true.
  │    Does NOT act. Does NOT decide whether a plan was good —
  │    only whether what was done matches what was said.
  │    Standalone, independent, un-editable by the Executive.
  │
  └─ THE GARDENING BUSINESS .  Existing income. Not a branch of
       growth — the thing the consultancy replaces. Runs on
       Bosly Accord internally, which is how Accord gets built.

THE BALANCE OF POWERS. The Executive has judgment but no restraint.
The Custodian has restraint but no judgment. Together they're a
whole. The rule:

  - The Executive proposes and acts.
  - The Custodian verifies and reports.
  - The Executive cannot verify its own work.
  - Every Executive action runs through Custodian checks.
  - When the Custodian says no, the Executive reports it. It does
    not route around it.
  - When the Executive wants to do something the Custodian has no
    check for, that is a NEW CHECK, not a bypass.

This is the same principle as the trade-idempotency fix and the
memory-schema fix: the builder wrote something that looked right,
the check caught it. The Executive will be a much more prolific
builder, and will need the Custodian more, not less.

How to use this map: find the product you are working on, then
look for entries with that prefix. Accord is accord.*. Keep is
keep.*. Custodian is gov.*. The consultancy (front door and sales)
is ops.consultancy*. The Executive is ops.bosly_executive. The
Receptionist is ops.bosly_receptionist. The principles and the
hardware plan are ops.architecture and ops.hardware_plan.

================================================================
PRODUCT DESIGN — DECIDED 20 OCTOBER 2026
================================================================

These decisions were made in conversation and are recorded here in
full, because they define what Accord is and what it is not.

ACCORD — TWO PRODUCTS, TWO PROMISES

  ACCORD VAULT — as it stands now. Nothing changes. Fully
  encrypted, the user owns their data, the developer is blind.
  Anyone can sign up and feel safe. No hosted assistant runs
  against it, so the promise stays true. Includes the health pill.

  ACCORD MANAGED — for consultancy clients from Day Zero. Bosly
  sets it up, hands over the passwords, strongly recommends the
  client changes them, and keeps backend access to monitor and
  maintain — not to read business content.

    INCLUDED IN THE BASE (£25/month):
      active, calendar, contacts, finances, settings

    IN SETTINGS, AS TOGGLES, EACH AN EXTRA COST:
      the Executive
      the AI receptionist
      anything built thereafter

    THE PRINCIPLE: the base is one product at one price. Every
    toggle is a separate product, priced per client against the
    human it replaces or the value it adds.

    THE HEALTH PILL IS NOT PRESENT in the managed instance. Not
    "switched off" — not there. Health is a vault feature. A
    business instance holds business data; the owner's medical
    records are not business data. This removes special-category
    data from the managed product entirely, which simplifies the
    ICO registration, the DPIA, and the privacy notice.

    DATA HEALTH (the security scan — leaked credentials, breaches,
    dark web) IS in the managed base, and the Executive can read
    it. It is about the business's safety, not the owner's body.

THE EXECUTIVE IS THE CHATBOT, NOT A NEW SCREEN

  Accord already has a chatbot: a conversation window in the PWA,
  client-side, with the key in the session. ChatDrawer.tsx already
  calls useVault() and decrypt() in the browser — the decryption is
  client-side today.

  The Executive is that same chat window, in managed mode, with
  tools:
    Vault: read-only. Answers questions about the user's data,
      which it can read because it is in their session. NO tools.
    Managed, Executive toggle ON: the same chat gains tools —
      read the calendar, draft the email, save a thing, call the
      scout, read the ecosystem. It acts in the client's session,
      with the client's key.
    Managed, Executive toggle OFF: the vault chatbot again.

  THE TOGGLE IS THE GUARD: tools are present only in managed mode,
  and only when the Executive is on. A vault chat can never gain a
  tool. That is what keeps the vault promise true.

THE ONE THING THAT MOVES: THE MODEL CALL

  Today the chat posts to /api/chat, a server route, so the prompt
  (and the decrypted content) goes to the server for the model
  call. Decryption is client-side; the model call is not.

  The target: the model call moves out of the server. Through a
  proxy for now (the prompt leaves the device; the key does not).
  A local model on the client's device is the direction, when the
  hardware exists.

  THE HONEST CAVEAT: a PWA's memory is not a hardware enclave. A
  determined attacker with the device unlocked could in principle
  read the key while the Executive runs. The promise is "the
  server cannot see it" — true. It is not "no one can."

THE RECEPTIONIST IS HYBRID

  A phone call needs a server to answer it. The receptionist hears
  the call, and the transcript is encrypted immediately with the
  client's key. The Executive reads it in the PWA. The server sees
  the audio; it never holds the plaintext transcript. Stated, not
  hidden.

THE TRANSPARENCY STATEMENT, shown in the managed instance

  "This is a managed Accord. The person who set it up for you —
  Bosly — can access the areas you switch on, to support you and
  adapt your products. You can see exactly what is on, switch any
  of it off, change your passwords, or remove Bosly's access
  entirely. We do not read your data unless you ask us to, and
  every access is logged."

THE CLIENT MUST BE ABLE TO LEAVE

  Change password, revoke access, and the managed instance becomes
  a vault. If they cannot, it is not consent, it is lock-in.

NOT YET

  the toggle table, the audit log, the revoke flow, the per-mode
  privacy notice, the client-side model call, the pricing per
  toggle.

THE BUILD, IN ORDER

  1. Move the model call out of /api/chat into the browser, via a
     proxy. Decryption is already client-side.
  2. Managed mode: the same chat, with the tool loop added when the
     Executive toggle is on.
  3. The tools, client-side: read_file, draft_email, save_thing,
     ecosystem_state. The server holds ciphertext and routes.
  4. The receptionist: hybrid, with the transcript encrypted
     immediately.

## FOUND — 26 Oct

[ ] gov.ingest_summary — FOUND 2 Nov. The founder works in a chat
    session as well as with the butler, and the chat writes summaries
    the butler never sees. The transition needs a door: paste a summary
    into the butler and have it PROCESS it, not swallow it — read each
    part, decide what it is (decision, finding, client, lesson), write
    it to the right store with save_memory / save_thing / plan_write,
    and REPORT what was filed and where. Refuses duplicates by id, the
    way plan_write(missing_only) does: the tool selects, so the model
    carries no list. THE CHECK: paste a known summary, assert the right
    entries appear with the right ids, run it twice, assert nothing is
    added the second time — processed, not stored.


[ ] gov.corrections_become_checks — FOUND 2 Nov. The founder is the
    tester. When the butler builds or fixes something and it is wrong,
    the founder says so. That correction is the learning event, and it
    works only if it is captured: what was wrong, why, and — where
    possible — a check that would have caught it. A wrong build that is
    not recorded is a wrong build that happens again. THE FIX: one tool,
    record_correction, that writes a memory entry typed as a correction,
    writes the cause if known, and adds or changes the check. THE CHECK:
    a correction produces a memory entry and, where possible, a check —
    or says why there is not one. This is what makes the butler learn
    from being wrong the way the founder described: it becomes more
    trustworthy every time it is corrected.


[x] gov.plan_file_needs_splitting — FOUND 2 Nov. PLAN.md is
    400,525 bytes and read_file refuses anything over 400,000. The
    self-test found it: it read the plan to prove dispatch and got
    'PLAN.md is 400525 bytes (max 400000)'. plan_query still works — it
    derives rows in code — but any path that reads the plan WHOLE is
    now blind: a capsule writer, a human, a future tool. The plan is
    the archive and the archive is the thing that must stay readable.
    THE FIX: split. PLAN.md keeps the index, the current quarter and the
    open items; PLAN-archive.md holds the closed items and their
    evidence; plan_query reads both. The archive is not deleted — it is
    moved to where it can be read. Same rule as gov.one_pile: one pile
    is manageable, and a pile past the ceiling is a backlog nobody
    reads. THE CHECK: PLAN.md stays under the read_file ceiling, and a
    closed item is findable in the archive when plan_query asks for it.
    CLOSED 8 Nov: done. PLAN.md 207,893 bytes and PLAN-archive.md 220,266 — both under the 400,000 ceiling. plan_query(status='done') finds 170 closed items across the two files, and plan_split_is_whole passes. The 400,525 figure in the text is pre-3-Nov and stale.


[x] accord.invoices_organised_by_month — FOUND 3 Nov. THE FILING
    SYSTEM. The finance invoice list is one flat list capped at 50
    (accord.invoice_list_capped_at_50). It cannot keep growing — six
    September invoices, a full October, and by next spring it is a list
    nobody reads. The founder's ask: a month/year row above the list so
    the current month is what you see, and the archive is one click
    away. NOT a filing system that moves invoices — a FILTER that groups
    them. issueDate is a plain column, so this is a server-side query,
    not a client-side scan of encrypted data. No migration, no new
    store, nothing to break.

    THE SPEC — small enough for a first butler build, real enough to
    matter:
    (1) Replace the Suggested invoices block (FinancePill.tsx ~1409)
        with ONE ROW of chips: the months that have invoices, newest
        first, plus "Suggested (n)" and "All". No taller than the block
        it replaces.
    (2) Selecting a month filters the list. The default on open is the
        CURRENT month, so Finance opens on October, not everything.
    (3) The API: GET /api/invoices?month=YYYY-MM filters on issueDate
        server-side; the 50-cap becomes per-month, so a month's list is
        complete. No month means All (paged or a higher cap).
    (4) Suggested invoices becomes a chip, not a block — the same feed,
        one click away, not always on screen.
    (5) Nothing is moved, copied or deleted. The archive is the same
        rows, filtered.

    THE STEPS (the butler builds these one at a time, each with its
    check):
      1. API: ?month= on /api/invoices, filtered on issueDate, with a
         count-returning test. Check: a month's query returns only that
         month's rows.
      2. API: the month list — GET /api/invoices/months returns the
         distinct YYYY-MM present with counts. Check: matches the rows.
      3. UI: the chip row replacing the suggested block; renders from
         the months endpoint. Check: the row renders in the same height
         and the current month is selected.
      4. UI: selection filters the list; default is the current month.
         Check: opening Finance shows the current month; clicking All
         shows everything.
      5. UI: Suggested becomes a chip that opens the suggestion list as
         before. Check: the suggestions are still reachable.
      6. The 50-cap is per-month, and All says so if it is capped.
         Check: a month with more than 50 returns its complete count.

    MUST NEVER: touch the invoice data, change a number, move a row,
    delete anything, or alter the encryption. Read and filter only.

    STOP AND ASK: if the chips need a new store, if the API shape needs
    to change, if the suggested feed turns out to be used elsewhere, or
    if anything needs the invoice data moved. The founder decides; the
    build waits.

    THE BUILD IS DONE WHEN: Finance opens on the current month; the
    chips filter; the archive is reachable; the suggestions are still
    there; the invoice data is untouched; and the checks above pass.

    THIS IS THE FIRST BUTLER BUILD. It is small, real, self-contained,
    has a clear done state, and the founder can test it. It is the
    proving ground for the build loop, not the receptionist.


[x] gov.the_butler_says_it_checked_without_checking — FOUND 3 Nov.
    FOUNDER-REPORTED as 'gash I have run out of claude credits' — and
    found in the log. Asked 'let's name the invoice chips the October
    view', the butler replied 'I have no context for this in this
    conversation, the plan, or the business memory' — and the tool log
    shows the only call was answer_cache. It did not read the plan, did
    not search the pile, and said it had. The cache miss led straight to
    a model answer, and the model guessed its own context. This is the
    confident-and-wrong case the tool log exists to catch, and it was
    caught: 'tool call: answer_cache' with no read_file, no plan_query,
    no find_things. THE FIX: a rule — before saying you have no context,
    call plan_query and find_things; the founder's words may not be the
    plan's words ('invoice chips' is accord.invoices_organised_by_month)
    and the only way to connect them is to look. THE CHECK: a reply that
    says it checked the plan or memory must be preceded by a plan_query
    or find_things call in the same turn — readable from the tool log,
    which is why the logging came first.


[x] gov.overnight_build_uses_batch — SUPERSEDED 7 Nov by gov.the_batch_is_a_policy_not_a_flag. Kept for its catch: batch cannot do multi-turn tool use inside one entry; each turn is batched, not the whole build. Do not build this as a separate item. The build loop runs
    at night; nothing is waiting on the response. Route each turn
    through the provider's batch API for 50% off, stacking with the
    cache. THE CATCH: batch cannot do multi-turn tool use inside one
    entry, so the loop still runs turn by turn — it is each turn that is
    batched, not the whole build. THE CHECK: a batch build completes and
    its cost is logged at half the synchronous equivalent.
    STILL OPEN 8 Nov: superseded in design by gov.the_batch_is_a_policy_not_a_flag; neither is proven — no overnight build has run.


[x] gov.scenario_compilation — BLOCKED 3 Nov (needs the batch and the build loop). THE LONG GAME. When a build
    pattern repeats — a Keep fix, a chip row — the butler writes the
    PROCEDURE, not the code: the steps and the checks that proved it.
    The second time, it runs the procedure deterministically; the model
    plans the first build and the procedure handles the second. This is
    how the founder's style of building becomes cheap. Deferred until
    the build loop exists; named now so it is not lost.
    CLOSED 8 Nov: parked — blocked on the batch and the build loop; re-open when both exist


[x] gov.plan_has_a_status_view — DONE 10 Dec (Jamie, Q19): the butler says N active, M parked, and NEXT.md says N active: X in progress, Y not started. Was: FOUND 3 Nov. The founder felt
    anxiety at "86 open items". The number is real but it is not the
    to-do list: of 103 items, 58 are LIVE (decided and parked), 10
    GATED, 4 BLOCKED — the genuinely active list is about 16 open and
    15 in progress, and several of those are already done and unticked.
    The anxiety comes from a display bug: the front door and the
    orientation count everything as "open", so an archive reads as a
    backlog. THE FIX: the headline reads "Active: N open, M in
    progress; Parked: X live, Y gated, Z blocked." LIVE and GATED are
    never in the headline count. A plan that is honest about what is
    parked is a plan the founder can look at without dread. THE CHECK:
    the orientation output and NEXT.md never show LIVE or GATED items
    in the active count.
    PART DONE 8 Nov: the orientation half is true — bin/bosly shows TODO.md (active only), and every counter agrees at 27. STILL OPEN: NEXT.md still carries 76 open rows, 58 of them LIVE/GATED, and it is not a leaf — routers/filing.py reads it, plan_write defaults to it, tool_loop.py passes it as a tool input, and next_md_tracks_plan guards it. Retiring it is a five-place change plus a decision (retire or regenerate from gen_todo.py), to be done at the start of a session, not the end.


[x] gov.build_loop — DONE 4 Nov. THE BUILDER. A build lives on
    disk: a spec, a list of steps, and a state file that says where it
    got to and what it needs. run_build does one step per turn through
    run_with_tools, runs the step's check from the manifest, ticks on
    pass with the check's output as evidence, retries once on fail,
    marks it stuck on a second fail, and parks with a question when the
    model replies NEEDS_FOUNDER. Three tools (build_start,
    build_status, build_run) let the butler start and see a build.
    THE STOP-AND-ASK is what makes unattended work safe, and it is
    tested without a model call. THE NEXT STEP: the invoice chips as the
    first build — its spec is in accord.invoices_organised_by_month and
    its steps need check_ids. Then the night job.
    DONE 4 Nov: state on disk, one step per turn, the
    check from the manifest, the stop-and-ask, the
    answer path, and three controls learned the hard way —
    a tick needs evidence, a step ticks once, a build has
    a twelve-call budget. Two steps of the invoice chips
    are proven live. The deploy step is named and not
    built; the chip row is the next step.

[x] gov.a_build_deploys_itself_last — FOUND 4 Nov. A build changes
    SOURCE, and its checks run against the source and the database — so
    a build can tick every step and never be live. Proven four times on
    the first build: the months route was correct on disk, the running
    server was the old build, and every route test returned 13 rows for
    every month until deploy-safe.sh ran. THE FIX: the last step of a
    build is DEPLOY, with a check_id (the smoke test), and it parks on a
    failed smoke test rather than retrying a restart. A build that skips
    the deploy step does not finish. THE CHECK: a build's last step is a
    deploy step, and a build that ticks all its other steps without one
    is not done.
    CLOSED 8 Nov: done. Evidence: Gov 0220214, tier 67/0

[x] gov.build_runs_on_haiku_batch — FOUND 4 Nov. The £20 build
    ran on Haiku 4.5 and Sonnet, synchronously, with no batch. Haiku 5.5
    is a tenth of 4.5's price, and the batch API is half again —
    $0.05/M input in batch against Sonnet's $3/M sync. A build is dozens
    of turns; nothing waits on an overnight turn. Two changes: the step
    decides the model (mechanical steps to Haiku 5.5, decisions to
    Sonnet), and the night loop submits each turn as a batch request.
    The tokenizer counts ~30% more tokens, so the saving is ~75-85%,
    not 90% — still the difference between £15 and pennies. THE CHECK:
    a build's tool-call log shows model=claude-haiku-5-5 for mechanical
    steps, and the night job's cost is half the synchronous equivalent.

[x] gov.the_cost_chain — DONE 4 Nov. THE COST CHAIN, five links and
    five checks. TRACK: every model call writes a line to usage.jsonl —
    model, tokens, batch flag, build label — priced from one table.
    QUOTE: build_quote prices a build from its steps before it runs, the
    rates come from the table (no constants to drift), and turns-per-step
    calibrates from real builds. AGREE: the founder sees the arithmetic,
    reduces the decisions if it is too high, and agreeing sets
    budget_pence. ENFORCE: the loop parks when the spend reaches the
    agreed figure. GUARD: gov.cost_trend_is_not_rising fails if the
    average pence per turn rose week-on-week; gov.cost_model_is_not_stale
    fails if a model in the log has no rate, if the quote stops reading
    the table, or if the monthly reconciliation against the provider's
    cost_report drifts over 5%.
    THE MULTIPLIERS: Haiku 5.5 instead of 4.5 (a tenth), batch for the
    night turns (half again), the cache (a tenth on the prefix), and
    routing — mechanical steps to the cheap model, only decisions to the
    strong one. The £20 that vanished ran with none of them.
    PROVEN: a three-step build quotes at about 2.6p and is created with
    that figure as its budget. A check prices the code, so a model id
    that moves to a dearer one fails the tier before a founder spends.

[ ] gov.sonnet_turns_are_decisions — FOUND 4 Nov. The first build
    cost £2.98: Haiku 5.5 ran 155 turns for 26p, Sonnet ran 21 turns for
    272p — 91% of the bill on 12% of the calls. Some of those needed the
    strong model; some were shaped answers or arithmetic. THE CHECK:
    read usage.jsonl, and for each Sonnet turn look at its label for a
    decision hint (decide, design, should, trade-off, review). A turn
    with no hint is a NOTE, not a fail — the label is only 60 chars —
    but if most Sonnet turns are not decisions, the classifier is too
    generous, and that is the money. THE FIX may be a narrower
    _STRONG_HINTS, or a per-tool model choice.

[x] gov.a_finished_step_ticks_itself — FOUND 4 Nov. The build patched
    FinancePill.tsx itself and could not record the proof: build_run is
    the only thing that ticks, and it ticks only after its own check.
    build_tick now exists, but the build did not reach for it. THE FIX:
    a line in THE WORLD — when you finish a step outside the loop, call
    build_tick with the check's output — and a check that a build which
    patches a file also ticks, or says why.
    CLOSED 8 Nov: done. build_tick exists (routers/build.py:300) and is exposed as a tool (routers/tools.py:1724, schema :2544, registered :2556) and documented (tools_prompt.tools.md). gov.a_patched_build_ticks asserts a done build has ticks or a parked one has a question; build_tick_has_evidence asserts the evidence rule. The missing piece was the instruction: WORKING_AGREEMENT.md now names build_tick for a step finished outside the loop.

[ ] gov.build_quote_learns_from_real_builds — FOUND 4 Nov. The quote
    calibrates turns-per-step from builds in the log, and the first
    build was not attributed (every turn said 'conversation'). The label
    is threaded now; the next build's turns will say 'invoice-chips',
    and real_turns_per_step will read them. THE CHECK: after a second
    attributed build, the quote's turns-per-step differs from the
    default 5 — it learned.
    NOTE 7 Nov: the quote exists — build_quote in routers/tools.py:1738,
    backed by usage.quote with real_turns_per_step. An item opened 5 Nov
    saying it was missing was wrong (a grep of one file) and is closed.
    What is open is the learning: the next attributed build proves it.

[ ] ops.scout_google_after_rank — FOUND 4 Nov. The Google pass waits
    for a paid key. It runs AFTER the ranker on the top N, so reviews
    are a quality signal and the cost is the N — not a lookup per
    business. The ranker already scores google_rating and
    google_reviews; the enrichment script (scripts/google_enrich.py)
    fills them. THE ORDER: scout -> rank -> enrich top N -> rank again.
    The list is lawful and gap-scored without it; Google is who to
    approach first.
    NOT JANUARY (10 Nov): the OSM sweep finds salons without the paid key. This waits behind the salon sweep and the first sends.

[ ] ops.the_first_email — FOUND 4 Nov. The scout has 24 lawful email
    rows in Northumberland, each with a service and a follow_up_due.
    The first is Capelli Hair Design, no booking, a booking system to
    sell. THE TEST: send it with draft_email and send_draft_to_me, and
    the reply is the proof the whole chain works. Four emails over 14
    days — day 1, 3, 7, 14 — and the butler's follow_up_queue holds the
    cadence.
    UPDATE 10 Nov: the send now opens a client profile first. A send that is not an event on a profile is a send Jamie will forget by morning. The first five come from the four Northumberland salons plus one from the salon sweep; the sequence is the 20-years draft, and every email carries the legal signature and the opt-out.
    10 Nov: the shape changed: 30 profiles, 15 email-route, drafts on all of them from the row's own facts (title, h1, product words, customer action). Nothing sent yet. The three strongest are Plaw Hatch, Lily Jacobs and Pooh Corner.

[x] gov.the_build_runs_cheap — DONE 5 Nov. THE COST OF A BUILD.
    The invoice build cost £2.98, and the usage log showed why: 21
    Sonnet turns, 20 of them tool-result continuations of a handful of
    decisions, each re-billing the whole history at 18p by the end.
    Four fixes. The build's STEP TITLE decides the model now — "add
    ?month= to the route" is Haiku, "decide the schema" is Sonnet — so
    the mechanical steps, which are most of a build, run at 0.17p a
    turn. The night job runs use_batch=True, and the batch waits 10
    minutes before falling back to sync — a batch of one queued for an
    hour is a night that builds nothing. A build turn on Haiku 5.5 in
    batch is about 0.01p. And write_spec records the goal, the
    decisions, the permissions and the escape hatch BEFORE the build
    starts, so an overnight build does not ask a question nobody will
    read until morning. THE CHECK: gov.build_has_a_spec, and the
    step-title rule is proven by the next build's usage log.

[x] gov.batch_is_for_many_turns — DONE 9 Dec (q37-gov). Sync for a 3-step build, batch for an 11-step one, the choice in the log and in run_build's result; check gov.a_long_build_batches. Was: FOUND 5 Nov. Batch is 50% off and
    designed for ASYNCHRONOUS WORK — large evaluations, bulk content,
    thousands of requests. A build turn is ONE request, and a batch of
    one is a queue of one: it waits, and the sync fallback is the
    actual path. THE PROTOCOL: a build whose step count is above a
    threshold (10) uses batch, because the night has many turns; a
    short build runs sync. The step-title rule and the cache are the
    real cost levers; batch is a bonus when the night is long. THE
    CHECK: the loop chooses sync for a three-step build and batch for a
    long one, and the choice is recorded.

[x] gov.the_base_spec_is_shared — DONE 5 Nov. Three builds taught
    three lessons: register the check you write; keep the check you
    write; one job per step is three steps. Each lesson lives in one
    build's spec, and no other build reads it. specs/base.md holds the
    decisions true of every build, and a build's spec appends to it,
    not replaces it. THE CHECK: gov.a_build_starts_from_the_base_spec —
    every spec contains the base's decisions.
    DONE 5 Nov. write_spec composes one spec: goal, the five standing
    decisions, the build's own, permissions, escape hatch. load_build
    returns "" instead of raising on a missing spec. A runnable build
    whose spec predates the base parks (after the terminal-status
    return, so a finished build is not re-parked). The check passes in
    the tier. Evidence: e7c58b0..98b5794, tier 58/1 at the time; the red was accord.invariants, closed 7 Nov.
    The part the wording did not cover — new_build bypasses write_spec —
    is gov.new_build_bypasses_the_base, opened below.

[ ] gov.the_learning_loop — FOUND 5 Nov. DESIGN FIRST, THEN BUILD.
    The base spec is fixed at five decisions. When a build learns a sixth —
    a question it had to park on — nothing puts the answer in the base.
    A parked build's question, answer and decision should reach specs/base.md,
    so the next build starts from it. gov.a_build_that_asks_teaches_the_next_one
    is the check; this item is the mechanism. NOT a build until the open
    question below is answered — an overnight build cannot ask, and a spec
    with a question left open is not a spec.

    THE OPEN QUESTION: how does an answer reach the base?
      A. OFFERED. The founder answers in the app; the answer is offered as a
         base-spec addition — a prompt, a one-click promote. Nothing is
         automatic. The founder stays the author of the foundation.
      B. STAGING. The answer is written to specs/base.staging.md; the founder
         promotes staging into base.md. The write is automatic, the merge is
         not. One file to review, no prompt.
      C. AUTOMATIC. The answer goes straight into base.md. Cheapest; wrong
         most often — a narrow answer becomes a universal decision. This is
         the one-pile lesson: a thing added everywhere because it was added
         once.
    THE TRADE-OFF: A and B keep the founder as the author of the foundation
    and cost a step. C removes the step and makes the base untrustworthy. The
    recommendation is B — automatic capture, human merge. One file to read.

    THE CHECK (once the design is fixed): a build that parked and was answered
    has, after the merge step, a decision in base.md that names the question
    it asked. The check asserts the merge, not the capture.

    THE BUILD, once the design is fixed: build_answer writes the answer to
    staging; a promote tool merges staging into base.md; write_spec already
    composes the base, so no other change is needed. Four files at most.

[ ] gov.a_build_that_asks_teaches_the_next_one — FOUND 5 Nov. A build
    that parks on a question adds a decision to its own spec — but only
    if a human writes it. The question, the answer and the decision
    belong in the base spec, so the next build starts from it. THE
    CHECK: a build that parked has a decision in its spec that names
    the question it asked.

[x] gov.new_build_bypasses_the_base — DONE 5 Nov. build.new_build
    writes a spec directly, not through write_spec, so any build or probe
    created with it has no base and parks on the gate. build_loop_stops was
    patched around it; the next probe will not be. THE FIX: new_build
    delegates to write_spec, or refuses without a base. THE CHECK:
    gov.a_new_build_carries_the_base.
    DONE 5 Nov. new_build refuses a build with no spec, or a spec without
    the five standing decisions, naming write_spec. build_start keeps its
    signature — its contract becomes write_spec first. The two probes call
    write_spec before new_build, and build_state_is_on_disk still asserts
    the restart rule, not the base rule. Built by the builder itself: one
    step, 80p budget, ticked on the check's output. Evidence: 60906bc,
    tier 59/1 at the time; accord.invariants closed 7 Nov.

[x] gov.the_batch_is_a_policy_not_a_flag — DONE 9 Dec (q37-gov). build.should_batch (more than 10 steps) decides for run_build and night_build; check gov.a_long_build_batches. Was: FOUND 5 Nov. The night job sets
    use_batch=True for every build, so a three-step build batches and the
    loop's threshold is decoration. THE FIX: should_batch(steps) in
    routers/build.py — len(steps) > 10 — called by both run_build and
    night_build. Parked until a build is long enough to need it. THE CHECK:
    gov.a_long_build_batches.

[x] gov.a_spec_without_a_state_is_not_a_build — FOUND 7 Nov. write_spec
    creates a build directory and a spec.md, but no state.json. A spec can
    exist for a thing that is not a build; load_build returns no result and
    a check that reads it crashes. Found when the universal-decisions check
    raised KeyError instead of reporting red. THE FIX: the door refuses a
    spec without a state, or write_spec creates the state with status "new".
    THE CHECK: gov.a_spec_without_a_state_is_not_a_build — a directory with
    spec.md and no state.json is not a build.
    CLOSED 8 Nov: done. Evidence: tier 67/0, check verified non-vacuous

[~] gov.the_corpus_is_outside_git — FOUND 7 Nov. PART DONE 7 Nov: the
    backup is fresh, the cron is restored with a log, and the restore is
    proven — gov.the_corpus_can_be_restored (245 items, clean ids, matches
    live). THE FAILURE: the backup stopped on 4 Nov when pg_dump lost SELECT
    on ProductToggle; the script failed loudly and nothing heard it. Grants
    fixed, ALTER DEFAULT PRIVILEGES set, cron logs.
    STILL OPEN: the backup sits on the same physical disk as the data — one
    disk, one failure domain. The founder has an external drive; it needs
    clearing first. THE FIX: clear the drive, mount it, point BACKUP_DIR at
    it, and sync the corpus off-box. THE CHECK: the same restore check, plus
    a second path — the newest archive exists on the external drive.
    PART DONE 8 Nov: backup restored, cron logged; STILL OPEN: off-box sync to the external drive

[x] gov.a_patcher_reads_before_it_writes — DONE 7 Nov. Six patchers in
    one session were written from remembered code: pathlib twice, a gate
    block, a write_spec anchor, a check's line 43, a remove_probe anchor.
    Every one was caught by an abort or a red check. The lesson exists in
    memory (pattern-20261105-a-patcher-reads-the-file-before-it-writes) and
    was not followed. THE FIX: the working agreement gains the step — every
    patcher prints the target's imports and the anchored lines before it
    writes. THE CHECK: review, not code — a patcher without the print is a
    patcher that may not write.
    DONE 7 Nov. The fix is the working agreement, not a check: a lint on
    28 untracked patchers would fail on history and get muted. The
    agreement gains the step — print the imports and the anchored lines
    before writing — and the rule that a check's red is a message, not a
    stack. REVIEW, not code.

[x] gov.accord_invariants_was_nobodys_item — FOUND 4 Nov, OPENED AND CLOSED 7 Nov.
    The invoice month-filter test failed for three days and had no plan item:
    it appeared only as the red in other items' evidence. THE BUG: the test
    read .env.production with require("fs"); under ESM require threw, catch {}
    returned "", and the test reported "no invoices for the founder" — a data
    problem — when it could not read the config. Two days went to the route,
    the middleware and the matcher. THE FIX: readFileSync imported, one readEnv
    that logs its failure, the matcher reverted (the token bypass is the fix).
    Evidence: Accord 4f99a24, tier 65/0. THE LESSON: a red with no item is a
    red with no owner — open it, or it outlives the session that found it.

[x] ops.the_salon_sweep — FOUND 10 Nov. The first real sweep: categories shop=hairdresser, shop=beauty, shop=barber, a fresh labelled run. The four Northumberland salons (Capelli Hair Design, Skullduggeri, Studio 19, JCC Hair) carry in. The old 24 rows are marked test and excluded from the send queue, not deleted — they prove the pipeline and must never be emailed. THE CHECK: the sweep produces a ranked CSV and every row has a source and a date.
    CLOSED 10 Nov: done. East Sussex swept: 7,015 elements, 250 rows, every row with source and date. The sweep is now general — any Ltd with a provable website problem — not salon-only. The address check was added: 159 of 243 name matches were the wrong company and are rejected with the reason on the row.

[x] ops.the_five_facts — FOUND 10 Nov. Every row that can be emailed carries five facts: the Companies House number and matched name (corporate subscriber, outside PECR's consent rule); the source URL and the date the email was published; whether the email names a person or is a role address; the entity type (limited company or LLP — never a sole trader, who is an individual subscriber and needs consent); and a suppression flag. A row missing any fact does not go in the list. THE CHECK: every row in the send list has all five, and a missing one is a red, not a warning.
    PART DONE 10 Nov: ch_address, match_verified and match_reason landed — a match is only claimed when the Companies House address is in the salon's town. STILL OPEN: email_type (named vs role), source_date per row, and the suppressed flag, which arrives with the department's suppression layer.
    CLOSED 12 Nov: done for the scout: ch_address, match_verified and match_reason land on every row. email_type and suppressed are the department's suppression layer, tracked in ops.client_department.

[x] ops.the_signature_is_legal — FOUND 10 Nov. Every email carries Bosly Limited's registered name, company number, place of registration and registered office (Companies Act 2006, business emails), and a clear opt-out line in all four emails, not just the first. "Reply and I'll leave you to it" is manners; the opt-out is the requirement. THE CHECK: a rendered email contains the company number, the registered office, and an explicit opt-out.
    PART DONE 10 Nov: the email body is done — two sentences, four beats, body only. The signature moves to IONOS. STILL OPEN: the IONOS signature must carry the registered name, company number, place of registration, registered office, and the opt-out line must be in every email.
    CLOSED 12 Nov: done. The body is two sentences, four beats; the signature lives in IONOS and carries the registered name, number, place of registration, registered office and the opt-out.

[~] ops.client_department — FOUND 10 Nov. PART DONE 12 Nov. Its own department, next to the plan and the memory, not inside the scout. One profile per email, created when the scout finds it, holding the five lawful facts and the site-audit note. Every send, reply, opt-out, not-now, consultation, call and consent is a dated event on the profile; the status is derived from the events, not typed. The queue is a query: in sequence and due, not-now dates reached, replies that need the founder. Two layers: the suppression key (email + opted-out flag, kept indefinitely) and the contact data (kept while lawful, deletable on request). THE CHECK: a reply, an opt-out and a not-now are each recorded and each change the queue; an opted-out address can never be selected for send.
    PART DONE 12 Nov: routers/clients.py exists with open_profile, record_event, record_observation, confirm_observation, brief_for and draft_email. 30 profiles were created, all passing the door. STILL OPEN: the queue as a query, recording the send, recording the reply, and the suppression layer.

[x] ops.no_stale_patchers — DONE (q15-gov-no-stale-patchers). checks/no_stale_patchers.py in the gov fast tier: a patch_*.py older than a day in bosly-gov or bosly-1.0 fails. Was: FOUND 10 Nov. The agreement says a patcher is committed, run, verified, then deleted. Twenty-nine were sitting in the repo root. THE CHECK: any patch_*.py older than a day fails the tier.
    10 Nov: still open — the housekeeping ran, no check exists yet.


[x] ops.the_legal_pages_are_one_place — DONE 12 Nov. One address (contact@bosly.app) in every legal page, the privacy page's eight privacy@bosly.ai addresses changed, the two bosly.ai canonical URLs changed to bosly.app. The safety page now describes the current encryption (invoices, contacts and calendar encrypted; Inbox session-key only; Active plaintext) instead of nine pills. FooterLegal is rendered on terms, privacy, safety and support, each with a way back to the app.

[ ] ops.accord_manage_is_a_pa — FOUND 12 Nov. The audit found the product: calendar, contacts, tasks, reminders and briefing are live. Invoicing and the tax pack are ALSO live — the audit missed them because they live inside FinancePill rather than on their own page. The founder uses them monthly: 13 invoices in a month, and the tax pack as a CSV for the accountant. The workspace is five pills: active, inbox, calendar, contacts, finance. Social, health and data health are archived. THE OFFER: Accord.manage is a PA in your pocket — the app asks and does ("someone hasn't been invoiced; chase it? yes — done"). THE NEXT BUILD: onboarding — email and password, the wrapped key, the vault ceremony later — because the app is worth using and nobody can sign up for it yet. THE CHECK: a client can raise, chase and see an invoice without leaving the workspace.

[x] ops.onboarding_is_email_and_password — SUPERSEDED 13 Nov by accord.sign_in_link. The decided shape was email+password at signup with the key wrapped server-side. The decided shape now is: email → link → session; the password is the second credential, set in Settings, optional and removable; the link is the first credential and the account is created on first click. The key ceremony is not part of the product; it stays on accord.founder and (if the product wants encryption) moves to a Settings card. 'Forgot password' is 'send me a link'. See accord.sign_in_link and accord.retire_signup_ceremony.

[ ] ops.inbox_encryption_migration — PARKED 12 Nov. The code says it plainly: message content is encrypted while the session key is loaded and plaintext after a restart until the user signs in. That is the current steady state by design, not a temporary bridge. The safety page now says so. THE MIGRATION: client-side encryption for Inbox, tracked as accord.inbox_pill_encryption.

[x] ops.finance_is_one_month — DONE 12 Nov. The finance tab is one month control above the tabs, one selectedMonth for all three tabs, and the dropdown lists twelve months with the invoice count where there is one. What the build got wrong, recorded so the next spec is better: it rendered the control twice and removed neither; it set the default in an effect that depended on loadInvoices, which depended on selectedMonth, so picking a month reset it; it introduced a second month state (currentMonth) for the transactions tab; and it filed invoices by issueDate, not by the month the work was done — the drift that surfaced when the founder tried to do his tax. The invoice now carries workMonth from the calendar event, the list and the month chips both use it, and the 13 existing invoices were backfilled to September and October.

[ ] ops.the_invoicing_case_study — FOUND 12 Nov. The founder's own use, with numbers from the database: 13 invoices from 5 Oct to 3 Nov, 11 paid, 2 outstanding; 25 minutes each before (about 5 hours a month) against under 10 minutes for the month's batch now. Written to case-studies/2026-11-12-invoicing.md. The second half is the tax pack: the bank CSV import, each transaction marked business or personal, and the tax button producing the year's transactions by month as a CSV — built, gated on Accord, and running on the UK tax year. It admits the anxiety — "I'd put it off" — which is the sentence a small business owner recognises. THE USE: the consulting page, a /invoicing page, or a one-page PDF for a client who asks what the app does. Named, with the portrait. THE CHECK: the page shows the workflow and the numbers, and every number is one the database returned.

[ ] ops.one_place_says_what_the_product_is — FOUND 13 Nov. The old product was described in eight files — privacy, safety, terms, the FAQ three times, the layout schema, settings, billing and the roadmap — each written when it was true and never swept. Every one said nine or ten pills, named Health and Social and Data health, and said one feature sent a brief to Anthropic. THE FIX: a single product.ts with the five pills, the price, the encryption line and the no-third-party line, imported by every page, so the next change is one edit and not eight. THE CHECK: no page names a pill that is not in the five.

[x] ops.one_product_is_accord — DONE 13 Nov. One product, one price, one door. The tiers are: Accord (£25/month, 14-day trial, no card — the product), accord.founder (the founder's workshop, not for sale), and accord.vault (ARCHIVED — a later product if the market asks). The code agrees: there is no accord.manage or accord.vault in the app; vault and managed are the managed-instance field, not product names, and they stay. Social, Health and Data health are archived as pills. The copy is swept: the site, FAQ, terms, privacy, safety, settings and billing all say five pills — Active, Inbox, Calendar, Contacts, Finance. NEXT: onboarding — email, code, in; password in settings; forgot-password; the trial clock.

[x] ops.deploy_applies_migrations_first — DONE 10 Dec (q44), clause 3. deploy-safe.sh runs scripts/deploy-guard.sh first: it reads DATABASE_URL from pm2 jlist, refuses when it is empty or a migration is pending, never prints the URL (Jamie, Q16) and never migrates; test deploy-guard-first. Was: PART DONE 14 Nov, EXTENDED 14 Nov. Clauses 1 and 2 are closed: prisma generate now runs before the build (commit c7169f1), and the order is documented here. Clause 3 remains open — see below.  1) deploy-safe.sh builds, backs up and restarts; it does not run prisma migrate deploy, and the deploy went out before the migration so the live app selected a column the database did not have. 2) It does not run prisma generate before next build either — a schema change that is not in the deployed client reads as 'column does not exist' while sitting in the database. 3) A deploy proves the app's database, not the CLI's: .env.production's DATABASE_URL was empty, so every prisma and psql check that afternoon ran against a socket default, and 'migrate status: up to date' was true of the wrong database. STILL OPEN: clause 3 — nothing checks that DATABASE_URL is non-empty before a deploy or a migration runs; the URL must be read from pm2 jlist, not .env.production, until that line is fixed. THE RULE: migrate deploy, prisma generate, build, restart. THE CHECK: a deploy with a pending migration, or an empty DATABASE_URL in the file the app reads, fails rather than ships.
 deploy-safe.sh builds, backs up and restarts; it does not run prisma migrate deploy. Today the deploy went out before the migration and the live app selected a column the database did not have — invisible because /api/auth/login-link catches its own errors and returns {ok:true}, so a user would have been told 'check your email' and no email would have arrived. THE RULE: a deploy that includes a schema change runs prisma migrate deploy first, then the build, then the restart. THE FIX: either in deploy-safe.sh (check prisma migrate status, abort if pending) or in the runbook, once. THE CHECK: a deploy with a pending migration fails rather than ships.
[ ] ops.the_first_send — FOUND 11 Nov. The loop is not closed until an email goes and the reply is recorded. Three went on 11 Nov: Plaw Hatch, Lily Jacobs, Pooh Corner. Each is two sentences from the row's own facts, with the signature in IONOS. THE SEND: record 'sent' on the profile before the email goes. THE REPLY: matched to the profile by sender address, or recorded by hand, and changes the state. THE CHECK: a sent email leaves a dated event, and a recorded reply changes the queue.
    UPDATE 12 Nov: the triage of the East Sussex list found most were managed sites — Push, Wix, Shopify, WordPress, agency footers — and not prospects. Four were marked not_now with the reason on the profile, one (Arkwrights, a single GoDaddy page with no way to order) was sent by hand. THE RULE the triage earned: a managed platform is a pass, not a prospect.

[x] gov.plan_updates_have_no_anchor — DONE (found built 9 Dec). append_plan_entry(item_id=...) inserts the note under the item; check plan_note_lands_on_the_item passes. Was: FOUND 26 Oct. append_plan_entry
    appends to the end of PLAN.md; it cannot attach an update to the
    item it names. Asked to record progress on accord.butler_knows_today,
    the butler produced a true status block 7,000 lines from the entry —
    the plan read false at the item and true at the tail. The tool does
    what it says (append) and not what the plan needs (update). Same
    family as the write-dead fields: a structure that promises "here is
    this item's status" and a tool that delivers "here is a new line at
    the end". Fix is an anchored update capability, or a settled
    convention that each item's status lives in the item. Do not rely on
    append for status.


[ ] gov.jarvis_shape — FOUND 26 Oct. THE DESTINATION, named so the
    next sessions point at it and do not re-derive it. A digital butler
    that holds the pile, does the decided work, and keeps a record that
    is TRUE. The truth is the product; the overnight runs are the
    labour; the morning report is the handoff. The aim is that ideas
    compound instead of disappearing, and that the founder's head is
    free for the decisions only the founder can make.
      PROGRESS 17 Dec: the order is gov.jarvis_step_1_one_gate to gov.jarvis_step_6_invest, all after launch (GOV-AUDIT, part 4).

    THE RAMP, IN ORDER. Each step is useful on its own.
    1. BACKLOG — a quiet home for the dump (a thought, a bug, a "this
       isn't working", a "I want it to do X"). Low-friction, never lost,
       not the plan. The plan is for decided work; the backlog is where
       undecided work waits. Smallest build, biggest relief, and every
       later step reads from it.
    2. READING HABITS — the butler in the app reaches for PLAN.md,
       memory, and the transcript at the start of a conversation, the
       way this session did, unprompted. Today's UI test showed it can
       once told; this is making it a habit.
    3. ONE WATCHED ITEM — one plan item run with its check, by the
       butler, with the founder reading the diff. The gate proven once.
    4. THE RUNNER — a checkpointed, one-item-at-a-time, check-gated
       executor. One item per bounded conversation; a checkpoint after
       each; a check as the gate; stop on failure, not continue.
    5. THE REPORT — a short email on completion or failure (what was
       done, what passed, what failed, what to look at) plus the full
       run-state record. The email is the view; the record is the truth.

    THE LOW-DAY RULE. On a bad day or a bad week the system does LESS
    and holds MORE, and never creates urgent work. It works the safe
    tier and queues the rest. The business moves; nothing that needs the
    founder happens without the founder. This is a design constraint,
    not a wish: the system must be useful on the worst day, not only the
    best.

    AUTONOMY TIERS, named so a future build cannot quietly skip them.
    SAFE-UNATTENDED: reads, scouts, checks, website/receptionist
    monitoring. SIGN-OFF: patches to live code, emails to clients.
    NEVER-AUTOMATED: money, pricing, client commitments. On a low day
    the butler works tier 1 and queues 2 and 3.

    LEGAL LINES, already held as habits — a line in the plan, not a
    build, so the receptionist cannot go live without them. (a) The AI
    receptionist declares it is AI and asks whether the caller wishes to
    continue. (b) The butler listening to a client conversation says so
    verbally, says why, and asks permission; if refused, notes by hand.
    (c) A record of what the agent did, why, and who was accountable —
    the plan/memory/capsule/run-state record IS that answer. (d) A kill
    switch, and least privilege: no long-lived credentials. (e) Before
    any client-facing AI goes live: disclosure, a test plan, a monitoring
    process, and a named human accountable (the founder).

    THE TRUST GATE. No batch runs without a check per item, and the
    first run is watched. A system that says "done" while it isn't is
    worse than no system, because it corrupts the last reliable thing —
    the founder's own judgement about what is real. The checks are the
    compliance, the record is the defence, and the trust is the joy.

    WHY, one line: six years of good ideas that did not compound. This
    is the thing that makes them compound — a record that does not
    forget when attention moves on.
    UPDATE 10 Nov: the shape now includes the client department — one profile per email, dated events, a queue that is a query. The receptionist is multi-tenant config, not one salon. Bosly acts unattended only because it cannot act unrecorded.


[x] accord.retire_signup_ceremony — DONE 13 Nov (parts 1 and 2). Part 1: POST /api/auth/signup-link creates a password-less, key-less row and mails a link; /signup offers the link form at the top. Part 2: /signup/keys redirects non-founders to /workspace; the two Settings encryption cards are founder-only; EncryptionBanner (unmounted anywhere) deleted. REMAINING: the copy — every page that says invoices, contacts and calendar are encrypted. Tracked as ops.the_encryption_claim_is_one_file. The founder keeps the key ceremony; the product does not have it at signup. THE SPLIT: accord.founder — isFounder true — keeps app/signup/keys, the phrase, the PIN, publicKey, and EncryptionBanner. accord — non-founder — signs up by link, lands in the workspace, and meets encryption only if it goes looking: a Settings → Security card that is the existing ceremony re-housed, unchanged inside. The banner is the quiet entry point; it is dismissable and never a modal. THE PRIVACY SPLIT: the product page says what is true for the product (data stored on our servers, not end-to-end encrypted by default; the assistant can work with it; it is never sent to an external AI provider). The founder's stronger claim lives on the founder's page, not the product's. THE ENCRYPTION SPLIT: invoices, contacts and calendar are client-encrypted and the server genuinely cannot read them — verified: POST /api/invoices and /api/contacts refuse plaintext (invalid_encrypted_payload), calendar writes title as '[encrypted]'. The chat memory was neutered 24 Sep for the same reason and its redesign is scoped in its own comment (compute in the browser, store encrypted). THE CHECK: no /signup/keys path is reachable without isFounder; the product privacy page names no encryption it does not have; the link routes never read publicKey.
[ ] ops.the_encryption_claim_is_one_file — PART DONE 15 Nov. The FAQ's fourteen wrong answers and Safety's zero-access section are rewritten; both now name the state a user is in. REMAINING: the other pages that still say 'encrypted' without a state, carried by ops.audit_the_footer_links_against_the_code.  The claim 'invoices, contacts and calendar are encrypted' is now true only for a user who has set up encryption; a link signup is plaintext until they do. Every page that makes the claim must say which state it describes, from one file. THE FILE: lib/product.ts with the five pills, the price, and the encryption statement in two states (encryptionOn, encryptionOff). THE PAGES: app/(marketing)/privacy/page.tsx, app/(marketing)/safety/page.tsx, app/(marketing)/faq/page.tsx (three answers), app/(marketing)/roadmap/page.tsx, app/page.tsx:259, app/signin/page.tsx:261. ALREADY TRUE: app/(marketing)/terms/page.tsx:75 (the no-external-AI sentence). THE CHECK: no page says 'encrypted' without importing the claim.
[x] accord.every_route_uses_the_session — DONE 14 Nov, check gov.accord_route_uses_the_session (commit d21feaf).  app/api/auth/key-backup read only the legacy bosly_uid cookie, so it returned 401 in a tab that was fully signed in — setSession writes both cookies and bosly_uid can be absent while bosly_session is not. The provider read the 401 as 'no backup', the restore card never appeared, and the founder was offered 'Complete your encryption', the one prompt that overwrites the key it was meant to restore. THE RULE: getSession first; the legacy cookie is a fallback, never the only auth. THE CHECK: grep every route under app/api for req.cookies.get('bosly_uid') and fail if getSession is not also called.

[x] accord.a_failed_check_is_not_a_no — DONE 14 Nov, folded into gov.accord_vault_and_encryption_invariants (cb252cf).  checkBackup wrote setBackupState('no') on every attempt, including the first, which often runs before the session cookie is readable. needsSetup then read true for the moment before a retry succeeded. THE RULE: a failed request is 'unknown', not a negative answer — and when the negative answer triggers a destructive action (generate a new key over a backup), it must require proof, not the absence of proof. THE CHECK: no state that gates a destructive button is set from a non-ok response.

[x] accord.vault_state_never_leaks_between_users — DONE 14 Nov, folded into gov.accord_vault_and_encryption_invariants (cb252cf).  VaultProvider.boot() reset isReady but not aesKey, hasKeys, backupState or userId, so a browser that signed in as one account and then another carried backupState 'yes' from the first session and the second user was told 'Encryption keys need reloading' for a backup that did not exist. EncryptionReminder held a second copy of the same fact in component state, which outlived the user it belonged to. THE RULE: a per-user fact lives in one place and is cleared before the next user's boot; a component does not fetch a server fact the provider already holds. THE CHECK: boot() resets every per-user field first, and /api/auth/key-backup is fetched only in VaultProvider.

[x] accord.encryption_prompt_is_founder_only — DONE 14 Nov, folded into gov.accord_vault_and_encryption_invariants (cb252cf).  The ceremony split gated /signup/keys and the Settings cards, but EncryptionReminder's showSetup fired for every user with no key, so a link signup was told 'Your data isn't encrypted yet'. showSetup and showRecovery now both require isFounder. THE RULE: the founder gate applies to every component that mentions encryption or recovery, not only the route and the settings page. THE CHECK: every component naming encryption or recovery reads isFounder.

[x] accord.everything_locks_after_seven_days — DONE 15 Nov. The trial is the account's age: `trialDaysLeft` in lib/usage-tracking, applied by hasAccord and by requireAccord alike. Twelve write routes under calendar, contacts and invoices gained the gate they never had; reads stay open so the workspace renders. check: gov.accord_every_write_route_is_gated.

[x] accord.one_front_door — DONE 15 Nov. / is the front door: four true sentences, one email box that sends a link, password and passkey below. /signin keeps the doors without the marketing because eleven redirects land there. /signup redirects to /. The founder-only recovery link came off the customer page.

[x] ops.what_the_app_is_is_one_file — DONE 15 Nov. docs/what-the-app-is.md states the pills, the trial, what is free and paid, the two doors, and the encryption state per user — and it is tracked: docs/* was gitignored and the file had never been in the repo until afbad0d added the negation. SUPERSEDED NOTE: the audit item now carries the remaining page work. docs/what-the-app-is.md states the pills, the trial, what is free and paid, the two doors, and the honest encryption position: built and enforced, but only the founder has a key, so no customer-facing page may say 'encrypted' until the Settings card exists. THE USE: the source for the privacy, terms and safety rewrite, so those pages stop claiming what the product does not do.

[x] accord.product_chat_ladder — DONE 16 Nov. /api/chat answers in four steps and returns source: engine, cache, llm, capped or none. The model is reached through lib/chat/ask.ts with a body that is one shape string and nowhere to put a value; the prompt tells it it is Bosly and forbids sending the user to other software. The cap is 20 calls a month on User.llmCallsThisMonth with a lazy month reset, and a deterministic or cached answer never touches it. The middleware no longer redirects /api/* to /signin — an unauthenticated fetch got 303 and an HTML page.  /api/chat is deterministic only; the saved-answer cache and the capped LLM are the next build on this route. Includes the monthly LLM cap (count calls, not questions — a deterministic answer costs nothing) and a log of the questions that reach the model, so common ones become workflows. The privacy sentence changes in the same commit that connects it.

[ ] gov.checks_name_behaviour_not_paths — FOUND 15 Nov. Six checks went red or silent in one week because their subject moved: a route directory renamed, two routes deleted, a component split, a doc comment naming a URL. Each fix was right, and the pattern is the design — a check that hardcodes a path or a file name dies when the code moves. THE QUESTION: which checks can assert behaviour through the app's own interfaces (a route's response, a component's output) rather than by grepping a file that may not be there tomorrow? THE WORK: a pass over checks/ classifying each as behaviour, path, or prose, and rewriting the path ones that can be behaviour. PROGRESS 10 Dec (q46-gov): the three executive_proxy checks guarded a route that is gone; retired to checks/_retired (Jamie, Q8). New check gov.manifest_runs_live_checks fails when a manifest check names an Accord route file that does not exist.

[x] ops.audit_the_footer_links_against_the_code — DONE 16 Nov. All six named errors fixed: name/hashed password and hosting providers in a001819; 'task lists' removed; the cookie table rewritten from the code — it listed two cookies that were not cookies (bosly_tracking is localStorage, bosly_analytics_consent never existed) and missed oauth_state; the two durations now match setSession's one day. The Safety and FAQ pages were rewritten earlier. REMAINING HABIT: a page that restates a mechanism will drift again — see gov.a_page_that_restates_a_mechanism_drifts.

[ ] gov.a_page_that_restates_a_mechanism_drifts — FOUND 16 Nov. Four times this week a page described something that was not there: nine pills, a duress phrase, a recovery phrase at signup, two cookies that were not cookies. THE CHECK: every cookie name in a legal page appears in app/ or lib/ as a set() call; every duration matches the constant it comes from; and no page names a feature that no workflow or route implements. PROGRESS 9 Dec (q32): fewer-doors checks every cookie the privacy page names is set in the code.

[x] accord.trust_pages_true — DONE 16 Dec (q108, QUEUE-24). Every claim on the public pages, llms.txt and in the app was read against the code (LAUNCH-AUDIT.md part 1b) and the false ones rewritten. Test words-match-the-app. Was: FOUND 26 Oct (renamed 3 Dec from accord.client_side_calendar_join, a duplicate id). The four pages a customer can check you against — Privacy, Terms, Safety, Support — must be true line by line, and the first pass through Privacy found six errors: 'name and hashed password' (signup collects no name and a link signup has no password), 'task lists' (Tasks is not a pill), 'hosting providers: cloud infrastructure providers' (the box is self-hosted, and §10 says so), 'bosly_uid: 1 year' and 'bosly_session: Session' (both are 24 hours in setSession), and 'session data: 14 days of inactivity' (24 hours). None was a copywriter's mistake; each was true when written. THE AUDIT: for every factual sentence on the four pages, point at the code or a mechanism that makes it true; where there is none, cut it or qualify it. Support has no claims and is done. Safety is rewritten and true except the encryption, which is conditional and stated as such. Privacy and Terms are part-audited: §4 (AI) and §5 (sharing) are true today and §4 changes the day the product chat calls an LLM. WHEN: before launch, and again in the same commit that connects the product chat to a model — because that commit changes §4, and a privacy page that is one deploy behind is the exact failure this week was about. THE CHECK: no page states a cookie duration, a retention period, or an encryption property that the code does not have; where it can, it reads the value from the code rather than restating it. PROGRESS 10 Dec (q42): Privacy no longer says invoices are kept 7 years; deleting an account deletes them, so it says that, and to download them first. PROGRESS 10 Dec (q54): feedback no longer stores an address, so Privacy saying an IP is used for rate limiting and security is true of the feedback log too; test feedback-stores-no-address. PROGRESS 11 Dec (q69): Privacy section 4 and the FAQ say names, email addresses, sums of money, dates and numbers are swapped for placeholders in the browser and put back there, and that up to six earlier messages go with a question.

[x] accord.the_password_is_the_gate — DONE 15 Nov. A product user turns on encryption from Settings → Security → 'Ready to start', which runs the ceremony at /settings/encrypt: a password (PUT /api/user/password), then the 24-word phrase. The key is stored under the account's cuid, the provider reads it back, and the invoice editor encrypts on save. Recovery is the PIN (or the phrase) via EncryptionReminder, which is now shown to anyone with a server backup and no browser key — setup stays founder-only, recovery does not. Sign-out no longer clears the keystore: signing out is not forgetting the key, and 'Forget this device' is an explicit action. KNOWN BUGS FOUND ON THE WAY, still open: the ceremony's password step returns 409 when a password already exists, so a half-set-up user cannot re-run it; the site still says 'encrypted' where a state should be named (ops.audit_the_footer_links); and the doc's own numbers need the same pass.

[x] accord.ceremony_password_step_409 — DONE 16 Nov. /api/auth/me reports hasPassword; the ceremony starts at the disclaimer and its intro button says Continue when one exists. The ceremony's password step calls PUT /api/user/password without a current password. If the account already has one — a user who set a password and abandoned the ceremony, or one whose browser key was lost — the route returns 409 current_required and the ceremony stops at the first screen. THE FIX: /api/auth/me reports whether a password exists, and the ceremony skips the step when it does, going straight to the disclaimer. THE CHECK: a user with a password and no browser key can reach 'complete' again.

[x] accord.sign_out_is_not_forget_the_key — DONE 15 Nov, recorded so it is not undone. Sign-out called clearKeystore, so every sign-out destroyed the encryption key and a product user's encrypted invoices became unreadable after an ordinary sign-in. The key is durable and device-bound; sign-out clears the session, and 'Forget this device' in the security tab is the explicit action. check: gov.accord_vault_and_encryption_invariants covers the provider; nothing yet asserts that sign-out does not clear the keystore.

[x] accord.the_browser_fills_the_money_answers — DONE 16 Nov. who-owes-me and how-much-owed both return needsKey with a count; ProductChat decrypts the unpaid invoices with decryptFromServer and answers with names-and-total or total-only, depending on what was asked. Proved: 'who owes me money' → 'Dave — £27.60 outstanding across 1 invoice'; 'how much am I owed' → '£27.60 outstanding across 1 invoice'. Without a key the count stands. The server never sees an amount.  who-owes-me now returns needsKey beside the count; ProductChat decrypts the unpaid invoices with decryptFromServer and replaces the sentence with names and a total — proved: 'Dave — £27.60 outstanding across 1 invoice'. Without a key the count stands. REMAINING: the same fill for how-much-am-I-owed and what-did-I-earn-last-month, which are the same build with a different filter.  Three workflows return a count and a marker because the amounts are inside encryptedData: who owes you money, how much am I owed, what did I earn. THE BUILD: the workflow returns needsKey with the count; ProductChat sees it, asks the vault for the key, decrypts the rows and replaces the sentence with the total; without a key the count stands and the sentence says 'open Finance to see who and how much'. The same pattern as the rest of the app — the best answer if the key is there, an honest answer if it isn't. THE CHECK: a user with a key never sees the count-only sentence.

[ ] accord.the_question_log_is_the_backlog — FOUND 16 Nov. data/llm-questions.jsonl records every shape that reached the model. Read it weekly; write the top three as workflows; the model's share falls. The first entry closed this way was 'how many invoices do I have for this month', which became invoice-count. Seven workflows now exist. THE RULE: a question the model answers is a workflow not yet written, and the log is the only honest roadmap because it is what people typed.

[x] accord.the_first_action — DONE 16 Nov. The chat finds the invoice, asks which one, builds the draft in the browser, takes a revision, shows it again, queues it in the outbox with a one-minute delay and a cancel, and the cron attaches the PDF and sends. Proved: 'can you invoice Dave?' → confirm → draft → 'take out green gayte .co and end with Many thanks Jamie' → revised → 'yes send' → queued → [cron/outbox] sent. The model saw only text; the server never saw Dave, the amount or the PDF. KNOWN: an invoice with no client email says so rather than sending; the outbox holds the PDF for a minute.

[x] accord.the_signature_is_the_users — SUPERSEDED 16 Nov. The draft and the send already append branding: lib/email/sendMail.ts:77-82 builds a signature from s.branding (businessName, businessEmail, phone), and app/api/inbox/messages/reply/route.ts:36-57 does the same for replies. A second preference would duplicate a mechanism that exists. Kept for the record.

[x] accord.the_engine_knows_the_business — DONE 16 Nov. Sixteen workflows. The second batch added money-this-month, invoice-status, next-appointment and invoiced-last-month, all metadata-only, classified specific-before-general so 'how many invoices last month' gets the month in its answer. docs/manual-test.md is tracked and names the five failures this week produced, so the walk survives the session.

[x] ops.the_consent_banner_is_gone — DONE 17 Nov. The banner asked about usage tracking and marketing attribution, both archived; the only tracking left is the AI-call cap, which is billing. It also appeared every time because two copies of the component wrote the same cookie-consent key. Deleted both copies, the key, the lib/tracking.ts writer, and the two privacy rows that named them. Evidence: commit d841079, 5 files, 293 deletions, and a clean npx tsc --noEmit.

[x] accord.the_email_failure_says_what_to_fix — DONE 30 Nov (a6137a7). plainSendError gives a sentence and a short code (EAUTH, ECONNECTION, RCPT_nnn...), not the plan names: lib/invoices/sendFailure.ts:72; used by invoice send, Inbox reply and the outbox. Was: FOUND 21 Nov. The invoice send returned 'Invalid login: 535 Authentication credentials invalid' to the founder, who had no idea what it meant and changed nothing. A user should never see an SMTP code. THE FIX: catch the send error, log the raw message, return a stable code (email_auth_failed, email_unreachable, email_sender_rejected, email_failed); the UI maps the code to one sentence that names the action. THE CHECK: a failed send returns a code, not a raw error string, and the UI shows no SMTP number.

[ ] ops.the_action_call_sites_fire — PART DONE 21 Nov. invoice_sent fires and is proven by one row: event invoice_sent, tool bosly, metadata {pill: finance}. The pattern is set: after the action succeeds, void prisma.analyticsEvent.create, tool bosly, metadata pill, never awaited. REMAINING: 26 call sites, mapping in this item. THE CHECK: a sent invoice records invoice_sent once — met. The catalogue's 27 actions are accepted by the allow-list but nothing fires them. Each is a one-line analytics call at its route, tool: "bosly", event from the catalogue. No decisions left; mechanical. THE CHECK: a sent invoice records invoice_sent once. THE MAPPING: finance → transaction_added, transaction_imported, receipt_uploaded, statement_parsed, category_set, tax_position_viewed, invoice_created, invoice_sent, invoice_marked_paid, invoice_feedback; contacts → contact_created, contact_updated, contact_enriched; calendar → event_created, event_updated, event_deleted, ics_imported; inbox → email_read, email_reply_sent, email_deleted; active → card_created, card_completed. Each call carries metadata: { pill: "<pill>" }; "is the pill used" is the count of its actions, not a view. NOT TRACKED: health, dataHealth, invoiceAnalytics — no actions, render only when expanded; auth, billing and internal routes — not product signals. PROGRESS 9 Dec (q28): 21 actions fire through lib/analytics/trackAction.ts (event, tool bosly, pill; never who; never awaited); test action-events-fire. LEFT: category_set (decision: fire from the browser or drop it). PROGRESS 10 Dec (q40): category_set dropped from the catalogue (Jamie, Q1: the server cannot see a category change); tax_position_viewed removed with the finance tax-position and overview routes (Q5), which no screen called; test unused-finance-routes-gone.

[ ] ops.feature_usage_is_anonymous — PART DONE 18 Nov. THE TABLE WAS ALREADY THERE. AnalyticsEvent has no userId; product events go in it under tool: "bosly", kept separate from the invoice-generator funnel by the tool column. No FeatureUsage table was built — a second mechanism for the same job. Evidence: d106a9f (pill filter + tool bosly), d03fa17 (allow-list: the catalogue's actions and the five chat outcomes), ab4ba2c (five chat calls, prisma, best-effort). REMAINING: the 27 action call sites fire nothing yet — the mechanism is proven by one real chat_llm row; the pill-open fetch could never fire (pills render in sequence, nothing opens one) and is removed. THE PRIVACY PAGE then says usage is counted anonymously under tool bosly. DECIDED 10 Dec (Jamie, Q2): pill open/close pings keep the user id for now; the privacy page says so.
[x] ops.usage_is_anonymous — SUPERSEDED 18 Nov by ops.feature_usage_is_anonymous. The plan proposed splitting UsageTracking; the code already had AnalyticsEvent, anonymous, under tool bosly. Kept for the record: the cap is per-user by necessity and the analytics must not be.
[ ] ops.the_legal_check_is_built — FOUND 23 Nov. The legal pages are true as of 39f7c9c; nothing keeps them true as the code moves. THE DESIGN, fixed so the build has no decisions left. (1) lib/legal.ts exports the facts: cookies and their durations, sessionDuration, hosting ('self-hosted'), the five pills, retentionClaims (empty — no unbacked number is allowed), encryptionStates. (2) checks/legal_pages_are_true.ts asserts, for each of privacy, terms, safety, support: no retention number (\d+ days|months|years) outside retentionClaims; no 'cloud infrastructure' claim; cookie names subset of LEGAL.cookies with matching durations; sessionDuration equals setSession's maxAge read from lib/session.ts; pill names subset of LEGAL.pills. (3) Assert behaviour, not paths — read the page's data source, not a grepped .tsx that can move (gov.checks_name_behaviour_not_paths). (4) Wire into .git/hooks/pre-commit beside the existing checks. THE CHECK: the check fails on today's pre-39f7c9c page and passes on the current one — prove it by running it against git show 256bbcb:privacy/page.tsx. PROGRESS 10 Dec (q42): the retention part. Privacy says invoices are deleted with the account (Jamie, Q9), and test retention-claims-backed allows no keeping period on the four pages that the code does not set (today only the 30-day session). LEFT: cookies, hosting, pills, lib/legal.ts.

[x] ops.the_footer_is_true_line_by_line — DONE 23 Nov. 39f7c9c. Five claims the live privacy page stated and the code did not back are fixed: §5 cloud hosting → self-hosted (matches §10), 'tasks' dropped (not a pill), logs '90 days purged' → no number (no purge job), usage '12 months deleted' → no number (never purged), backups '30 days deleted' → no number (no purge job). The bosly_tracking and cookie-consent rows were already gone with the banner. CCPA and PIPEDA stay: UK first, then the world, and the sections already say 'if you are a California resident'. 7b2558f fixed the
cookie table and half of §5. The live privacy page still states five
things the code does not do. THE FIXES, ready to apply: (1) §5 line 60
"Cloud infrastructure providers" contradicts §10 and Safety, which both
say self-hosted — match §10. (2) §7 "Log files: 90 days automatically
purged" — no purge job exists (no scripts/, no cron) — cut the number,
state logs are kept for security and debugging, not profiling. (3) §7
"Usage tracking: 12 months" — UsageTracking is never purged — cut the
number; this is the item ops.usage_is_anonymous writes the real sentence
for. (4) §6 bosly_tracking "30 days" — lib/tracking.ts sets it with no
TTL — say "Until you clear it". (5) §7 "Contacts, cards, and tasks" —
tasks is not a pill — drop it. THE CHECK: no legal page states a
retention period, a cookie duration, or a hosting claim the code does not
have.

[ ] ops.read_the_question_log_weekly — FOUND 16 Nov. data/llm-questions.jsonl records every shape that reached the model. Every entry is a phrase the engine could not read, in the user's own words. THE ROUTINE: read it weekly, add the top three to classify.ts and the workflow catalogue, and the model's share falls. The first entry closed this way was invoice-count. THE CHECK: the log is non-empty and the count of engine answers is rising.

[ ] accord.client_side_calendar_join — FOUND 26 Oct. The shape is
    already in read_accord: dates, times, contactId, isAllDay, source.
    The content is in encryptedData, client-side. The app holds the
    key: it can decrypt and match titles to the shape the butler
    returns, so the user sees "3 events with Cafe Corner" while the
    model sees only the skeleton. LLM conductor, browser executor. The
    UI build that uses it.


[x] accord.onboarding_state_write_dead — FOUND 26 Oct. DONE 13 Nov: the write path is GET /api/auth/login. A successful link click sets onboardingComplete: true and emailVerified: true on the row in the same update that nulls the token. onboardingStep remains dead; it is deleted by accord.retire_signup_ceremony, not here. onboardingStep
    and onboardingComplete are read in three places (auth/signin/route.ts
    :52, user/route.ts:21, user/route.ts:104) and written in none. Every
    user's values are empty/false, the founder's included. A branch on a
    field that is always false is a lie in the control flow. Symptom:
    user girosprodromos@gmail.com signed up 22 Oct 18:51, updatedAt 18:52,
    and the app cannot say whether they explored or stalled, because the
    field that would show it has never been written. Fix is open: wire the
    writes, or retire the fields and the reads that trust them.
    PART DONE 8 Nov: decision is wire. The client tracks pill usage in localStorage only; no server route receives a step, so onboardingStep/onboardingComplete stay unwritten. STILL OPEN: add a server write path that sets them at the step-complete moment (analytics/track already accepts onboarding_step_completed as an event — the user field is separate).
    FACT 13 Nov: onboardingStep is read nowhere and written nowhere (grep app/ lib/ returns nothing); onboardingComplete is read in three places and written only by PUT /api/user. So the title is half wrong — one column is dead, the other is written but never at sign-in. The link build writes onboardingComplete on first successful sign-in; onboardingStep is left for the retire-signup-ceremony item to delete or explain.


[x] gov.activity_event_write_dead — FOUND 26 Oct. ActivityEvent has a
    model and a route (app/api/activity/log/route.ts) and zero rows ever.
    ActivityLog, meanwhile, records exactly one action: chat_interaction
    (41 rows), so it is a chat counter, not a general activity log. The
    app has no record of non-chat actions — calendar, contacts, onboarding
    — for any user. A check that "if an activity route exists, it writes"
    would catch this class.
    CLOSED 8 Nov: retired. The route never awaited and returned {logged:true} on failure; logActivity had zero callers. Both files deleted (backed up in scratch/accord-retired-20261108/), tsc clean. ActivityEvent model remains, marked unused — drop in the next migration.


[x] gov.no_general_activity_record — FOUND 26 Oct. The three write-dead
    findings above share a shape: the app's own record of what a user did
    is absent. Not a defect in one route, a gap in the system: "are they
    using the app?" has no system that can answer it. This item exists so
    the question is not lost; it may resolve into the two above, or into
    a small purpose-built record. Do not build until the wire-vs-retire
    call on onboarding_state is made.
    CLOSED 8 Nov: resolved. The general recorder exists — app/api/analytics/track/route.ts, with a real vocabulary (page_view, invoice_created, contact_created, onboarding_step_completed, …) and a rate limit. The gap was that activity/log was mistaken for it. ActivityEvent retires; analytics/track is the record.


[ ] [LIVE] accord.vault_managed_split — BUILT 21 Oct. The data
    model and read path for the two products.

    User.managedById (self-relation): set means a managed instance,
    null means a vault. It records WHO manages the instance — the
    question the transparency statement must answer — rather than a
    boolean mode.

    ProductToggle: userId, product, enabled, enabledAt, enabledBy,
    notes. No price column; the price is per client and lives in the
    notes.

    lib/managed.ts: isManaged, hasProduct, productsFor.
    GET /api/account/mode returns the mode, the manager, and the
    products switched on.

    Verified: the founder is managed, the manager is named, and the
    Executive toggle is on; a user without managedById returns
    'vault' with no products.

    THE RIGHT TO LEAVE — BUILT 21 Oct: POST
    /api/account/revoke-managed sets managedById to null and deletes
    every ProductToggle row, in a transaction. The instance becomes
    a vault. Idempotent. Verified: revoke returns
    {ok:true,mode:'vault',revoked:true}, the user's toggles go to 0,
    and GET /api/account/mode returns mode 'vault'. This is the
    action that makes the transparency statement true.

    THE SETTINGS UI — BUILT 21 Oct. The Instance pill at the top of
    Settings. Vault: one line and a 'Grant Bosly Ltd access' button.
    Managed: names the manager as Bosly Ltd, lists the products, and
    offers 'Remove Bosly Ltd's access' with the full confirmation.

    THE LOCK — BUILT 21 Oct. 'This cannot be undone by Bosly' is a
    database rule. User.managedRevokedAt is set when the client
    revokes. While set, set-managed.sql reports UPDATE 0 and Bosly
    cannot re-attach. Verified: after a revoke, UPDATE 0 and toggles
    0; the revoke route is idempotent (already: true).

    THE GRANT — BUILT 21 Oct. The mirror of the revoke, in the same
    pill: vault shows 'Grant Bosly Ltd access'. POST
    /api/account/grant-managed attaches Bosly Ltd to the caller's own
    instance, clears the revoke, and switches the Executive back on,
    in one transaction. Verified by button: vault -> grant -> managed
    with the Executive listed; managed -> remove -> vault with the
    grant button back.

    NOT YET: an invite link so a *client* can attach Bosly without the
    client being the founder, the two privacy statements per mode, the
    toggle management for products beyond the Executive, and the
    pricing-per-client record.

    THE THIRD PRODUCT — accord.founder (DECIDED 23 Oct). The founder's
    instance. It is a managed instance with User.isFounder true, and
    it is the only instance whose Executive has the Custodian's build
    tools. Vault and manage are unchanged; founder is the founder's
    own, not for sale. The gate is isFounder.


[ ] [LIVE] accord.executive_unattended_loop — DECIDED 22 Oct. The
    last rung. The Executive running "work this week's list" without
    the founder in the chat. Not a new tool, not a new model: a
    trigger, a door, and a delivery.

    THE DOOR: a route or script that runs the same tool loop the
    chat runs, callable without a conversation. The same tools, the
    same guard, no chat window.

    THE TRIGGER: a new ranked CSV (the pickup already watches for
    it), or a cron tick. The work arrives; the loop runs.

    THE DELIVERY: send_draft_to_me emails the drafts to the
    founder's phone. He reads them, approves, sends.

    THE GUARD, UNCHANGED: the loop DRAFTS and DELIVERS TO THE
    FOUNDER ONLY. It never sends to a client. send_email still
    requires confirmed=true and an explicit yes. The toggle is
    still the guard; the loop does not bypass it.

    WHY IT IS THE LAST RUNG, NOT THE NEXT: it depends on every rung
    under it being trustworthy. An unattended loop on an unproven
    Executive is a machine that does the wrong thing while the
    founder is asleep. The checks, the toggle guard, the capsule —
    those are what make the loop safe to build, not a substitute
    for it.

    THE ORDER, AND WHY IT MATTERS:
      Now:      the Executive's loose ends, then the consultancy
                page.
      After:    the loop's door.
      Then:     the trigger.
      January:  the founder wakes Monday, the drafts are on the
                phone, he approves and sends.

    The unattended loop is AFTER the loose ends and the page. Not
    before. A loop that runs on an unproven Executive is the thing
    that makes January fail quietly.

    NOT YET: the door, the trigger, the delivery test.


[x] [LIVE] ops.priority_to_january — DECIDED 21 Oct. SUPERSEDED by
    ops.plan_to_january_v2 (23 Oct). Kept for the record; where they
    differ, v2 wins.

    The split works for the founder; it does not need to work for a
    client until January. The work now is the things that earn.

    ORDER:
      1. The Executive working for the founder — the model call out
         of /api/chat, client-side via a proxy; the calendar and
         inbox read and decrypted in the browser.
      2. The AI receptionist — the first client product.
      3. The consultancy page — one page, through Claude, shipped.

    DEFERRED TO DECEMBER (not bugs, not forgotten):
      - the two privacy statements per mode
      - the client-attach flow (Bosly attaches a real client)
      - toggles beyond the Executive
      - the pricing-per-client record
      - the invite link for a client to attach Bosly


[ ] [LIVE] accord.executive_state_now — RECORDED 21 Oct. HISTORICAL:
    this is what the Executive was at the close of 21 Oct. The ladder
    since built (A-D, accord.learned_answer_cache) and the front door
    (gov.custodian_front_door, 23 Oct) supersede the 'next build'
    below. Kept for the record.

    What the Executive actually is, for the founder, at the close of
    21 Oct.

    TOOLS (14, all in routers/tools.py on the Gov side):
      append_plan_entry, save_memory, read_file, run_check
      save_thing, read_thing, find_things, link_things
      draft_email, send_draft_to_me, run_lead_scout, send_email
      read_leads, ecosystem_state

    ECOSYSTEM SECTIONS THAT WORK: plan, things, scout, capsules.
    The accord section says 'not yet — needs the session token'.

    WHAT IT CAN DO FOR THE FOUNDER: hold the business memory; read
    the plan, the scout, the capsules; find leads, draft outreach,
    send drafts to the phone, send guarded emails; run the county
    scout. The pickup notices a new sweep.

    WHAT IT CANNOT DO: see the founder's calendar or inbox; reason
    in Accord (/api/chat is a deterministic router, not an LLM);
    work while the founder is away; listen to a call.

    THE NEXT BUILD, and it is one piece: the client-side Executive
    in Accord. /api/executive/proxy for the model call; a browser
    reader for calendar and inbox that decrypts encryptedData with
    the session key; the chat gains a mode when the Executive is on.

    WHAT WAS FOUND: the calendar route returns encryptedData as
    JSON, undecrypted, alongside plaintext title and startTime. The
    browser can decrypt it; the server never does. encryptedData
    exists on twelve models. So the client-side Executive is
    buildable, and the calendar's plaintext titles are the one
    caveat worth stating.


[ ] [LIVE] gov.custodian_front_door — DECIDED 23 Oct. One Executive,
    two rooms, one front door.

    THE FRONT DOOR: the founder talks to the Custodian Executive.
    It is the server screen, the room the founder walks into. It
    holds the plan, the memory, the checks, and the build tools.
    It is where the work happens.

    BEHIND IT, THE OTHER ROOMS:
      ACCORD MANAGED — the business room. Invoices, emails, the
        calendar, the day-to-day. It runs the founder's business.
      BOSLY KEEP — the personal portfolio. Personal, not a product.
      THE SCOUT — the county sweep, the ranked shortlist.
      THE CONSULTANCY — the front door at bosley.app/consulting.

    THE CUSTODIAN TALKS TO ACCORD ON THE FOUNDER'S BEHALF. The
    founder asks once, in one conversation. "Have I forgotten an
    invoice?" — the Custodian asks Accord, gets the answer, tells
    the founder, and acts on a yes. One voice, two rooms, no
    tab-switching. That is what makes it a butler rather than two
    assistants.

    THE GUARD IS UNCHANGED. The Custodian's trust contract binds it:
    nothing changes without explicit consent; consent is
    per-action. The Accord Executive's vault/managed toggle and the
    proxy's guards are unchanged. The front door is a conversation,
    not a new permission.

    THE TOOLS DIFFER BY ROOM. Accord's tools: business work —
    leads, drafts, briefings. The Custodian's tools: build work —
    the plan, the repo, patches, checks, the ecosystem reader.
    Same assistant, same memory, same plan, same guards. Different
    tools because the work is different.

    WHY IT IS SERVER-SIDE. The build room is plaintext, on the
    machine the founder controls. The repo, the plan, the checks,
    the memory — all server-side by design. The Accord room is
    encrypted and client-side. Two security models, one assistant,
    one front door.

    THE NOTE: the founder's own Accord is a managed instance,
    managed by Bosly Ltd. The Custodian room is developer-only, for
    the founder. Nothing in this entry changes the client model or
    the vault/managed split; it records where the founder sits.

    THE PRODUCT IS THE TEMPLATE. What is built for the founder is
    the working version. The client version is the same butler,
    tuned to their business, with their toggles. Every rough edge
    sanded off is a rough edge the client version does not have.

    THE ROOM: the Custodian Executive lives in Accord.founder — the
    founder's managed instance, with isFounder true. Reached through
    the terminal today, and through the founder's Accord tomorrow. A
    client's manage never has it.

    THE NAMES: the butler is the assistant — the Executive and the
    Custodian, together. The Executive is the acting half (judgment,
    action, the conversation). The Custodian is the restraining half
    (the checks, the plan, the memory). The Copilot is the tool — the
    build hands, run inside the Custodian. Accord.founder is the app's
    door to the digital butler. The UI butler is the laptop's door to
    the digital butler.


[ ] [LIVE] gov.founder_door — BUILT 23 Oct. The founder's chat
    reaches the Custodian. The door is open and proven.

    WHAT IT IS: POST /api/executive/founder — gated by User.isFounder,
    then calling the Copilot's /api/chat (localhost:3102), which runs
    the tool loop (routers/tool_loop.py, run_with_tools). The founder
    talks to the Executive in Accord.founder; the Executive reaches the
    Copilot's tools; the founder never touches the Copilot directly.

    THE CHAT BRANCH: ChatDrawer reads /api/account/mode (isFounder).
    For the founder, the message goes to the door FIRST and returns;
    /api/chat, the proxy and the cache are the business door and are
    unchanged. Two doors, two routers: the founder's is the Copilot;
    the business's is /api/chat.

    THE BUG AND THE FIX: the first attempt put the founder branch
    inside the unknownIntent check, after /api/chat. The deterministic
    router answered 'what's on the plan?' with 'nothing scheduled for
    that period', and the door was never reached. The fix was the
    order: the founder's message goes to the door first. The order is
    the architecture.

    THE GATE: gov.founder_gate — the route calls isFounder, returns
    founder_only for a non-founder, and reaches the Copilot. A
    client's manage never has isFounder true, so a client never
    reaches the Copilot's tools through this door.

    PROVEN 23 Oct: 'What's on the plan?' in Accord.founder returned
    the plan's actual content — 15 in-progress items, the right ones,
    with the right statuses. The Copilot read the plan; the door
    returned it; the chat showed it. No /api/chat, no proxy, no cache.

    THE ACCORD READER — BUILT 23 Oct (02a1184). read_accord reads the
    founder's Accord through the app's routes: the calendar, the mode,
    and the sections to come (invoices, finance). The token is the
    butler's key, and it lives where the loop runs.
    WHAT IS NOT YET: the invoices and finance sections of read_accord,
    and the Keep reader (Keep's fix list as a tool).

    THE BUTLER'S TOOLS: the build tools (plan, repo, checks, patch,
    scout) and the business tools (read_accord: calendar, invoices,
    mode) are in ONE loop. The model picks by what you ask. The app
    and the UI butler are the same butler; the message decides the
    tool. read_accord reads the founder's Accord through the app's
    routes, with the butler's token — the founder's key, narrow.
    PROVEN 23 Oct: 'what is on my calendar this week?' ran read_accord
    through the butler and returned the calendar.


[x] [LIVE] ops.butler_test_day — DECIDED 23 Oct. Tomorrow: test the
    app butler and the UI butler, and build a few small items.

    THE TEST: ask the butler the real questions, in both doors — the
    calendar, the plan, the invoices, a scout run. Note what it does
    and what it misses. The test is the proof, and the gaps are the
    next builds.

    THE SMALL BUILDS: the invoices and finance sections of read_accord;
    a tool description pass (so the model picks better); one small
    thing from the rough-edges list. Built WITH the butler, as the
    loop intends.

    NOT YET: the Keep reader, the UI butler's full screen, the feed.


[ ] [LIVE] gov.prompt_caching — FOUND 23 Oct. The stable prefix, the
    cost lever.

    WHAT IT IS: the butler's request sends the same stable context on
    every call — the system prompt, the tool definitions, the plan,
    the memory. Anthropic prompt caching reads that prefix at ~10% of
    normal input price; a cache write is ~1.25x, a cache read ~0.1x.
    The cache is the reduction; the prompt cache is the lever.

    THE CONSTRAINT: the cached prefix must be byte-for-byte identical
    between requests. Stable content first, dynamic content after.

    NOT YET: the cache_control directive in the butler's request; the
    measurement (tokens before and after).


[ ] [LIVE] gov.butler_rough_edges — FOUND 23 Oct. The list, named,
    not built.

    - read_accord: the invoices and finance sections.
    - The tool descriptions: clear enough that the model picks right.
    - The Keep reader: Keep's fix list as a tool.
    - The UI butler's full screen: the readers, the tool calls shown.
    - The client's manage tools: later, adapted.
    - gov.evolve_loop_feed: the feed that turns questions into builds.

    The test day names which of these the butler asks for first.

    TESTED 24 Oct (both doors). WORKED: the plan (read_file, accurate),
    the calendar (read_accord, empty but honest), the Keep list (the
    plan's items). FOUND:
      - read_accord("invoices") returns invalid JSON ("Expecting value:
        line 1 column 1"). The path is wrong (the route is likely not
        /api/invoices) or the route returns a 401/HTML; the tool does
        not parse the error, so the butler cannot say why.
      - finance: the same broken path; "how much did I make" fails the
        same way. Needs its own route.
      - the scout: lead_scout rejects --category/--area; the script's
        usage is [--config] [--retry]. A CLI mismatch.
      - THE BUTLER CANNOT WRITE CODE. The Copilot's tools are read_file,
        run_check, append_plan_entry, save_memory — no patch/write. So
        "add the invoices section" cannot be done by the butler. This is
        the biggest gap: the loop that builds the butler needs a write.
      - read_accord has no period: "next week" cannot be read; the butler
        asked which week, honestly, but the tool cannot answer.
    The butler's honesty is a feature: every failure was reported as a
    failure, never as a zero. The gaps are named, not guessed.

    CLOSED 24 Oct: the invoices path (the middleware redirected the
    butler's token — the token branch lets it through); the tool's
    honesty (status and content-type, never a parse error); finance
    (removed — encrypted client-side; the butler says ask in Accord,
    where the session has the key); the scout (the tool writes a
    one-area config, runs --config, filters the CSV; timeout 300s;
    countrycodes=gb so NE46 is Hexham, not Nebraska). The scout found
    Overpass down on the retry; the tool refused the bad CSV and set a
    retry marker.

    STILL OPEN: read_accord has no period — "next week" cannot be read.
    The calendar path needs ?from=...&to=...


    THE RELATION TO THE LOOP: accord.executive_unattended_loop is
    the Executive's door, unattended. The Custodian room is the
    founder's door, attended. Different doors, different guards.


[ ] [LIVE] ops.plan_to_january_v2 — DECIDED 23 Oct. The order to
    January, refined. This supersedes the ORDER in
    ops.priority_to_january; the old entry stays for the record.
    Where they differ, v2 wins.

    NOW (late October) — the Accord Executive's loose ends, then
      the tool loop in the proxy. One day for the loop: the loop
      exists; it is a port, not a build.

    NEXT (November) — the Custodian room. A usable chat, the full
      tool set, the room view. This is the build that removes the
      bottleneck: the founder talks to the Custodian, the Custodian
      builds and tests and reports. A week or more, because UI is
      where estimates slip.

    THEN (late November to early December) — the receptionist, the
      Keep fixes, the consultancy page. Built WITH the Custodian
      Executive rather than by hand. This is where the time saved
      starts to pay back.

    DECEMBER — not idle. The Custodian Executive does the heavy
      lifting: the scout runs, drafts are reviewed, the pitch is
      refined. The founder uses the machine rather than building
      it. A light rhythm, one or two sessions a week. Rest, not
      dormant.

    JANUARY — the wave. 15 contacts a week from the scout. The
      Custodian drafts, the founder approves. A paying client at
      the end of January is a good outcome, not a slow one. The
      reply comes mid-January; the contract after that.

    FEBRUARY ONWARD — the butler assembles, room by room. The
      client version is the same butler with different keys.

    THE PRODUCT IS THE TEMPLATE. The founder's own business is the
    proving ground. What is built for the founder is the working
    version; the client version is the same, tuned.


================================================================
WHAT BOSLY GOV IS
================================================================

Bosly Gov is the custodian of the integrity of two production apps:
Bosly Accord and Bosly Keep. It exists so the founder can spend 30–60
minutes a day on maintenance rather than hours hunting for bugs.

Its job is to:

- Verify the constitution is being kept (encryption, privacy, ethical
  exclusion, crypto posture)
- Catch silent failures before users do
- Hold the whole picture
- Report only when something is wrong
- Document everything it does
- Evolve with the system
- Reduce its reliance on external LLMs over time

================================================================
THE TRUST CONTRACT
================================================================

Bosly Gov's relationship with the founder is governed by a trust
contract. This is not a feature. It is the rule that shapes every
other rule.

1. Nothing changes without explicit consent. Gov may investigate,
   propose, and explain freely. Gov may not modify files, run
   migrations, restart services, delete data, or change configuration
   without explicit approval of that specific action.

2. Consent is per-action, not per-session.

3. Gov teaches while it works.

4. Gov reports its own behaviour, including uncertainty.

5. Gov cannot evolve itself without consent.

6. Everything is logged and reversible.

7. Uncertainty means stop and ask, never guess.

8. Gov is honest about what it can't do.

Trust is learned, not assumed. Gov earns it incrementally. The
founder's trust grows as demonstrations accumulate.

================================================================
THE PROBLEM BEING SOLVED
================================================================

Twelve-plus silent bugs have been found across both apps in the last
ten days. The code looked like it worked and didn't. Examples:

- GBp currency conversion valued UK stocks 100x too high
- Ethical score-drop sell path never fired
- navigator.serviceWorker.ready hung forever without a registered worker
- Client/server payload shape mismatch returned silent 400s
- Dead UI code with state and handlers but no JSX
- NEXT_PUBLIC_* referenced in client code but never in the build bundle

Manual testing doesn't scale. Both apps are too big for one person to
hold in their head.

================================================================
THE ARCHITECTURE
================================================================

Three layers:

1. Project-local invariant tests. Small, fast, deterministic. Live in
   each repo. Catch the bug classes that have actually happened.

2. Central orchestration in Gov. Schedules, runs, aggregates, reports,
   alerts. Does not duplicate tests.

3. Constitution checks. The highest-value promise checks: encryption,
   privacy, ethical exclusion, crypto posture, quantum readiness,
   consent gating.

================================================================
WHAT EXISTS TODAY (15 SEPTEMBER 2026)
================================================================

Bosly Keep:
- scripts/diagnostics/verify-*.ts — 6 scripts, ~44 tests
- scripts/run-tests.sh — runner, runs typecheck then verify scripts
- npm test gated into deploy:keep
- This is the reference implementation.

Bosly Accord:
- NO invariant tests exist.
- scripts/accord-test.ts — training/scenario simulator, NOT a test
  runner. Runs 50 iterations, generates test data, calls LLMs.
- scripts/e2e-full-test.ts — E2E suite, runs at 4am daily.

Bosly Gov:
- Command routing (health, diagnose, audit, evolve)
- Memory files per project
- Context orchestration
- NO dedicated check runner.

Cron jobs already running:
- sync-email every 10 minutes
- backup daily at 3:00am
- monitor daily at 3:15am
- e2e-full-test daily at 4:00am

Existing tooling on the server:
- /usr/local/bin/bosly-audit — 1000-line bash script, 15+ sections
  of infrastructure checks. Takes ~10 minutes. Not scheduled.
- /usr/local/bin/bosly-monitor — daily monitoring script.
- /usr/local/bin/bosly-diagnose-v5.py, bosly-health, bosly-evolve,
  and others — manual-only.

================================================================
THE ECOSYSTEM
================================================================

Five pieces. One shape. Written 9 Oct, because the shape is now
visible and a future session — or January-me, deep in consultancy
work — will not see it from the entries alone.

BOSLY — the app. Free tier for individuals, Accord paid tier for
  the full workspace. The product for ADHD brains running small
  businesses. Being refined, not rebuilt.

BOSLY KEEP — a sovereign ethical investment platform. Wealth that
  grows without costing the earth. £19.6k personal ISA today (Phase
  1), a corporate fund for Bosly Ltd next (Phase 2), open to others
  with FCA authorisation after that (Phase 3). Its own constitution
  — the Bosly Keep Trust. Its own mission: end financial exclusion,
  make capital access a right. The pension market is the stated
  destination. It funds Bosly; it is also its own thing.

THE WAITING WELL PAGE — a public resource for the UK neurodiverse
  community. Four pills, sourced and dated, self-checking. Free, no
  login. The community bridge.

THE CONSULTANCY — the income. Workflow audits and small automation
  builds for UK small businesses. Seven phases, January runway. The
  engine that funds the wait.

BUSINESS SETUPS — gated. The consultancy's output, generalised. The
  first hairdresser is an engagement; the second is a product. Built
  when a real client pays for one.

HOW THEY CONNECT:

  Social → Waiting Well (free help) → Bosly (the tool for the ADHD
  tax). The community route.

  Consultancy → real client needs → Business setups (the product
  generalises). The commercial route.

  Consultancy → income → funds the app while it grows.

  Bosly → runs the consultancy → proves it works in a second domain
  → makes it sellable to other businesses.

  Keep → personal and company wealth → funds more projects, and
  builds toward the pension market on its own terms.

THE SHAPE OF IT: five pieces, each feeding another. The consultancy
is the engine — it funds the wait and proves the product. The app is
the destination. The Waiting Well page is the conscience. Keep is
the fuel, and a destination of its own.

================================================================
PHASE 1 — BUILD THE PIPELINE
================================================================

Goal: prove the pipeline works end to end with one invariant check.
Then add more.


[ ] [LIVE] ops.jarvis — THE VISION. One voice across everything.
    Not a feature: the destination. The thing Bosly has been building
    towards for months, and the reason the ecosystem coheres.

    WHAT IT IS. A voice interface that reaches Bosly Accord, Bosly
    Keep, Bosly Gov, and the consultancy as one. You talk to it, and
    it answers from all of them.

      "What's going on today?" — it dips between Keep, Accord, Gov,
      and the consultancy, and tells you.

      "Help me build this." — it writes code alongside you.

      "Build a website for this client." — it does the demo.

      "Set up an AI receptionist for this hairdresser." — it
      configures the setup.

    THE INTERFACE, NOT A FEATURE. Today the five systems are separate
    surfaces. Jarvis is the thing that makes them one — a single way
    in, with everything behind it. That is the whole point.

    WHERE IT RUNS. A local voice assistant on the home server. Wake
    word, speech-to-text, an LLM with tools, text-to-speech. Local
    hardware, because the point is not to rely on external services
    for the core. Open-source starting points: fusion-runtime
    (self-hosted, sub-second latency on consumer hardware), jarvise
    (voice pipeline with RAG memory and tool calling).

    SHARED PIPELINE WITH THE PRODUCT. Jarvis and the AI receptionist
    are the same pipeline with different wrappers. Jarvis serves the
    founder and connects to the founder's systems. The receptionist
    serves a client and connects to theirs. Build Jarvis to learn the
    pipeline; sell the receptionist to learn the client-facing layer;
    self-host when the demand is proven. See ops.voice_infrastructure
    for the product side.

    WHY IT MATTERS. It reduces the build bottleneck — an assistant
    that can help build, and that queries the systems by voice. But
    it is bigger than that. It is the shape of the whole project:
    five things that are one thing, and a way to talk to all of it.

    Raised 10 Oct, rewritten 12 Oct as the vision rather than a
    gated feature. This is the destination; the product entries hang
    off it.


[ ] [GATED] ops.voice_infrastructure — The voice products. Two tiers
    sharing one pipeline, and a chief of staff as the destination.

    TIER ONE — THE AI RECEPTIONIST. Answers the phone when the
    founder cannot. First sentence always declares itself: "Hello,
    I'm the AI assistant for [name]. They're unable to take your
    call at the moment, but I can help." It asks the discovery
    questions, gathers details, books a call.

      The human fallback: if the caller says they don't want to talk
      to an AI, it says "Of course — I'll note that you called and
      they'll call you back." Then it takes the message and ends the
      call cleanly. This is the product working, not failing. Most
      AI receptionists fail because they have no exit.

      v1 uses a platform — Vapi (developer-first, bring-your-own LLM,
      $0.05/min platform fee), Retell (managed, $0.07-0.18/min
      all-in), or ElevenLabs Agents (best voice cloning, if the
      client wants their own voice). v2 self-hosted, once demand is
      proven. The differentiator is the Bosly integration: the call
      outcome lands in the workspace as a card or contact. No generic
      platform has that.

    TIER TWO — THE CHIEF OF STAFF. The destination for the product.
    Bosly with a phone line attached. It answers when the founder
    cannot, and it also:

      - Records and transcribes the calls the founder does take,
        with consent asked first. If the client says no, the AI
        switches off and the founder takes notes by hand. Not a
        degraded product — the honest one.
      - Briefs the founder before a call: who is this, what do they
        want, what's the history.
      - Sits in on the call, takes notes, summarises.
      - Keeps track of clients and context, so nothing is forgotten.

    What a busy professional pays an assistant £30k a year for. For a
    solo consultant, it is the difference between running one
    business and running three.

    THE FIRST CLIENT IS THE FOUNDER. Build the receptionist for the
    consultancy line. Use it daily. Test it ruthlessly — call it from
    a different phone, try to break it. Only then put it on the front
    door. A clunky AI receptionist on a consultancy that sells AI
    receptionists is the worst possible demo.

    THEN SELL IT. Same shape as accord.business_setups. Tier one is
    the entry product (£200-250/month). Tier two is the chief of
    staff, which sells to businesses with staff and process, not to
    sole traders. Likely priced per-seat, not flat — a two-chair
    salon and an eight-practitioner clinic are different businesses
    with the same software. Not decided yet.

    THE DEMO IS THE PRODUCT. When a client asks what it does, the
    answer is "call this number." Live, not a mock. One
    implementation per vertical — the hairdresser version is the
    same pipeline with different questions and a different voice.

    GATED on the first consultancy engagement that needs a voice
    receptionist, OR the home server upgrade. Do not build ahead of
    demand. Raised 10 Oct, expanded 12 Oct with the two-tier shape,
    the fallback, the consent rule, and the chief-of-staff
    destination.


[ ] [GATED] accord.business_setups — Bosly stays as it is: free
    tier, Accord paid tier, no architectural change. On top of that,
    consultancy engagements produce reusable setups — a bundle of
    modules and configuration that fits one kind of business, ready
    to switch on for the next client of that kind. The first
    hairdresser is an engagement. The second is a product.

    The pattern: a client needs something (an AI receptionist, a
    small-business accounting module, whatever their particular
    chaos is). It is built as a Bosly setup, generalised, and priced
    per month on top of Accord (e.g. receptionist GBP 200-250/month,
    accounting GBP 250-300/month). The first client funds the build;
    every subsequent client of that type is margin.

    Build the setup, not the bespoke. A one-off build pays once. A
    generalised setup, configured for the client, pays forever. This
    is the discipline that makes the consultancy scale.

    EVERY SETUP CARRIES A VALUE REPORT. Not an add-on — part of the
    product. The setup tracks what it delivered and reports it
    monthly, from the real numbers, never estimated:

      Hairdresser   calls answered, bookings made, revenue booked,
                    no-shows prevented
      Plumber       quotes sent, jobs won, time-to-quote, revenue
      Dentist       appointments booked, no-shows prevented,
                    reminders sent
      Any           hours saved, £ recovered

    It does three jobs. Retention — £350 in, £2,400 out, and the
    numbers argue for the renewal. Case studies — "this hairdresser
    recovered £X in three months" is the pitch for the next
    hairdresser, and it is true. And product development — if 40 of
    47 calls book for one client and 12 of 47 for another, the
    variation tells you what works.

    The report is honest by construction: every number comes from the
    system, not from a summary. A report that only ever says "great
    month" is a report the client stops reading.

    GATED on the first consultancy engagement that needs one. Do not
    build setups ahead of demand. When a real client of a given type
    pays, that is the signal to build their setup — and from then
    on, that vertical is switchable.

    Related: accord.spaces_encryption (shared workspaces for
    businesses and their employees). A business setup and a space
    are different things — a setup configures Bosly for a kind of
    business; a space lets a business's people share and work
    together. A client may want both. They are gated on the same
    demand.

    Raised 9 Oct.


[ ] [GATED] accord.spaces_encryption — UPDATE 3 Oct: the routes
    (app/api/spaces/**) are archived to legacy/api-dead-20261003/
    spaces/. They used three Prisma models (sharedSpace,
    spaceMember, sharedSpaceMember) that are not in
    schema.prisma, so they never compiled or ran — the directory
    was excluded from tsconfig, which hid it. When the feature
    ships, restore the routes with the schema.

    Original entry follows.
    Shared spaces (connected workspaces
    for organisations and individuals) is a future feature. The
    route exists and works, but stores names in plaintext. Not
    currently enforced because the feature isn't shipped.
    Status: DEFERRED in route-contracts.yml.
    When spaces is ready to ship, do the encryption (schema change,
    route hardening, client encryption), then move /api/spaces from
    `deferred` to `routes` with class `encrypted` in
    route-contracts.yml.


[x] ops.social_strategy — DECIDED 17 Oct. No more Meta posting.
    Instagram and Facebook apps deleted from the phone 17 Oct
    after seven hours of doom-scrolling in a single day. The
    decision, recorded here so it does not get relitigated:
    CLOSED 8 Nov: decided — no more Meta posting

    - No posting on Instagram or Facebook. Accounts stay (business
      pages); if needed, post from a browser, never from an app.
    - LinkedIn, once a week, Thursday. One post, written because
      there is something to say. If there is nothing to say, skip
      the week. The cadence serves the founder, not the algorithm.
    - Morning routine: coffee, 5-10 minutes on LinkedIn, like a
      couple of things, comment on 2-3 where there is something
      genuinely useful to add. Participation, not consumption.
      Bounded — it has a start and an end.
    - No ADHD-creator role. The ADHD resource exists and is good;
      it goes in LinkedIn's Featured section as a thing built, not
      as a content series. The algorithm was drifting the founder
      into a niche he did not choose. Stepped off.
    - Primary LinkedIn URL: the consultancy page. Featured cards:
      the ADHD resource, the waiting well page, Bosly Accord,
      Bosly Keep.
    - Reassess 1 February 2027, not before. The question then:
      did this produce consultancy enquiries or Accord signups?
      Not "did it go viral." Real output.

    A prompt for the other chat (the social-media chat) was written
    17 Oct and pasted there. It holds the line.


[ ] [LIVE] ops.findability — Done once, then left alone.
    The handful of places a real person looks, so the consultancy
    can be found without posting daily. This is not a channel
    strategy; it is a one-off structural job.

    - LinkedIn Website field: bosley.app/consulting. One URL. This
      is the primary link; when someone clicks the founder's name
      from a comment, they land on the consultancy page.
    - LinkedIn Featured section: the ADHD resource, the waiting
      well page, Bosly Accord, Bosly Keep. Framed as "things I've
      built," not as a pitch. Descriptions one line each.
    - Google Business Profile for Bosly Limited, consultancy
      trading. Category: business consultant / automation. Service
      area, not a shopfront.
    - Backlinks: from being useful in public (LinkedIn comments,
      carefully-chosen forums), not from directory submissions.
      One good answer to a real question is worth more than fifty
      directory entries.
    - No submission sprees. No guest-post treadmill. The work
      accrues from use.

    [ ] Phase 1 — LinkedIn URL and Featured cards
    [ ] Phase 2 — Google Business Profile
    [ ] Phase 3 — one or two real directories, chosen, not swept
    [ ] Phase 4 — leave it alone for three months


[ ] [LIVE] ops.consultancy — Bosly Limited's consultancy arm.
    Workflow audits and small AI/automation builds for UK small
    businesses drowning in admin. Front door at bosley.app/consulting.

    REVISED 18 Oct — this is the MAIN BUSINESS, not a bridge. The
    earlier framing ("replaces gardening income while the app
    grows") is out of date. The shape now: consultancy is the
    business; Bosly Accord is the product it sells (£25/month base
    plus feature toggles, priced per client against the human
    equivalent); Bosly Keep is personal and off the critical path.
    See THE SHAPE OF BOSLY at the top of this file. Everything
    before January serves this entry.

    The runway: winter is naturally slower, and January is when
    small business owners have had a break and rethink their admin.
    Everything before January is setup. Do not expect a client
    before then. The build plan assumes a January push.

    [x] Phase 1 — The front door.
    BUILT 10 Oct. A one-page site at bosley.app/consulting: the
    headline, an about paragraph with a photo, three capability
    cards (workflow audits, automation builds, ongoing care), an
    enquiry form, and a footer with contact@bosly.app. Live, public,
    taking enquiries. The form appends to
    consultancy-enquiries.jsonl, which the orientation reads as
    "N new consultancy enquiry(ies)".
    Design pass deferred — see ops.consultancy_design.

    [ ] Phase 2 — The legal floor (before any paid work). Professional
    Indemnity Insurance, GBP 1m minimum. A consultancy agreement
    template (scope, payment terms, deposit, IP). Invoicing
    discipline: invoice the moment a milestone is hit, Pay Now link,
    no Net 30. These gate everything — no paid work without them.

    [~] Phase 3 — The lead-gen tool. BUILT 20 Oct (see
    ops.scout_cron for the pipeline details). OSM discovery,
    Companies House enrichment, and ranking are done. Google is
    built and inert until the key exists. Employee count and ICO
    are not done; they are optional size signals.

    The filter. Reduces hundreds of thousands of businesses to a
    shortlist worth researching by hand. Not a research engine, not
    a CRM — it finds strong candidates and hands them over.
    Everything past that (LinkedIn, Facebook, a manual read of the
    site) is done by hand on a handful of businesses.

    Source order — free first, Google last:
      1. OpenStreetMap — discovery, and the no-website signal.
      2. Companies House — active status, incorporation date,
         directors, SIC code.
      3. Companies House daily accounts files — employee count.
      4. ICO register — optional size confirmation.
      5. Google Places — review count and rating, shortlist only.

    Output: a CSV, one row per business — name, location,
    incorporated date, employees, directors, VAT, website (if any),
    phone, and the specific Day Zero findings. The findings are what
    write the email.

    Two rules that make it sellable later: config not code
    (verticals, weights, location, threshold in one file); shortlist
    not rank (top N, not a leaderboard).

    Build steps: API setup, OSM discovery, Companies House
    enrichment, employee lookup, website check, scoring, CSV.

    Not a SaaS. Not a web app. Not a front end. A script that runs
    and outputs a list.

    THE EXECUTIVE IS THE JUDGMENT AROUND THIS SCRIPT. The script
    stays a script — it runs, it outputs a CSV, it's done. The
    Executive calls it: "find me companies" → run_lead_scout →
    CSV rows → the Executive picks five, researches each, drafts
    the email adapted to each, asks before sending. The "manual
    read of the site" in this entry becomes the Executive's job.
    Each shortlisted lead becomes a thing in the business memory
    (ID, status, outcome) — which is the "each lead gets an ID;
    note the outcome" line below, made real. The loop between
    the script and the memory is what makes the weights evidence
    rather than guesses.

    Legal: official APIs and open data only. No scraping the
    directories. Google used on the shortlist only — Places data is
    not stored permanently.

    The loop: each lead gets an ID; note the outcome; after enough
    rows the weights get evidence instead of guesses.

    Later: the product version (adapted per consultancy), the trades
    directories (Checkatrade, Yell) as a second source, a UI.
    Design-age heuristic dropped from v1 — too noisy, the other
    markers are reliable enough.

    [ ] Phase 4 — The first audit. The Day Zero method: pick one
    business, audit its public footprint, write up three ranked
    bottlenecks, send with no ask. One a week. Not ten. The email
    goes at 6-7am or 8-9pm — trades read before the day starts and
    after dinner. Where a business has an office manager or
    bookkeeper, that is the route in: they feel the pain and forward
    it upward.

    [ ] Phase 5 — The first paid work. Three stages. Audit: GBP
    500-1,500, 1-2 weeks. Build: GBP 2,000-5,000 for a single
    workflow. Retainer: GBP 300/month. Revenue model: 3 clients =
    GBP 3,000 audit + GBP 9,000 build + GBP 900/month recurring.

    [ ] Phase 6 — The background hum. LinkedIn, one post a week, for
    credibility when a business Googles me. Instagram continues as
    planned. The Waiting Well page is the community bridge, not the
    business one — the consultancy audience and the ADHD community
    overlap but are not the same.

    [ ] The one rule: send 15 audits before drawing any conclusion.
    First five are usually silence. First reply around six to ten.
    First paid audit around eleven to fifteen. Track the count, not
    the reply rate — the count is the thing that is controlled.

    WHERE THE APP FITS. Nowhere, yet. Deliver audits however is
    fastest — email, a document, by hand. No Bosly in the
    deliverable, no signup, no friction. The app is shown only when
    there is a live conversation and it is natural. From spring,
    once a few audits have been done by hand and the pain points are
    known, build the consultancy workflows into Bosly the way the
    gardening ones were built. The consultancy is a second business
    run by the same ADHD brain; running it by hand is how the app
    learns what a consultancy needs. When it works for two
    businesses, it is general enough to sell. See
    accord.business_setups.

    SUCCESS, SHORT TERM. Not a client by next week. By end of
    January: fifteen audits sent and three businesses spoken to.
    That is the controllable target. The rest follows or it does
    not.

    Raised 9 Oct.



[ ] [LIVE] accord.user_docs_prose_pass — Apply the new
    WORKING_AGREEMENT rule ("Writing for the reader") to the
    existing user-facing documents. The rule: no hash headers,
    no bullet dots, no lists pretending to be sentences.
    Written as paragraphs instead.

    Documents that need the pass:
      - app/(marketing)/safety/page.tsx — sections with
        bullet lists for what Bosly does and doesn't do.
      - app/(marketing)/terms/page.tsx if it exists — same
        check.
      - public/llms.txt and public/llms-full.txt — machine
        readable, but read by people too.
      - Any other page under app/(marketing)/.

    The privacy page is partly done (six edits on 26 Sept)
    but should be re-read against the rule.

    Internal documents (PLAN.md, WORKING_AGREEMENT.md,
    NOTES.md, memory) keep their structure. The rule is
    about the reader, not the writer.

    Estimate: 1-2 sessions depending on how deep the Accord
    edits go. The Accord is a constitution, not a brochure —
    some of its structure is load-bearing and should be
    preserved. Only the sections that read like a machine
    wrote them get rewritten.


[ ] [LIVE] accord.social_render_pipeline — The real social media
    image renderer is broken/corrupted. lib/social/render.ts
    currently exports a placeholder (renderSocialMediaImage
    returns a 1x1 transparent PNG; renderVariants returns
    placeholder variants) so that Next.js builds stay green.
    The comment at render.ts:27 says so explicitly. Nothing
    renders a real image; every social post that expects a
    rendered image gets the placeholder.
    Two decisions:
      (1) Restore the real renderer. It was working before it
          was corrupted; git history will have it.
      (2) Or accept the placeholder as the current state,
          document it in the Accord's Part III, and remove
          any user-facing claim that social posts render
          images.
    Allowlisted in gov.plan_tracks_known_gaps until resolved
    (see ALLOWLIST in checks/plan_tracks_known_gaps.py).
    Estimate: 1-2 sessions depending on whether the render
    pipeline is recovered from git or rebuilt.


[ ] [LIVE] ops.send_email_test_address — FOUND 19 Oct. The full
    lead workflow works: find, draft, deliver, confirm, send. The
    end-to-end test sent to hello@cafecorner.example, which is a
    reserved .example domain with no mail server — the send failed
    with a 550, and the Executive reported it honestly ("nothing
    was sent").

    The .example domain is the right test address: it can never
    reach a real person. When testing the send path, use an
    @example.com or @cafecorner.example address, never a real
    client's. That is how the guard was proven without emailing a
    stranger.

    Also: send_email now logs failures as well as sends
    (status: sent / failed), so there is a trail of what was tried,
    not only what went out.

    Unblocked once Overpass is back: run_lead_scout finds real
    candidates; save_thing records them; draft_email drafts;
    send_draft_to_me delivers; send_email sends to a real address
    with confirmed=True. Every piece is built and tested except the
    live scout run.


[ ] [LIVE] gov.config_patch_preserve_keys — FOUND 20 Oct. Three
    times today a config file lost data to a patch that rewrote it
    from a partial state:
      1. lead-scout.config.json: the fit.weights object was replaced
         with only the three new keys, dropping has_phone,
         bookable_trade, has_address and the CH weights. Every row
         scored 0; the ranking looked broken.
      2. Earlier: the same class on a smaller scale — a config edit
         that set one key and dropped others.

    The fix, in code: the ranker now refuses to run if fit.weights
    is missing core keys. A loud refusal is better than a silent
    zero.

    The rule, for the future: a patch that edits a JSON or YAML
    config must PRESERVE the keys it does not own. Load, modify,
    write — never reconstruct from a partial dict. And where a
    partial config would silently misbehave, add a guard that
    refuses.


[ ] [LIVE] gov.prompt_identity_wins — FOUND 19 Oct. The model
    refused to save a business lead through the Executive, saying
    "this is a code copilot, not a CRM." It was right — the system
    prompt was the project context_header ("Bosly Developer
    Copilot for bosly-gov"), not the tools prompt. The tools
    existed; the identity told the model not to use them. Fixed:
    the tool branch now sends tools_prompt + context_header, so
    the model sees both. Same class as
    gov.project_chat_context_ignored: the right context exists,
    but a wrong one is winning. General lesson: when a model
    refuses a valid action, check what identity it was given
    before checking the tools.


[ ] [LIVE] gov.project_chat_context_ignored — FOUND 19 Oct. The
    project chat handler (_handle_project_chat_post) builds a
    context_header containing the Accord, the current report,
    memory, and recent chat — then never passes it to the LLM.
    run_chat_once only receives {message, project}. So the project
    chat has been answering without its context. The tool branch
    (added 19 Oct) now passes context_header as the system prompt
    when tools are on. The plain path (tools off) still does not.
    Fix: pass context_header to run_chat_once too, or remove the
    dead build if it was deliberately abandoned.


[ ] [LIVE] ops.capsule — THE CAPSULE HABIT. DEFINED 19 Oct.

    A capsule is a session record: not a summary, not a memory
    entry, but the reasoning trail. It answers "how did this
    session go, and why" for a future session — and, long-term,
    it is part of the training set.

    LOCATION: /mnt/bosly/bosly-data/copilot-knowledge/<slug>/capsules/YYYY-MM-DD-name.md

    FORMAT:
      - Date and session name
      - Commits made
      - What happened (the arc, a few paragraphs)
      - The decisions, and why (the valuable part)
      - What was built
      - What was found (bugs, gaps, findings)
      - What's open (what a future session picks up)
      - The lesson, if there is one

    RULE: write for yourself, not for the model. The training
    value is a side effect of writing well, not a reason to write
    differently. A capsule that is good to read is good training
    data; one written as training data is neither.

    THE HABIT: one capsule per session that produced something.
    Not every conversation — every session that shipped, found,
    or decided. The plan holds the result; the capsule holds the
    thinking.

    First capsule: 2026-10-19-custodian-tools.md.

    Not yet: a schema check. The memory has one (memory_schema);
    capsules don't. Worth adding when the habit is established.


[ ] [LIVE] gov.custodian_executive_map — THE FURNITURE.
    WRITTEN 19 Oct, after the conversation drifted once too often.

    THE ORIGIN, PLAINLY. Bosly Gov was meant to be the chief of
    staff. As it was built, the checks turned out to be the
    foundation, and Gov became the custodian. The Executive is the
    original vision, built on the custodian's foundation. That is
    not a failure — it is the right path, arrived at by building.
    Gov is now two roles in one codebase, and that is fine:

      - THE CUSTODIAN verifies. The plan, the memory, the checks,
        the invariants, the provenance. It does not act.
      - THE EXECUTIVE acts. The conversation, the tools, the
        builds, the notes, the emails, the searches, the reports.
        It does not verify its own work.

    They are ONE SYSTEM WITH TWO ROLES, not two systems. The same
    process, the same LLM connection, the same tools, the same
    memory. The Executive acts; the Custodian checks what it did.
    That is why they can live in one codebase — because they are
    one thing, seen from two sides.

    THE INVENTORY — what exists, and where it belongs. This is the
    real state as of 19 Oct, not what we remember building.

    THE EXECUTIVE'S ALREADY-BUILT PARTS (living under Gov's name,
    built for the wrong role, readied for the right one):
      agent_router.py — the agent loop, session management,
        deploy stages. Propose, act, pause, resume.
      agent_state_store.py — sessions.
      patch_engine.py — structured patches. Building code.
      fix_router.py — "fix this file." Building code.
      file_access_router.py — read and search files.
      command_router.py — commands the founder types.
      intent_classifier.py — what is the founder asking for.
      deploy_after_fix.py — deploy after a change.
      validation_pipeline.py — check the output before it lands.
      tool_loop.py, tools.py — the tools, built 19 Oct.

    THE CUSTODIAN'S PARTS (verification, honesty, the record):
      All 17 checks in manifests/checks.yml.
      answer_verifier.py — multi-pass verification. The core.
      provenance.py — where did this come from.
      consent_flow.py, consent_store.py — the consent contract.
      error_types.py — typed errors.
      observability.py, metrics_router.py — what happened.
      session_digest_router.py — the failure digest.
      memory_first.py, memory_store.py — the memory store (the
        schema check that guards it is Custodian's).

    THE SHARED SUBSTRATE (both use, neither owns):
      direct_llm.py, llm_router.py — the LLM connection.
      context_engine.py, context_orchestrator.py, context_graph.py,
        project_graph.py — building the context the LLM sees.
      prompt_compactor.py, token_budget.py, snippet_cache.py —
        keeping the prompt small.
      The PLAN file. The memory files. The capsules.

    WHAT THIS REVEALS. The Executive is already most-built. The
    agent loop, the patch engine, the fix router, the file access,
    the intent classifier — these are Executive capabilities that
    exist and work. They were built for Gov because Gov was the
    chief of staff. What the Executive is missing is:
      (a) the business memory — clients, projects, leads, ideas,
          notes. The "everything" store.
      (b) the proactive loop — "leave that with me" and the
          report-back.
    Everything else is a matter of moving modules to the right
    side of the line, not building them.

    THE TWO PURPOSES, BOTH REAL. It serves the founder first:
    "what's on my schedule, what's going on, what clients, how do
    we email, build me this code." And it becomes a saleable item:
    the same architecture, tuned per client, multi-tenant,
    isolated data, shared inference (see ops.architecture). The
    founder's Executive is the template for the product. That is
    not a later concern — it shapes the build.

    THE NOTE THAT STOPS THE DRIFT. When the conversation drifts —
    and it will — this entry is the reference. The Executive acts.
    The Custodian checks. The tools grow; the shape does not
    change. It serves the founder, then it sells.


[ ] ops.one_butler_capabilities_as_products — FOUND 2 Nov. THE
    PRINCIPLE. Bosly is one butler engine, not five products. A product
    is a SET OF CAPABILITIES plus a must-never-do spec: the salon gets
    answering and booking, the consultant gets leads and drafts, the
    founder gets everything plus the build tools. A capability is built
    ONCE and configured per product; the packaging is the market. This
    is the sentence that makes the salon, the consultant and the founder
    the same machine, and it belongs with the architecture principles.
    Consequence: never build a client's feature as a separate thing from
    the founder's — build the capability, prove it on the founder, then
    configure it.
    UPDATE 10 Nov: the first capability sold is the receptionist, one engine with per-client config. The client department is what makes the record the client pays for.


[x] gov.custodian_tools — THE CHIEF OF STAFF. BUILT 19 Oct.
    CLOSED 8 Nov: done — built 19 Oct

    DONE 19 Oct: routers/tools.py (four Custodian tools + guards,
    13-case self-test; ten tools now, see the Executive's build
    order), routers/tool_loop.py (the loop, 8-case self-test
    monkey-patching the API), tools_prompt.txt (the system prompt),
    config.json tools_enabled switch. Wired into all three chat
    paths: /api/chat, /api/chat/stream, and
    /api/project/{slug}/chat (the endpoint the UI uses). Verified
    end to end through the UI: read_file and append_plan_entry
    both work, and the append guard now requires a well-formed
    entry ([x] name — description), not a bare marker.

    Still open: save_memory and run_check untested through the
    UI; and the tool behaviour in the plain path (tools off) is
    unchanged, which is correct but worth confirming.

    THE REFRAMING. Until today the Custodian's LLM was explicitly
    told it had NO tools ("You have NO runtime tools in this
    mode", llm_router.py:59), and any output resembling a tool
    call was scrubbed. That was a safety valve, built because the
    founder was scared the model would go rogue and trash the
    code. The fear was reasonable. The valve is now the wrong
    answer, because it means the Custodian can only talk, not act,
    and the founder is still the courier between the conversation
    and the plan, memory, and code.

    WHAT IT BECOMES. A chief of staff that can act — but only
    through declared tools, each with a check on what it writes.
    The model cannot invent a tool. It cannot run arbitrary code.
    It cannot write outside the declared shapes. Every action it
    takes is one of four, and every one is guarded.

    THE FOUR TOOLS (v1):
      1. append_plan_entry — append a new entry to PLAN.md.
         Guard: the file must start with "BOSLY GOV — PLAN" (so we
         are not writing to the wrong file), and the entry must
         parse as a valid plan block (a [ ]/[~]/[x] marker line).
         The tool refuses if either check fails.
      2. save_memory — write a memory entry. Goes through
         store_memory_item (routers/memory_first.py), so the
         schema check applies. project_slug must be one of the
         three known repos. No raw writes to memory.json.
      3. read_file — read a file under one of the three repos.
         Bounded: the path must resolve inside the repo root.
         No traversal, no reads outside the repos, no .env.
      4. run_check — run a registered check by id (from
         manifests/checks.yml). No arbitrary commands. The model
         names a check, not a shell command.

    THE PRINCIPLE, SAME AS THE EXECUTIVE: the Custodian proposes
    and acts; the checks verify what it did. The model cannot
    verify its own work. Every write runs the relevant check
    before it lands, and if the check fails, the tool returns an
    error to the model, which sees it and tries again or stops.

    WHAT IS NOT A TOOL, AND NEVER WILL BE:
      - arbitrary shell execution
      - writing outside the four declared shapes
      - editing files (only appending — no replace, no delete)
      - reading .env, secrets, or anything outside the repos
      - deleting anything

    THE BUILD:
      [x] routers/tools.py — the four functions, their JSON
          schemas, and their guards. No LLM involvement yet;
          testable on their own.
      [x] routers/tool_loop.py — the agent loop: call the API
          with tools=[...], handle stop_reason == "tool_use",
          run the tool, feed the result back, repeat until
          "end_turn". This is the piece that replaces the
          "no tools" instruction.
      [x] server.py — wire the loop into handle_api_chat_stream
          (and handle_api_chat), replacing the plain route_llm
          call when tools are enabled.
      [x] Remove the "NO runtime tools" instruction from the
          system prompt, but only after the loop is proven.
      [x] Test each tool in isolation first, then together, then
          the loop, then the UI.

    TIMELINE: real build, not a patch. The tool module is the
    safe part — write it and test it before the loop exists. The
    loop is the part that needs the guards to be proven first.


[~] gov.evolve_loop_feedback — IN PROGRESS, digest built. The
    unknown-intents digest is live: lib/intent_classify.py labels each
    question bug / feature / question / other, evolve_feedback.py
    groups by label and gains --summary, and the orientation calls
    --summary. On today's five questions it shows 3 bugs, 1 feature,
    1 question, and names the recurring-appointments feature as the
    open signal — which is what this entry predicted it would do.
    PART DONE 8 Nov: digest live; STILL OPEN: act on the signal

    The tracking store is built (e0383e1): a small JSON file beside the
    log records each question's status, and the digest marks each
    question open or fixed and lists only open questions in Open
    signals. Seeded with the five current questions — three fixed,
    two open.

    Remaining, in the order the entry below describes them:
      - Recurrence. The digest groups by label; it does not yet spot
        when two questions are about the same thing. Needs real data
        (today's five are all distinct) before it can be tested.
      - Close the loop — tell the user when their feedback led to a
        change. Not designed. The entry says the feedback loop is a
        two-way street; today it is one-way.

    UPDATE 5 Oct: five unknown-intent questions were logged on 2-5 Oct.
    Three were real bugs since fixed (the calendar timezone, the
    invoice PDF, the send failure); one is the recurring-appointments
    feature; one is a greeting the chatbot cannot answer.

    Original entry follows.
    feedback-driven evolution.
    Split from gov.evolve_loop on 28 Sept. The original item was
    gated on UsageEvent rows; that gate covers the usage half only.
    This half has real data and is buildable now.

    TWO FEEDS:
      feedback.jsonl — user sentiment on chatbot replies, written
      by the ChatDrawer feedback flow. Path:
      /mnt/bosly/bosly-data/logs/feedback.jsonl

      unknown-intents.jsonl — questions the chatbot could not
      answer, written by logUnknownIntent in
      lib/workflow/index.ts. Path:
      /mnt/bosly/bosly-data/.data/governor/unknown-intents.jsonl
      Surfaced in the orientation since 28 Sept (UNANSWERED
      QUESTIONS section), so the count is seen every session.

    What it does:
      Produce a periodic digest. Which questions recur? Which
      feedback items are open, which addressed? Close the loop
      by telling the user when their feedback led to a change.
      Output: a report plus a small tracking store (open /
      addressed). Suggested cadence: weekly.

    DESIGN NOTES:
      - Not a fast-tier check. It reads signal, it does not
        verify invariants.
      - The unknown-intents summary already appears in the
        orientation. The digest is the fuller version: grouping,
        recurrence, and the open/addressed tracking.
      - The feedback loop is a two-way street. If a user takes
        the time to report something, they should be able to
        see that it was received and whether it changed
        anything.
      - Path note (28 Sept): the two feeds use different path
        mechanisms. unknown-intents.jsonl hardcodes the mount
        path in lib/workflow/index.ts; feedback.jsonl uses
        dataPath("logs") in app/api/feedback/route.ts. Both
        resolve to the same mount today. If BOSLY_DATA_DIR is
        ever overridden, the unknown-intents log would not
        follow and the digest would read the wrong place.


[ ] [LIVE] gov.pattern_signal — FOUND 22 Oct. Bosly reads patterns
    from the app itself — what is asked, what is needed, what the
    app contains — to find what to build next. This is the QUESTION
    side of the learning loop; accord.learned_answer_cache is the
    ANSWER side. Together they are the seed of Bosly's own model.

    WHAT IT READS (non-sensitive signal only):
      - the unknown-intents log (what the engine cannot answer) —
        already the seed of gov.evolve_loop_feedback's digest
      - the shape of questions the Executive answers (which kinds of
        help are asked for)
      - the app's own usage (which pills, which features, which
        workflows fire) — UsageEvent rows already exist

    WHAT IT PRODUCES: a periodic signal of what Bosly should become
      — the features implied by what is asked and what is used —
      for the founder to read and decide. Not automatic building;
      a signal, like the digest, for a human to act on.

    WHAT IT MUST NOT READ: client content. No calendar titles, no
      invoice amounts, no contact names, no messages. The signal is
      shape and frequency, not content. Same rule as the proxy: the
      route that reads patterns has no path to sensitive content.

    THE RELATION: gov.evolve_loop_feedback is the first instance
      (the digest groups unknown intents by label and names the
      recurring feature). This item generalises it: from questions
      to questions + usage + shapes. Keep them linked; this is the
      umbrella, the digest is the first reader.

    THE DIRECTION: Bosly develops itself from what it is asked and
      what it uses, so the next build is chosen from evidence, not
      guesswork. That is ops.jarvis's "one voice" seen from the
      build side: the app tells you what it wants to become.


[ ] [LIVE] gov.evolve_loop_feed — FOUND 23 Oct. The questions and
    actions the user gives, fed to the evolve loop so the founder can
    see where Bosly needs improving.

    WHAT IT IS: every question the user asks, and every action they
    take (open the calendar, draft an invoice, look up a contact), is
    a SIGNAL. This feed carries the signal to the evolve loop: the
    question SHAPE, the action LABEL, and the OUTCOME (answered,
    refused, or failed). The founder reads the feed and sees the
    patterns — what is asked, what is refused, what is done — and
    chooses what to build next from evidence.

    WHAT IT IS NOT: not a second logger. unknown-intents.jsonl already
    records what the engine cannot answer; the feedback log records
    what users flag. This feed adds the SUCCESSFUL questions and the
    ACTIONS — the things that worked, which tell you what Bosly should
    do more of, not just what it missed.

    THE BOUNDARY: the feed carries the question SHAPE (the same [name]/
    [date] slots), the action LABEL, and the OUTCOME. Not the content —
    no client name, no amount, no message. The same rule as the cache:
    the shape crosses, the data does not.

    WHAT IT FEEDS: gov.evolve_loop_feedback's digest, gov.pattern_signal's
    question side, and the founder's build decisions. The digest sees the
    misses; this feed sees the successes; together they are the whole
    picture of what Bosly is asked and what it should become.

    NOT YET: the feed route, the action labels, the digest integration.


[~] ops.deploy_smoke_test_covers_routes — FOUND 22 Oct. The deploy
    smoke test is http://localhost:3100/api/health/smoke only. It does
    not curl the routes that changed, so a green deploy is green for
    health, not for the feature. Verification of a new route is a
    manual curl to 3100 — 303 anonymous is the live signal; 404 is the
    deploy trap. A smoke test that covers the changed routes is a
    separate, small item: either the script takes a list of routes to
    curl after deploy, or a per-route check is registered in the fast
    tier. Not urgent; named.
    PART DONE 8 Nov: smoke live for health; STILL OPEN: changed-route coverage


[ ] [GATED] gov.evolve_loop_usage - usage-driven evolution.
    Split from gov.evolve_loop on 28 Sept.

    Read UsageEvent (product usage — pill open/close/duration
    events) and produce a periodic digest. Which pills get opened?
    Which flows start but do not finish? Which features are being
    ignored? Where is the friction?
    Data source: UsageEvent table.

    GATE: do not build until there are rows to read. accord.
    usage_capture_wiring is done (21 Sept), so the pills should
    write rows as the app is used — but the count has not been
    confirmed. A psql check on 28 Sept failed on a role that does
    not exist, so the gate is unverified rather than open. Confirm
    UsageEvent has rows before building.
    NOTE: do not confuse AnalyticsEvent (1678 rows) with product
    usage — it captures the /invoice lead-magnet, not the app.
    See fact-20260921-usage-event-empty.
    Output: a report. Suggested cadence: weekly.
    The usage digest should not identify individual users.
    Aggregate only — the user should know what is being measured
    and why.


[x] [DECISION] gov.memory_persistence — /mnt/bosly/bosly-data/copilot-knowledge/*/memory.json
    is not tracked by any git repo. Confirmed 27 Sept: bosly-1.0,
    bosly-keep, and bosly-gov do not track any path under
    copilot-knowledge. The memory files are the only place the
    lessons live — the plan records what to do, memory records
    what has been learned about how. If the mount fails or a file
    is corrupted, there is no history to recover from; the only
    copy is the one on disk, plus a single .bak that is
    overwritten on the next write. Same shape as
    gov.orientation_script_versioned (things that matter living
    outside version control), higher stakes. Options: (a) nightly
    cp to a different mount (e.g. /mnt/bosly/backups/memory/),
    keeping the last 30 days, run from the existing 5am cron;
    (b) symlink copilot-knowledge into a tracked repo; (c) accept
    the risk and document the decision here. Raised 27 Sept after
    a session wrote three entries and then discovered the file
    they went into was untracked.
    CLOSED 8 Nov: decided — memory outside git confirmed; the action is gov.the_corpus_is_outside_git


[x] [DECISION] accord.export_decrypt_on_download — The export route
    (app/api/settings/export/route.ts) dumps raw table rows. Five
    pills export as ciphertext (Invoicing, Contacts, Calendar,
    Finance, Health); four export as plaintext (Active, Inbox,
    Social, Data health), plus the user record. The route's own
    note promises "in future, Bosly will decrypt this data for you
    before download so you can read it directly". The design note
    in this plan (see /api/settings/export) says the opposite:
    "Include encryptedData. User owns their export."
    CLOSED 8 Nov: decided — design contradiction recorded; a new item if a change is wanted

    Both positions are defensible. Raw export proves the server
    never held the key. Decrypted-on-download gives the user a file
    they can actually read — the vault key is already in the
    browser during the session, so it is a client-side operation.
    The two notes disagree and the promise is not tracked as work.
    Decide: (a) decrypt client-side on download, remove the beta
    note; (b) keep raw, remove the promise from the note; (c) keep
    raw, keep the promise, and build it later as its own item.
    Raised 27 Sept while auditing the export for accuracy.


[ ] [GATED] accord.chat_llm_fallback — Reconnect the LLM to the
    chatbot as a fallback, under a principle: the LLM is scaffolding,
    the workflows are the destination. Do not build this until the
    unknown-intents log shows questions worth answering that the
    workflows cannot. The chatbot works for what is needed now;
    using it more is what fills the log.

    THE PRINCIPLE. Every capability the LLM provides is a placeholder
    for a deterministic workflow that does not exist yet. The goal is
    not to rely on external LLMs — it is to use them to build the
    thing that replaces them. The mechanism is the unknown-intents
    log:

      - A question the workflows cannot answer -> the LLM answers it
        -> the question is still logged.
      - Over time the log shows which questions recur.
      - A recurring question becomes a workflow — deterministic, no
        LLM, faster, free.
      - Once the workflow exists, the LLM never sees that question
        again.

    The loop: LLM answers now -> log the question -> build the
    workflow -> the LLM is needed less. Without the log, the LLM
    becomes permanent and nothing notices which parts are ready to
    fold in. Same shape as gov.evolve_loop_feedback, at the chatbot
    layer instead of the product layer.

    THE BUILD (when the log justifies it):
      - Workflows first. The deterministic engine runs; on a match,
        no LLM call, no cost, instant.
      - LLM fallback. No match -> the LLM answers; the user gets a
        real reply.
      - Always log. Whether the LLM answered or not, the question
        goes to unknown-intents.jsonl. That is the signal.
      - Reuse Gov's Claude client pattern (routers/direct_llm.py —
        _call_claude / _stream_claude, CLAUDE_API_KEY and
        CLAUDE_MODEL from env). Keep the two code paths separate —
        separate prompts, separate logs — even though they share the
        key.
      - The digest tells you what to fold in: a recurring question
        becomes a plan item to build as a workflow.

    NOTES FROM THE INVESTIGATION (10 Oct):
      - Gov's Claude client is clean and streaming-ready. Reusing the
        pattern is small.
      - The archived AI-era chat (legacy/api-ai-20261003/) does not
        contain the cache-then-LLM system that was remembered. What
        was there: an LLM chat with several routes, a 26-line stub
        "brain" expecting an embedding store, and a 60-second
        in-memory cache of memory items (not of answers). The
        learned-answers system was intended — ChatMemory and
        MemoryFact tables exist — but the implementation never
        landed.
      - ChatMemory holds 2 rows. The memory system has barely been
        used. The current deterministic engine plus the unknown-
        intents log is the first real version of it, and it is doing
        the same job more honestly: it answers what it can, logs
        what it cannot, and the log drives what gets built next.

    GATED ON: the unknown-intents log showing a recurring question
    the workflows cannot answer. Use the chatbot more; the log fills;
    the signal appears. Raised 10 Oct.


[ ] [GATED] accord.chat_llm_legal — Before the LLM fallback ships,
    the legal and user-facing documents must say what it does. This
    is required-before-ship, not after. The failure mode is updating
    three of the five and leaving one claim false.

    THE CHECKLIST:
      - Terms of Service. The LLM is used to answer questions the
        workflows cannot. Responses may be inaccurate. Add the
        clause.
      - Privacy Policy. User messages leave the device and go to
        Anthropic. Today they go to the server and are processed
        deterministically; with an LLM, the question text is sent to
        a third party. Say so, plainly.
      - The Accord (the constitution). A clause on what the app
        promises about AI and what it does not: "The LLM answers
        questions; it does not read your encrypted content." The
        zero-access promise must hold — the LLM sees the question,
        not the vault.
      - Stripe / billing. If the LLM is Accord-tier only, the tier
        copy must say so. If it is metered or costs more, the
        billing terms change. Decide which before shipping.
      - In-app copy. The app currently says "No cloud AI" in places
        (e.g. the Billing settings copy). Connecting the LLM makes
        that false. gov.claim_invariants should catch it, but fix it
        deliberately, not by accident.

    GATED ON: accord.chat_llm_fallback being built. Same trigger —
    the log showing it is time. Raised 10 Oct.


[x] [LIVE] accord.feedback_message_link — DONE 3 Dec (q17, Jamie said yes). msgIdx sent; the feedback log keeps only rating, text, msgIdx, source, ip, ts; test feedback-names-the-reply. Was: ChatDrawer.sendFeedback(msgIdx, text)
    takes the index of the bot message being flagged, but never
    sends it. The feedback payload carries rating, text, ts, and
    source, but not msgIdx. So a flagged reply cannot be traced
    back to which message it was flagging — the index exists at
    the call site and is dropped before the POST.
    Fix: include msgIdx (or a stable message id) in the payload,
    store it alongside the rating, and let the evolve feedback
    digest show which reply was flagged.
    Found by an external review on 28 Sept while designing the
    digest. Same shape as the claims-drift class: state that
    exists and is not carried to where it is needed.


[ ] [LIVE] accord.problem_report_flow — The old chatbot let a user
    say "the inbox isn't working", ask follow-up questions, and offer
    to log it for the developer. That lived in the retired
    chatWithTools path and was not ported to the workflow engine.
    Now such a message hits the engine, matches nothing, and falls
    into the generic "I don't have a way to answer that yet" response
    — which tells the user it's noted but gathers no detail.

    DESIGN (agreed with an external review, 28 Sept):
      - Engine first. If runEngine returns unknownIntent, do a
        second-pass check: does this sound like a problem report?
      - If yes, start a bounded state machine in the chat route,
        not in the engine. runEngine stays single-turn and stateless.
      - Two scripted follow-up turns, then a confirm-and-log step.
        No LLM, so every prompt is fixed, not generated.
      - State lives in a new file keyed by userId:
        /mnt/bosly/bosly-data/.data/governor/problem-report-state.json
        Complete on explicit user confirmation; expire on timeout.
        Never complete on silence.
      - The finished report is written to feedback.jsonl with
        source: "chat_report_flow", so the existing digest picks it
        up as its own category. No third log file.
      - Detection helper isLikelyProblemReport(message) lives in the
        route: phrases like "isn't working", "broken", "won't",
        "error", "failed", "stuck". Transparent rules, no scoring.

    The user-facing copy per turn is the founder's voice; the shape
    is: acknowledge, ask one focused question, summarise, offer to
    log, confirm.

    Found 28 Sept while checking the chatbot after the engine swap.


[x] accord.waiting_well_page — A public resource for the UK
    neurodiverse community, at /waiting-well. Not a lead magnet: a
    filter. It gets people to the right information and the right
    next step, in a system that is overwhelming by design. The second
    unauthenticated public surface, after the standalone /invoice
    tool. Static: holds no user data, so the encryption question does
    not arise.
    CLOSED 8 Nov: done — live, /waiting-well returns 200

    COMPLETE 10 Oct, watching before [x]. All four pills are written,
    sourced, and live. 22 claims carry @claim markers and visible
    citations; every URL now points at the exact page that carries its
    claim, and gov.waiting_well verifies all 22 resolve. The check
    runs nightly at 6am, the orientation shows claim staleness and new
    questions, and the Ask a question form works end to end. Remaining
    before [x]: let it run a week, answer a few more real questions,
    and watch for a claim going stale on its own.

      Is this me?         ADHD traits, autism traits, the overlap,
                          and the screening tools (ASRS, AQ-10,
                          RAADS-R) as links.
      Getting an          Three routes — local NHS, Right to Choose,
      assessment          private. RTC explained properly: legal
                          right, ask by name, the GP must agree, no
                          guarantee of speed.
      Medication          Your situation: why GPs are stopping, the
                          referral-vs-titration distinction, the
                          realistic waits, bridging prescriptions.
      FAQs                Twelve questions, answered, sourced. Plus
                          the Ask a question form.

    Self-maintaining. Every claim carries an @claim marker (source,
    URL, verified date, review window, population) and a visible
    [source] citation. The gov.waiting_well check reads the markers
    nightly at 6am, flags stale claims and broken URLs, and writes a
    status file the orientation reads. The Ask a question form writes
    to a questions file the orientation also reads — new questions
    surface where the founder looks.

    Marker syntax, so a future session can add claims:
      {/* @claim type="figure" source="..." url="..." verified="YYYY-MM-DD"
          review="30" population="..." */}
    'verified' is the date a human last confirmed the claim, not the
    date the source was published. type is fact | policy | figure |
    advice. review is days.

    The Ask a question loop: a public form -> POST
    /api/waiting-well/question (honeypot + length limit, no user data)
    -> appended to waiting-well-questions.jsonl -> the orientation
    shows "N new question(s) to answer" -> answered by hand, added to
    the FAQ by hand, marked answered -> the count drops.

    Built in two sessions: the shell and the public-surface fix on
    10 Oct morning; the four pills, the check, and the form through
    the day. Found a real bug while building the shell — every public
    page was gated. See gov.public_surface_gated.

    Watching before calling it done: the check has run twice clean,
    one real question answered. Let it run a week and answer a few
    more, then tick to [x]. Raised 28 Sept, revised 9-10 Oct.

    Purpose. In England, over 960,000 people are waiting for an ADHD
    assessment, some two years or more, with almost nothing offered
    while they wait. Healthwatch found people feel abandoned by the
    system during this period. The page fills that gap. It is a
    filter, not a memoir — no first-person voice anywhere on it. The
    lived experience lives on social media and links here.

    The angle. Most waiting-well resources are clinical-adjacent,
    generic self-care, or US-focused. None is UK-specific, calm, and
    built for the whole journey — from "is this me?" through
    assessment and medication. The whole page is about the ADHD tax
    without ever naming it as a problem Bosly solves.

    Structure: ONE landing page with FOUR pills, and FOUR sub-pages
    under it. Five routes total, each indexable (own title, own
    description — not fragments; Google ignores fragments). All in
    app/(marketing)/.

      /waiting-well              the landing. Four pills, short
                                 description each, calm, visual.
      /waiting-well/is-this-me   pill 1
      /waiting-well/assessment   pill 2
      /waiting-well/medication   pill 3
      /waiting-well/faqs         pill 4

    The four pills:

      1. Is this me? — What ADHD and autism can look like, cited.
         The overlap explained (50-70% of autistic people also have
         ADHD; ADHD is under-recognised in women). ADHD traits and
         autism traits differentiated, honestly, with the conflict
         between them named (routine vs novelty, connection vs
         exhaustion). Mirror first, then signpost to the screening
         tools — ASRS, AQ-10, RAADS-R — with a plain warning: a
         starting point, not a test, and not everyone is captured.
         Every claim sourced.

      2. Getting an assessment — The routes. NHS waiting. Right to
         Choose explained properly (ask for it by name, name the
         provider, do not accept a local referral; England only).
         Private. What to ask the GP. What happens at each stage.

      3. Medication — Getting started; staying on it; and the
         shared-care collapse happening now. Why GPs are withdrawing
         (BMA guidance, unfunded, outside core contract). The
         difference between a referral and titration — the referral
         is to join the queue, and the titration queue is the long
         one. Realistic wait times, sourced AND dated. Bridging
         prescriptions. What to do while you wait.

      4. FAQs — Real questions people are actually asking, answered
         plainly, sourced where checkable. Grows over time. Includes
         an "Ask a question" form — see below.

    The footer — ONLY on the landing page (/waiting-well), at the
    very bottom. Not on the four pill pages. Not in the pills.
    Contains, in this order:
      - the Bosly logo
      - "Sponsored by Bosly"
      - "Your digital butler"
      - one concise sentence of what Bosly helps with
      - a link to Bosly
    This is the only place Bosly appears on the entire site.

    The "Ask a question" feature (FAQs page):
      - A simple public form: one textarea, one submit. No account,
        no email required.
      - POSTs to /api/waiting-well/question.
      - Writes to waiting-well-questions.jsonl beside
        unknown-intents.jsonl on the mount.
      - The orientation reads it and shows "Waiting Well: N new
        questions."
      - Questions are answered by hand (sourced, cited), added to the
        FAQ by hand (editing the .tsx), and marked answered.
      - Spam defence at first: honeypot field plus a length limit. If
        abused, add rate limiting.
      - No auto-answering. Medical-adjacent content is written by a
        person.

    Constraints:
      - Public, accessible without login. MUST be added to the
        middleware's isPublicRoute list, or it redirects to sign-in.
        See accord.middleware_public_routes.
      - Lives in the app/(marketing)/ route group with the other
        public pages. Route group /waiting-well, five routes.
      - Start as plain pages: text, links, headings. No chatbot, no
        quiz. Live and linked beats perfect.
      - Stays on the community and resources side of the line. Not
        clinical, not diagnostic, no implied medical judgment. The
        ADHD taskforce has recommended regulation and quality
        standards for ADHD service providers; the page must not look
        like one.
      - No first-person voice anywhere on the page. The lived
        experience lives on social media.
      - The page must not promise more than Bosly does today. The
        footer says what Bosly helps with, not what it will do. See
        accord.admin_assistant_direction.

    Success. Not thousands of users. A handful of the right people.
    Track clicks from the Instagram bio. Adjust framing if it is not
    used.

    THE CHECK — gov.waiting_well, in bosly-gov. The whole point: the
    page evolves, and the check stops it rotting when attention
    moves elsewhere. Slow tier, not fast: it makes HTTP requests to
    external sites, which must not slow or fail the fast tier.
      - HEAD-requests every external link; reports non-200.
      - Reads machine-readable markers in the page source: each
        figure/claim carries its source and the date last verified.
      - Flags any figure not re-verified within a set horizon
        (e.g. 30 days).
      - Reports in the orientation: "Waiting Well: 1 broken link,
        2 figures need re-verifying" or "all clear."
      - Same split as gov.accord_compliance: mechanical drift
        checked, prose reviewed by hand.

    BEFORE BUILD: verify the external claims — the assessment
    waiting figure and its source; the Right to Choose mechanics
    against current NHS England guidance; the medication wait times
    (Psychiatry UK titration, referral processing) with dates; and
    that every resource link resolves.

    Raised 28 Sept. Revised 9 Oct: reframed from lead magnet to
    public resource; four pills instead of six sections; five routes
    instead of one; the self-checking system; the Ask a question
    feature; no first-person voice; the Bosly footer on the landing
    page only.


[x] [DECISION] accord.admin_assistant_direction — Bosly should
    eventually do the admin, not just hold the data. Today the pills
    store and the chatbot answers counts, dates, and statuses. The
    direction is an assistant that acts: chases invoices, watches
    deadlines, drafts the boring replies, handles the follow-ups.
    This is the concrete form of the Accord's "liberation engine"
    line.
    CLOSED 8 Nov: decided — vision; realised by the receptionist, not a task

    Not built now, and not promised on any user-facing page. But it
    is the thing the Waiting Well page bridges toward, and it is the
    reason that page is worth building.

    Decide the shape before it appears in marketing: what "does your
    admin" means, concretely, and which pills it spans. Raised
    28 Sept.


[ ] [LIVE] ops.monitor_route_roster — bosly-monitor's route roster
    (the check labelled "Phase 3-8") drifted. On 30 Sept it emailed
    a failure: 6/7 route files present. The missing file was
    /api/bosly/preferences, deleted on purpose in 0b3f9d7
    ("fix(chat): remove dead preferences endpoint references"). And
    the roster did not know about /api/bosly/enrich-contacts, which
    exists. So the roster was wrong in two directions at once.

    The check fired correctly — something had changed — but the
    change was intentional and nothing updated the list. Same class
    as the Accord drift: a hardcoded list that nothing reconciles
    with reality. Fixed 30 Sept by correcting the list to the seven
    real routes and dropping the stale "Phase 3-8" label.

    DURABLE FIX (decide later): the roster names files. A roster
    that derives from the directory cannot go stale. If this
    happens again, derive the expected set instead of hardcoding it.
    Raised 30 Sept, from a bosly-monitor email at 03:15.


[ ] [LIVE] ops.architecture — The principles the build decisions
    hang from. Written down because every argument about a feature
    will come back to one of these.

    1. One app, many tenants. Bosly Accord is the platform; the
       products are toggles inside it. A client logs in once and
       sees what they've paid for. Not five apps with five logins.
    2. Isolated data. Each client's data is separate at the
       storage layer — separate databases, separate keys, separate
       memory directories. Not "we have access controls"; the data
       is not together in the first place.
    3. Shared inference. One model serves many clients. Each
       request carries its client's context. The model is the
       expensive part and is paid for once, not once per client.
    4. No cloud. Ever. The client product runs on hardware Bosly
       controls. The reason the product is worth anything is that
       the data never leaves a machine the client's supplier
       controls. If it outgrows the box, the answer is a bigger
       box or a second box, both owned. Not a rented one.
    5. Scale is vertical until it isn't. One machine, upgradeable
       pieces. The GPU is the swappable heart; RAM, storage, PSU
       are independent. Current-gen motherboard so the next
       generation is a swap, not a rebuild.

    Read this before proposing a feature that touches storage,
    auth, or hosting. If the proposal breaks one of these, it's
    not the feature that's wrong, it's the proposal.


[x] [LIVE] ops.external_services_degrade_honestly — DONE 17 Dec (q118, QUEUE-26) for sign-up, sign-in and forgot password: they say so when Bosly's mail server is down, instead of Check your email. Test says-when-email-fails. Was: FOUND 19 Oct.
    Three times today an external thing failed and the system lied
    about it:

    - pm2 restart did not reload changed Python; the service kept
      running old code and reported 'online'.
    - Cloudflare Access looked configured but was not attached;
      gov.bosly.app went straight through with no login.
    - All three Overpass mirrors 502'd or timed out; the lead
      scout printed '0 businesses found', which looked identical
      to a real zero.

    The rule: when an external service fails, say so. A zero result
    and an outage are different states and must read differently.
    The lead scout now does this ('this is an endpoint problem,
    not a zero result'). The pm2 note is: use delete + start, not
    restart. The Cloudflare note is: attach the policy and save
    the application, or the login never appears.

    General: any code that calls something outside the process
    must distinguish 'it failed' from 'it returned nothing'.


[ ] [LIVE] accord.lead_machinery — FOUND 19 Oct, forgotten. A
    real lead pipeline already exists in Accord, built for the
    gardening business, and it was not in the plan. Three files:

    lib/auto-lead.ts (5.4 KB) — maybeAutoLeadFromConversationId:
    reads a conversation, decrypts the inbound message, checks
    whether it is already linked to a card, and if not, creates a
    lead card from the contact. The card carries the source
    (email / WhatsApp / Instagram / Facebook / phone / website),
    the contact details, and the first meaningful line of the
    message as the title.

    lib/leadSources.ts (110 B) — the six-source taxonomy.

    .data/lead-values.json — per-lead values. Eight entries now
    (hedge trimming £80, patio cleaning £150, ...). Used to
    prioritise; probably test data but the structure is real.

    Wired into the app: app/api/user/route.ts:24 exposes
    leadSources, so this is live, not dead code.

    THREE THINGS CALLED "LEAD", and they must not be conflated:
      1. accord.lead_machinery (this) — the gardening business's
         inbox-to-lead capture and valuation. Live in the app.
      2. ops.consultancy Phase 3 — the scouting script that finds
         businesses with no website. A script, not the app.
      3. The Executive's business memory (things store) — holds
         leads among everything else. A store, not a pipeline.

    They could meet one day: a gardening lead is a thing, and
    could live in the things store. But they are different jobs
    today, and the plan should say so before the word "lead"
    hides the difference.

    Not touched by today's work. Recorded so it is not forgotten
    again.


[ ] [LIVE] ops.scout_persona_filter — FOUND 29 Oct. The LinkedIn tip:
    run scout candidates past personas before acting.

    THE TIP: a contact suggested personas-as-a-filter — create distinct
    points of view, run leads through them, see what they say. The
    second half (self-healing) waits: it needs a deterministic check
    that can say whether a verdict was right, and that doesn't exist
    yet. A healer on an unproven filter is the same mistake as raising
    a number without evidence.

    THE SHAPE: three personas (the skeptical café owner, the busy
    hairdresser, the one who hates booking pages), one question each,
    a structured verdict: interested / not / maybe, one line why. The
    scout's ranking shows the persona verdict alongside — a high rank
    with three "not interested" is visible, and that's the useful part.

    WHY BUILD IT: MiroFish is a heavyweight (OASIS, GraphRAG, Zep,
    Docker, two API keys, Flask + Vue) — the scout needs ~100 lines,
    not that stack. Prior art proves the small version: personas in,
    structured verdict out. The value is in the skeptical personas, not
    the agreeing ones — if all the personas think like me, the filter
    says yes to everything I already believe.

    NOT NOW: the loop is first. This waits for the butler to run it.


[x] [LIVE] ops.lead_workflow — DONE 4 Nov. THE WEEKLY LEAD LOOP.

    WHAT THIS IS, IN ONE LINE: a digital butler. A personal PA for
    the founder's life and work — the thing that holds the threads,
    does the admin, and brings back the work without being asked
    twice. This entry is the first real job that proves it: finding
    clients for the consultancy, from search to sent email, with
    the founder in the loop at every gate.

    THE SEQUENCE, with trigger and guard for each step:

    1. THE SCRIPT RUNS (weekly, cron). The lead-gen script from
       ops.consultancy Phase 3 runs Sunday night. It reads public
       data, writes a CSV, exits. Nobody watching. The script is
       read-only against the internet; it writes one file. No
       guard needed — it cannot touch anything else.

    2. THE EXECUTIVE NOTICES (on startup or first message). A
       timestamp check: is lead-scout.csv newer than the last time
       I read it? If yes, read it and brief the founder: "3 new
       candidates. Company X has no site and takes bookings by
       phone. Company Y has a site but no booking. Company Z looks
       too big. Want the details?" That is the morning briefing,
       applied to leads. Read-only.

    3. PERMISSION TO RESEARCH. The founder says "go on then" or
       "research these three". Asking is granting. The Executive
       reads each site, checks their presence, works out the fit.
       Read-only — fetching a page doesn't need permission.

    4. THE FOUNDER'S OWN SEARCH. Deliberately in the loop. The
       Executive's research is an input, not the answer. The
       founder looks too.

    5. PERMISSION TO DRAFT. The founder says "draft the emails".
       The Executive writes one per company, adapted to each,
       using the specific findings from step 3. It does NOT send.
       Draft is text; it is not an action on the world.

    6. THE DRAFT COMES TO THE FOUNDER. send_draft_to_me emails the
       drafts to jr-arnott@outlook.com (the address the monitor
       already uses). SMS is later. The point: the founder reads
       the draft while on the phone to the Executive, or walking,
       or away from the desk. Two channels, one loop.

    7. THE FOUNDER APPROVES, and only then: send_email. Guarded.
       Requires an explicit "send it". Each lead becomes a thing
       in the business memory — ID, company, what was found, the
       email sent, the outcome, the date. The "each lead gets an
       ID; note the outcome" loop from Phase 3, made real.

    THE PROACTIVE TRIGGER IS A FILE, NOT A TIMER. The Executive
    does not hold a scheduler. It checks "is this file newer than
    the last time I read it?" A small state file records the
    last-read timestamp. That is the whole proactive loop, and it
    is about 20 lines. It means the Executive cannot forget to
    run; the cron does. It means the Executive only acts when
    there is something new.

    THE GUARDS, in one place:
      - The script: writes one CSV, reads public data only.
      - Step 2 (notice): read-only.
      - Step 3 (research): fetch, read-only.
      - Step 5 (draft): produces text, no action.
      - Step 6 (send draft to founder): sends to the founder only.
      - Step 7 (send email): guarded, requires explicit approval.

    WHAT THIS NEEDS TO BUILD, in order:
      [ ] The business memory (Step 1 of the Executive build
          order). Leads are things. Every step after this writes
          a thing.
      [ ] The scouting script as a cron job. The script is Phase 3
          of ops.consultancy; the cron line is new.
      [ ] The "new CSV" pickup in the Executive. Timestamp check,
          read, brief.
      [ ] draft_email tool. The model drafts, the tool returns
          the text.
      [ ] send_draft_to_me tool. Emails the draft to the founder.
      [ ] send_email tool. Guarded; requires explicit approval.

    WHY THIS IS THE FIRST REAL JOB. It is concrete, it pays
    (it finds clients), it exercises every part of the Executive
    (notice, research, draft, ask, send, record), and every step
    has a natural gate where the founder stays in control. Build
    this, and the Executive is a working PA. The rest — calls,
    admin, the voice — is more of the same with different tools.

    DONE 4 Nov. The scout now finds, audits, matches to Companies House,
    scores the gap, maps it to a service, blocks the sole traders, and
    hands the butler a four-email sequence. In Northumberland: 7,659
    elements, 1,616 with a gap, 247 matched, 24 lawful email rows, each
    with a service and a follow_up_due. The gap is the signal — no
    website (5), no booking (bookable trades only), no real email (3),
    no contact page (2), old build (2) — and a sentry/wixpress address
    is noise in email_found and a gap in the score. The 15-cap is gone;
    a cap on a work queue is a cap on income. follow_up_queue returns
    who is due today. THE GOOGLE PASS waits for a key
    (ops.scout_google_after_rank); THE FIRST EMAIL is Capelli Hair
    Design (ops.the_first_email).


[ ] [LIVE] gov.executive_orientation_and_reporting — DEFINED 19 Oct.
    How the Executive briefs, reports, and asks permission.

    ORIENTATION IS ABSORBED, NOT DELETED. The `bosly` command
    becomes a thin wrapper that asks the Executive. The Executive
    runs the same checks, reads the plan, the memory, and the
    business store, and answers "what's going on?" in
    conversation. That is the morning briefing: what broke
    overnight, what needs a decision, what can wait. The founder
    says "off you go" — that is permission — and the Executive
    fixes it, with the Custodian's checks confirming the fix.

    THE THREE REPORTING CHANNELS, escalating by urgency:
      1. Email — the default. What it did, why, how, whether
         action is needed, and a severity: low / medium / high /
         critical. Low/medium say "no action needed"; high/
         critical say "ACTION NEEDED" and say what.
      2. In-conversation — when the founder is in the UI. The
         tool-call events already do this; results follow.
      3. Phone call — later, when connected. For time-sensitive
         and high-value: "I found a client, this is time-
         sensitive, do you want me to email them?" An email takes
         a day; the opportunity does not.

    THE PERMISSION MODEL: ASKING IS GRANTING. "Find me companies"
    is permission to search. "Off you go" is permission to fix.
    But sending, posting, deleting, spending — always a question
    first, with the proposed action stated plainly. Sensitive
    actions get a question BEFORE the action, not a report after.

    Build needs: the report tool takes severity and needs_action;
    the permission rule in tools_prompt.txt (done 19 Oct); the
    `bosly` command changed to call the Executive's briefing.


[ ] [LIVE] ops.bosly_executive — THE CHIEF OF STAFF. The
    conversation that holds the whole of the digital side of the
    business so the founder's ADHD doesn't have to.

    WHAT IT IS, IN THE FOUNDER'S WORDS. "It will save me from my
    ADHD, and keep on top of all of the digital stuff for me."
    You talk to it like a person. It talks back. You plan
    together, and the plan persists — not a chat that scrolls
    away, but PLAN.md itself, written as you go. You dump
    everything that's in your head, and it catches it.

    WHAT IT DOES — THE JOBS IT HOLDS. Each of these is a thing
    the founder currently does by hand, or drops:

    - The morning briefing. "What's going on today?" — the
      calendar, the inbox, the plan, the leads, in one answer.
    - The dump. Everything in the founder's head, said out loud,
      held. The day, the clients, the builds, the ideas. So the
      ADHD doesn't have to hold them.
    - The plan. Planned together, written to PLAN.md, and
      remembered. The plan entry the Custodian wrote today is
      the first piece of this working.
    - "Leave that with me." The founder goes shopping. It works.
      It calls: "I found the client for that build, I've done X,
      Y, Z, shall I go ahead?" Yes or no, or "what happened?"
      and it tells you.
    - Failure, handled. "That didn't work, but I've rolled it
      all back. Everything's safe. Should we work out what
      happened?" Rollback must be real, not claimed, and it must
      report when it rolled back.
    - Call notes. It listens to client calls, specialist calls,
      the hairdresser. It records the useful facts and reads
      them back.
    - Client portfolios. "This client is a hairdresser, they
      need X and Y." It knows that, remembers it, builds from
      it.
    - The digital admin. Email, follow-ups, invoices,
      notifications. The threads that fall through the cracks.
    - Leads. Businesses that look like a good fit, researched
      and brought back.
    - The interface to everything. Accord, Keep, Custodian, the
      consultancy. One way in. "What's going on?" dips between
      all of them and answers.

    WHAT IT IS NOT: not a chatbot, not a command line. A
    persistent colleague that knows the business and the person
    running it. And not the verifier — the Custodian verifies.
    The Executive proposes and acts; it cannot verify its own
    work.

    IT IS ALSO A PRODUCT. The same shape, tuned to each client.
    A hairdresser's chief of staff is the same architecture,
    different instance. The Executive the founder builds for
    themselves is the model for the client version. This is why
    it is built first — it is the founder's tool and the
    template for the product.

    BUILD ORDER — the current sequencing, written 19 Oct. Each
    step is useful on its own; each teaches what the next needs
    to be.

    The Custodian is the foundation. The Executive reuses the
    Custodian's four tools (read_file, append_plan_entry,
    save_memory, run_check) and its guards, and adds six of its
    own (save_thing, read_thing, find_things, link_things,
    draft_email, send_draft_to_me, run_lead_scout, read_leads,
    send_email — ten in all). Every Executive action goes
    through a guard, and the guards are one pattern, not two.

    UPDATE 19-20 Oct: ten tools now, not four. The Executive
    does have tools of its own; the Custodian's are the
    foundation, not the whole. The four
    Custodian tools above, plus six Executive tools:
    save_thing, read_thing, find_things, link_things (the
    business memory), draft_email, send_draft_to_me,
    run_lead_scout, and send_email. All in routers/tools.py,
    same {ok, result|error} shape, same guard pattern. The
    Executive does not have a separate tool registry — the
    tools are one list, and the guards are one pattern.

    STEP 1 — THE BUSINESS MEMORY. [x] DONE 19 Oct.
    routers/things.py: a SQLite store of "things" — kind (free
    string: client, lead, project, idea, draft), title, status,
    body (markdown), tags. Accent-insensitive search ("Cafe"
    finds "Café"). Four tools: save_thing, read_thing,
    find_things, link_things. 16-case self-test. 17-case
    tool-wrapper self-test.
    DONE WHEN: the Executive can answer "who are my clients
    and what do they need?" from the store — verified: it
    found the Café Corner lead by name and read the email
    from the record.

    STEP 2 — THE MORNING BRIEFING. [~] PARTIAL 20 Oct.
    Read-only. Calendar, inbox, plan, business memory. One
    answer. No actions.

    BUILT:
      - The pickup (routers/pickup.py) — notices a new scout CSV.
      - routers/ecosystem.py — ecosystem_state(section), one reader
        for the whole ecosystem: plan, things, scout, capsules.
        Verified: "What is going on today?" returns a real picture
        from all four working sources in one tool call.
      - The accord section is present but says 'not yet — needs the
        session token'.

    STILL OPEN: the accord sections (calendar, inbox, invoices)
    need the session token (gov.executive_access). Until then the
    briefing covers plan, things, scout, and capsules.

    DONE WHEN: the founder asks "what's going on today?" and gets a
    real answer drawn from the plan, the business memory, the
    scout, AND Accord's calendar and inbox.

    STEP 3 — THE PROACTIVE LOOP. "Leave that with me." A task
    queue, a scheduler, a report-back path. The Executive works
    while the founder is not watching, and calls back with
    what it did. Real rollback, visible: if it acted, it must
    be able to undo, and it must report when it rolled back.
    WHY THIRD: it is the biggest piece and the one where the
    balance of powers matters most. Every action goes through
    the Custodian. It depends on steps 1 and 2: there is
    nothing to work on proactively until the Executive knows
    the business and can brief on it.
    DONE WHEN: "leave that with me" produces a real report
    later, and a failure produces a real rollback and a
    real explanation.

    STEP 4 — EMAIL AND CALLS. The integrations. Drafting
    first (the Executive writes, the founder approves, it
    sends). Listening later (call transcription and notes).
    WHY FOURTH: it needs the proactive loop to be useful —
    drafting an email that waits in a queue is a draft; the
    loop is what makes it a chief of staff that handles the
    admin.
    DONE WHEN: a client email arrives, the Executive drafts a
    reply, the founder approves it, it sends.

    STEP 5 — THE VOICE. Text-to-speech first (it speaks, you
    listen). Listening last (it hears the call). The wrapper,
    not the substance.
    WHY LAST: the substance comes first. By the time the
    voice is built, the Executive will already be useful by
    text. The voice is the way in, not the thing itself.
    DONE WHEN: the founder talks to it and it answers by
    voice, from the same business memory.

    EARLIER SEQUENCING (superseded 19 Oct, kept for the
    history — the first three are now done):

      1. Text interface, working, used daily. Talk to it; it
         writes to the plan and memory through Custodian tools.
         This is "stop being the courier" and it's close —
         Custodian already has the API and the UI (broken).

         [x] UI connects and answers — DONE 19 Oct. The UI was
         calling /gov/api/*, but do_GET and do_POST exact-matched
         /api/* routes. /gov/api/chat/stream 404'd and
         /gov/api/health returned index.html via the static
         fallback. One strip at the top of each handler fixed it.
         Verified: the Custodian UI answers a message with real
         context from the manifest and memory. Commit a89fef6.

         [x] Tools: the conversation can read the plan, write a
         plan entry, write a memory entry, read a file, run a
         check. DONE 19 Oct. routers/tools.py, 13-case
         self-test. read_file and append_plan_entry tested end
         to end through the UI; save_memory and run_check
         untested but built.
      2. Tool loop. It reads the code, proposes patches, runs
         the checks. Now it builds with you.

         [x] Tool loop — DONE 19 Oct. routers/tool_loop.py,
         8-case self-test. Wired into /api/chat,
         /api/chat/stream, and /api/project/{slug}/chat (the
         endpoint the UI uses). Verified through the UI.
      3. Email and admin. It drafts, you approve, it sends.
         First "saves me time" feature. — moved to Step 4 above.
      4. Client memory and portfolios. It remembers the
         hairdresser needs X. — moved to Step 1 above.
      5. Text-to-speech. It speaks to you. Easier than listening,
         high value. — moved to Step 5 above.
      6. Listening (call transcription). Last, because it's the
         hardest and the most likely to disappoint. By the time
         it's built you'll know whether the product works. —
         moved to Step 4 (later half) and Step 5 (last) above.

    The rule that makes it safe: the Executive cannot verify its
    own work. Every action goes through Custodian checks. When
    the Custodian says no, the Executive reports it; it does not
    route around it. This is the balance of powers — see the map
    at the top of this file.

    Unattended action requires real rollback. If it acts while
    the founder is not watching, it must be able to undo, and it
    must tell the founder when it did. Claimed rollback is not
    rollback. That is a build in itself.

    Priority: build first. It's the founder's tool and the model
    for the client version.


[ ] [LIVE] ops.bosly_receptionist — THE AI RECEPTIONIST. The
    first client-facing toggle. Bounded, and that's the point: a
    workflow, not a general assistant.

    What it does: answers the call, transcribes, classifies
    intent (book / enquire / complaint / other), books or routes,
    logs the call. Same workflow for every client, with their
    rules and their calendar.

    Why it's bounded: it's a workflow, so it can be specced,
    built, and verified. Unlike the Executive, it has a finite
    list of jobs. That's why it's second: the Executive teaches
    the tooling, the Receptionist proves it on a client.

    Pricing: £1,000–£1,500 build + £250–£500/month ongoing,
    priced per client against the human equivalent
    (£1,200–£1,500/month for a human receptionist). Same
    principle as every toggle: the ceiling is what the human
    costs, the floor is what the client can bear. Price each one.

    Deadline: January. The first thing a hairdresser (or any
    small business drowning in phone admin) will pay for.

    Build order: spec the workflow first. The code is mechanical
    once the spec is right.


[ ] [LIVE] ops.training_set — THE FRAME. The plan, the memory,
    and the capsule are not admin. They are the training set.

    Long-term intent: Bosly becomes its own AI — a model shaped
    by the founder's decisions, reasoning, and corrections, fine-
    tuned on the accumulated data. Not trained from scratch;
    steered by everything written. Same base, different shape.

    What that needs:
      - Plans (decisions and why). Have these.
      - Memory entries (lessons, patterns, incidents). Have
        these; consistent style matters.
      - Decisions with reasoning. The gold. In plan entries and
        in conversations.
      - Corrections (the "no, not that" moments). Most valuable,
        because judgment is mostly knowing what not to do.
      - Domain knowledge (investing principles, ethical
        exclusions, UK compliance, the consultancy offer).

    What's missing: conversations as data. The reasoning that
    produced the entries is where the learning is, and right now
    it evaporates. The capsule is the attempt to hold it. The
    habit is not yet as strict as the plan or the memory. It is
    the one to strengthen — the plan holds the result, the
    capsule holds the thinking, and the thinking cannot be
    reconstructed after the fact.

    Retrieval first, fine-tuning second. The thing that makes
    an assistant feel like yours is mostly that it remembers
    your context. The memory system is retrieval. The fastest
    path to "Bosly feels like Bosly" is better retrieval, not a
    bigger model. Fine-tuning comes after.

    The data must be clean to train on. The memory schema check
    is the model: a model trained on malformed entries learns
    the malformation. The checks that keep the system honest
    are the checks that keep the training data good.

    Write for yourself, not for the model. The training value
    is a side effect of writing well, not a reason to write
    differently. If plan entries start being written as training
    data, they stop being good plan entries, and the thing that
    made them valuable is lost.


[ ] [LIVE] ops.hardware_plan — The box. And the constraint that
    shapes it.

    Constraint: no cloud. The client product runs on hardware
    Bosly controls. See ops.architecture, principle 4. This is
    not a cost decision, it's the promise the product is built
    on. AWS was used and removed because control of the machine
    is the whole point.

    Now (personal/first-few-clients box): £1,200–£1,500.
      - GPU: used RTX 3090 (24GB) is the sweet spot. Runs a
        14B model comfortably, 32B quantised. The single
        decision that matters most.
      - RAM: 32GB minimum, 64GB if running assistant + voice +
        model together. Cheap, max it.
      - CPU: mid-range Ryzen. Don't over-spend.
      - PSU: 1000W. Over-specify now so a second GPU later
        doesn't need a swap.
      - Storage: 1TB NVMe.
      - Motherboard: current-gen. The one place not to save
        money — it determines how easy every future upgrade is.

    Later (the platform box, when 5+ clients are real): a bigger
    server for the client tenants. One machine, many tenants,
    isolated data, shared inference. Not 50 machines; not cloud.

    Upgrade path — the pieces age independently:
      - GPU: swap when the model grows or clients need more.
      - RAM / storage: add sticks / add an NVMe. Cheap.
      - PSU: already sized for a second GPU.
      - CPU: ages slowest; only swap with a motherboard jump.
      - Motherboard: current-gen buys 5 years of easy upgrades.

    Home server runs inference, not training. Fine-tuning is done
    rarely, on rented GPU hours, from data accumulated locally.
    Home machine runs it; cloud trains it, occasionally.


[x] [LIVE] accord.invoice_mobile_layout — DONE 29 Nov (138c0a6). Line items in two rows on phones; preview table scrolls. Was: The line-item row in
    the Accord invoice editor is squished on mobile. It stacks
    (flex-col sm:flex-row, patched 19 Oct), but each input is
    still tight and the columns are hard to read on a phone.
    Deferred because the founder is the only user right now.
    Fix: proper mobile form layout — labels, or a two-column
    grid, or a mobile-specific row shape. Also affects the
    preview table (5 columns on a phone).

    Also found: components/workspace/InvoicePreview.tsx is dead
    code — nothing imports it. It was patched on 19 Oct before
    that was discovered, and the actual preview is inline in
    InvoiceEditor.tsx. Decide: delete it, or wire it in as the
    real preview.

    Also found: two invoice tools (app/(marketing)/invoice — free,
    public; components/workspace/InvoiceEditor — the Accord one).
    They don't share a line-item type or a render. Every invoice
    change must be made twice. Consider unifying the LineItem
    shape at least.


[x] [LIVE] ops.consultancy_design — DONE 6 Nov. The front door looks correct,
    not striking. The structure and copy are settled; the gap is
    visual — proportion, rhythm, weight, motion. A page worth hiring
    from, not just a working page.

    THE LOOP: Claude Pro can see images, which nothing else in the
    stack can. Screenshot the page, ask what's off, change one thing,
    screenshot again. The visual feedback loop closes in a chat
    interface, not in code.

    SETUP: a Claude Pro account (~£18/month, separate from the API
    key Gov already uses). Pro is the tier with Claude Design.
    Business expense, not personal.

    THE JOB: not a rebuild. The page is a headline, an about
    paragraph with a photo, three capability cards, a form, and a
    footer. The work is making those feel decided rather than safe.
    Reference-led — find a page that feels right and build to that
    structure, not to "make it better".

    Raised 10 Oct.


    DONE 6 Nov. The page was rebuilt for hierarchy, not decoration. The
    message first — "I help UK small businesses stop losing time and
    money to admin", the 32% / 1-in-4 proof line, one CTA. One image
    band, 32vh, scroll on mobile and fixed on desktop. About rewritten:
    the environmental science degree leading, the value stated, Bosly as
    evidence, the ADHD label gone. Three cards, one purple, a hover
    border and a half-pixel lift. The form sits on its own image and now
    emails contact@bosly.app with replyTo set to the enquirer — Reply
    goes to the business owner. The site was in Accord, the SMTP was
    already configured, and no browser-Claude subscription was needed.

[ ] [LIVE] ops.consultancy_sales_sequence — How a lead becomes a
    client. Five stages, and the order matters. The instinct is to
    send the demo first; the right move is to earn it.

    STAGE 1 — THE DAY ZERO EMAIL. The observation, from the lead-gen
    tool. No link, no demo, no ask beyond a reply. One or two a day,
    not ten. The purpose is not to sell — it is to get a reply.
    Deliverability note: a first cold email with multiple links drops
    inbox placement from 89% to 58%. So: no link in the first email.

    STAGE 2 — THE REPLY. They respond. You say what you noticed, and
    ask for a call. "What I found from the outside is probably not
    the whole picture — can I ask you a few questions?"

    STAGE 3 — THE DISCOVERY CALL. 20/80 — you talk 20%, they talk
    80%. This is a consultation, the skill from 20 years of
    hairdressing. Five questions, same for every vertical, different
    words:

      1. Where does the admin eat the most time?
      2. What falls through the cracks most often?
      3. How do you handle that now? (The workaround. If the answer
         is "I remember it" or "it's in my head", that is the gap.)
      4. If you could only fix one, which would make the biggest
         difference? (Everyone has a list. You need the one.)
      5. If that were fixed, what would change? (Not a price —
         the outcome. You repeat their words in the demo.)

    Vertical variants: hairdresser — missed calls; plumber — quotes;
    dentist — no-shows; agency — hours tracking. Same five, different
    words.

    Write down their exact phrases, not your summary. "I lose the
    Saturdays" goes in the demo email, not "reduced admin burden".

    Do not solve on the call. The urge is strong and it is the
    craftsman's urge — you see the problem, you know the fix, you
    want to show your work. It is mistimed. The fix belongs in the
    demo, where it is evidence, not in the call, where it is talk.

    STAGE 4 — THE CLOSE. A summary and a next step. Nothing else.

      "That's really useful — thank you. Let me make sure I've got
      it right. The thing costing you most is [their words]. It's
      happening because [what they said], and right now you handle
      it by [their workaround]. Have I got that right?

      Leave it with me. I'll put together something that shows what
      this could look like — nothing you have to commit to. I'll
      send it over in the next few days."

    The summary is the close. Saying their problem back accurately
    is what makes someone want to work with you — not the solution.
    "Nothing you have to commit to" removes the pressure. "In the
    next few days" buys the time to build, and is a reason to email
    again.

    If they push — "what would you actually do?" — the answer is:
    "A few things, probably. But I'd rather show you than tell you.
    Give me a couple of days."

    STAGE 5 — THE DEMO. Built after the call, not before. This is
    the whole point of the order: a demo built before answers what
    you think they need; a demo built after answers what they told
    you. One per vertical, reused — the hairdresser demo goes to
    every hairdresser who takes a call. But it is sent only to
    someone who has already talked to you.

    The demo shows the OUTCOME, not the website. A hairdresser does
    not want a prettier website; they want the phone answered at
    9pm and the booking in the calendar. Lead with that.

    Delivery: a YouTube thumbnail embedded in the email as an image,
    hyperlinked to a two-minute video. One link, to a reputable
    domain. A Loom — your face, your voice, their problem — beats a
    static site every time. Keep it under three minutes.

    THE COST PER INTERESTED COMPANY: about an hour. 5 min email,
    2 min reply, 30 min call, 15-30 min demo, 5 min send. And the
    first three stages filter hard — most will not reply, and the
    ones who take the call have qualified themselves.

    Raised 11 Oct.


[ ] [LIVE] ops.consultancy_contract_terms — The foundation of the
    client agreement. Not the full contract — the decisions that
    shape it. A solicitor reviews the wording before it is used; this
    is what it has to say.

    THE OFFERING, FOUR PARTS SOLD AS ONE RELATIONSHIP:
      Audit        £500-2,000, one-off. The entry point.
      Build        £2,000-5,000, one-off. Website, receptionist, or
                   setup.
      Retainer     £200-500/month. Maintenance, hosting, updates,
                   care.
      Licence      Bosly owns the software; the client uses it.

    THE TERM. Twelve months, then rolling monthly. The year recovers
    the build cost and filters for serious clients. The roll after
    keeps it flexible.

    OWNERSHIP, STATED PLAINLY:
      - The website and any software built by Bosly Ltd remain
        Bosly's. The client holds a licence to use them.
      - If the client cancels or does not renew, the software is
        taken offline at the end of the billing period. Written
        explicitly, not implied.
      - The client's data is the client's. Handed over on exit, in a
        usable format. Always. This is the same principle as Bosly's
        export, and it is a selling point.
      - The domain is the client's, always. If they have one, they
        keep it. If they don't, they register it themselves. Bosly
        never holds a domain as ransom — that is a business risk as
        much as an ethics one: "my web guy held my domain hostage" is
        the most damaging story a local consultant can have, and it
        kills the referrals that are the growth engine.

    THE BUYOUT. At any point the client can pay a one-off sum to own
    the software outright and stop the subscription. Removes the "you
    own nothing" objection, and is a route to a larger single payment.
    Most will not take it.

    ON EXIT. Find out why they are leaving, and note it. Three
    clients leaving for the same reason is a product problem; a
    business closing is nothing. The exit conversation is a signal,
    not a retention trick. Then let them go cleanly — data handed
    over, software down, domain untouched.

    NOT YET DONE: the full wording, and a solicitor's review. This
    entry is the decisions; the document comes when a client is
    close, so it does not drift while it waits.

    Raised 12 Oct.


[ ] [LIVE] ops.monitor_alert_fallback — bosly-monitor's only alert
    channel is the nodemailer email, sent via node. The script loads
    nvm and sets PATH so node is found under cron, and that works
    today — the 29 Sept alert arrived. But if node were ever
    genuinely missing, the alert would be lost with only a stderr
    WARN that cron discards; the header comment acknowledges this
    ("Without node, the checks can still run but alerting is
    unavailable"). A monitor whose only alert channel can silently
    fail is fragile. Durable fix: also append failures to a log
    file, so a failure leaves a trace regardless of the email path.
    Not broken today — recorded 30 Sept while fixing the roster and
    the alert email's newline bug.
    Raised 30 Sept.


[ ] [LIVE] accord.plan_column_layer2 — UPDATED 1 Oct. The reads
    are gone. `plan` is no longer read as a tier anywhere
    (commit b7acb0f): auth/me and user no longer select it;
    data-health/check reads subscriptionTier only. What remains
    is the column itself and the migration to drop it.

    Remaining:
      - app/api/onboarding/save/route.ts is dead (nothing
        references it). It was the only writer of `plan`.
        Archive to legacy/ per the /onboarding/activate
        precedent (21 Sept).
      - Drop the `plan` column in a migration, backed up first.
      - app/api/user/usage/route.ts has no callers and
        hardcodes plan: "trial". Whether it is dead or a future
        feature is undecided (1 Oct). Nothing reads it, so it
        does no harm; decide when the feature is next touched.
    Then drop the `plan` column in a migration, backed up first.

    Durable fix: a gov check that fails if any tier decision
    reads `plan`. Same class as gov.naming_honesty — a name that
    asserts a meaning the column does not have.
    Raised 1 Oct.


[x] accord.cross_pill_propagation — DONE 9 Dec (q34). Every emitDataChanged names a kind (FinancePill sent none four times), every emitted kind has a listener, CalendarPill hears calendar, ContactsPill hears contacts; test data-events-reach. Was: PARTIAL 2 Oct. Half (b) is done. Writes in one pill do
    not update readers in another, or even elsewhere in the same
    pill, until a full page reload. Seen 30 Sept: a calendar-created
    invoice did not appear in Finance until reload (fixed with a
    bosly:invoice-created event); a new contact did not appear in
    the calendar picker; a new calendar event did not appear in the
    day view. The pattern is a window CustomEvent
    (bosly:invoice-created, bosly:open-invoice-editor), but it is
    applied ad hoc — most writes do not emit and most readers do
    not listen.
    PART DONE 8 Nov: invoice-created event; STILL OPEN: systematic emit/listen

    Two halves:
      (a) PROPAGATION — every create/update/delete emits an event;
          every list that shows the data listens and reloads. One
          shared module of event names and helpers, not ad-hoc
          strings (see pattern-20260930-duplicated-validators-drift
          — the same "copied, then drifted" risk).
      (b) REFRESH — DONE 2 Oct (bosly-1.0 318b99a). A home-screen
          PWA does not reload itself, so a deploy was invisible
          until the app was deleted and re-added. components/
          UpdateBanner.tsx checks /api/version on mount and on
          focus; if the build differs from the one the app
          loaded, it shows a refresh banner. Half (a), the
          cross-pill event propagation, remains open.

    Affects multiple pills — needs a sweep of the whole app, not a
    single fix. Raised 30 Sept.


[x] accord.invoice_aggregates_client_appointments — DONE 17 Dec (q121, QUEUE-26). The write side is proven on a scratch database: 4 requests at once on one job make 1 invoice. Found and fixed: Active's Prepare invoice did not mark the job billed, deleting an invoice did not give its jobs back, and Suggested was a broken guess. Test one-job-one-invoice. Was: READ SIDE TESTED 10 Oct,
    The write side is unproven. The schema (invoicedAt + invoiceId on CalendarEvent and
    two composite indexes), a shared nextInvoiceNumber in
    lib/invoices/numbering.ts, the read route (GET
    /api/invoices/unbilled?from=&to= groups unbilled events by contact
    with hours and totals), the write route (POST
    /api/invoices/aggregate creates one invoice and marks its events in
    a single transaction), the Unbilled tab in Finance, and the
    confirmation modal are all in.
    PART DONE 8 Nov: read side + schema + UI; STILL OPEN: prove the write side

    The two safety nets against double-billing are the pre-check
    (every event unbilled, owned, for the stated contact) and the
    conditional update with invoicedAt: null in the WHERE clause. If
    the count of updated rows does not match, the transaction throws
    and the invoice rolls back. The crux the original entry names —
    a billed state so a second press does not double-bill — is the
    invoicedAt column, set inside that transaction.

    TESTED 10 Oct. The Unbilled tab loads against real data, shows
    the clients, their hours, and their totals. Testing found two
    bugs that only appeared at runtime, both fixed in dda104d:
    contact names showed as "[encrypted]" because the read route
    returned the plaintext placeholder instead of the encrypted
    field, and the component fetched in a loop because its load
    callback depended on the whole useFeedback object, which is a
    new reference every render. The fix: the route returns the
    encrypted contact data, the component decrypts it, and the
    effect depends on fb.fail (stable) not fb.

    The aggregate route itself has not yet been run — no invoice has
    been created from the modal. That is the last untested step.

    Original entry follows.
    [ ] [LIVE] accord.invoice_aggregates_client_appointments — The
    calendar-to-invoice button creates one invoice from one event.
    The founder's actual workflow is multiple appointments for one
    client across a month, invoiced once. The button should
    aggregate a client's unbilled appointments, not one event.

    Design (agreed 30 Sept): aggregate by contactId over a
    calendar month, with an editable date range. So the default is
    the current month; the user can widen or narrow it.

    The crux: a billed state. CalendarEvent needs invoicedAt or
    invoiceId, set when an event is included in an invoice, so a
    second press does not double-bill the same hours. Without it,
    invoicing a client twice bills the same appointments twice.

    Also needed: a UI to show which appointments are included
    (and their total) before creating the invoice, rather than
    silently summing.

    Current state: one event -> one invoice. The feature works but
    does not match how invoicing is done. Raised 30 Sept.


[x] [LIVE] accord.invoice_sender_picker — DONE 17 Dec (q115, QUEUE-26). The dialog read a field the route does not send, so the choice never showed. It does now, and no mailbox is said before Send. Test send-from-choice. Was: The send dialog has a
    sender picker, shown when more than one connected account
    exists. Built 30 Sept but only exercised with one account;
    the dropdown path is unverified. When a second account is
    connected (e.g. a personal one), test that choosing it sends
    from that address. The backend (getTransporter fromAccountId)
    is done and rejects an unknown account rather than falling
    back. Raised 30 Sept.


[x] [DECISION] accord.unlogged_invoice_prompt — Chat-driven invoice detection. ORIGINALLY designed as: user asks "have I sent any invoices I haven't logged?", a server route reads the Sent folder and returns metadata only, the browser asks which to log. NEEDS RE-FRAMING: the chatbot is now a workflow engine without an LLM. Two options: (a) a workflow engine recipe that asks the browser to scan the Sent folder client-side; (b) wait for the local model. Lean: (a), since it's a deterministic pattern (read emails, count, ask browser to compare).
    CLOSED 8 Nov: superseded by the workflow-engine recipe



[x] [DECISION] accord.follow_up_prompt — Chat-driven follow-up. ORIGINALLY: user asks "which invoices need chasing?", the browser identifies overdue invoices from decrypted data, prompts to send, builds emails client-side. NEEDS RE-FRAMING: same shape as above. This is a workflow engine recipe, not an LLM feature. The browser does the identification; the workflow engine handles the intent.
    CLOSED 8 Nov: superseded by the workflow-engine recipe



[ ] [LIVE] accord.wellness_amount_check — Client-side anomaly check. ORIGINALLY: the browser computes per-client averages from decrypted data and surfaces anomalies locally. This is a workflow engine pattern. No LLM needed. Still valid as designed — the browser does the computation.



[ ] [LIVE] accord.email_relay_encryption — Option D for the email relay.
    Encrypt the email body client-side with a per-request
    throwaway key that the server decrypts in memory, uses for
    the SMTP call, and immediately discards. Server never holds a
    persistent view. Current state is Option B (documented
    transparently).


[x] [LIVE] ops.gate_private_hostnames — DONE 19 Oct. The Custodian
    and Keep were both publicly readable on the internet:
    gov.bosly.app returned 200 and /api/projects returned the
    names of all three repos; keep.bosly.app was equally open.
    Both are now behind Cloudflare Access (Zero Trust): a
    self-hosted application per hostname, an Allow policy
    matching jr-arnott@outlook.com, deny by default. Access
    remembers the browser for 24 hours, so a second hostname
    opens without a prompt once you have logged in once — that
    is SSO, not a misconfiguration. bosly.app (Accord) stays
    public, which is correct.

    What is not done: the tunnel's "Protect with Access"
    toggle (defence in depth — validates the JWT at cloudflared,
    not required for the prompt but worth turning on). Any new
    hostname added to the tunnel must be gated the same way
    before it goes live.


[ ] [LIVE] ops.security_posture — What Gov already covers, what the
    SAST and SCA tools add, and the rules file for AI coding tools.
    Written because the receptionist is being built, not because it
    might be. Security is decided before the build, not after.

    THE PRINCIPLE: AI output is a draft, not a finished product.
    Every line shipped is the founder's responsibility, whatever
    wrote it. The tooling exists. The discipline is the
    differentiator. Gov is the discipline.

    WHAT GOV ALREADY COVERS, mapped to the SHIELD framework:

      Separation of duties — AI has no production access. The chat
        reasons; the founder executes.
      Human in the loop — every patcher aborts on missing anchors;
        every change verified with tsc, build, check tier.
      Input/output validation — gov.stub_detection,
        gov.naming_honesty, gov.claim_invariants.
      Security helper models — gov.secrets_audit (exposed
        credentials), gov.email_password_plaintext.
      Least agency — the chat drafts; the founder executes. No AI has
        write access to the repos or server.
      Defensive controls — gov.tsconfig_excludes (live code hidden
        from the compiler), gov.orphaned_routes (unreachable code).

    And the architectural ones built deliberately:
      Zero-access encryption — the server never reads plaintext.
      Consent gating — gov.consent_gating.
      Public routes public, paid gated — gov.public_routes_are_public,
        gov.paid_routes_gated. That is OWASP A01, the top risk.
      Secrets handling — .env checked, no hardcoded credentials.

    WHAT IS MISSING, and gets added before the receptionist ships:

      1. SAST — taint analysis, tracking user input to dangerous
         sinks. Gov checks invariants and behaviour; it does not do
         this. basesec (npx basesec scan ./src --severity high) —
         65 rules, taint analysis, Prisma and Next.js aware. Catches
         SQL injection in $queryRaw, dangerouslySetInnerHTML, open
         redirects, NEXT_PUBLIC_ secret exposure. Run once on the
         existing code first; the result is evidence either way.

      2. SCA — dependency scanning. OWASP 2025 ranks Software Supply
         Chain Failures third. AI-suggested dependencies are a real
         risk: typosquats, non-existent packages, compromised
         versions. guardvibe scan_dependencies, checked against OSV
         with reachability analysis.

      3. Slopsquatting — AI generates placeholder package names that
         do not exist; attackers register them. Verify every package
         in package.json is real, maintained, and not flagged.

      4. Prompt injection — becomes real the moment the receptionist
         takes a call. @barric/next wraps Next.js route handlers
         with injection detection and PII redaction. Non-optional
         for any route that accepts user input.

      5. Tenant isolation, when accord.business_setups ships —
         multiple businesses on one Bosly instance is OWASP A01 at
         the data layer. Prisma Row-Level Security via middleware,
         with fail-closed default: a query without tenant context is
         blocked, not allowed.

    AND ONE FILE: a rules file for AI coding tools, in the repo root,
    so every AI-assisted change is held to the same standard. VettIQ
    publishes Next.js + Prisma security rules that Claude Code
    enforces automatically. Drop it in; it costs nothing and catches
    the class of mistake that is invisible in review.

    THE ORDER: run basesec and the dependency scan on the existing
    code first. Fix what they find. Then add the rules file. Then
    build the receptionist with the SAST layer already in place.

    UPDATE 16 Oct: the dependency scan is done. npm audit found 51
    vulnerabilities. The safe patch upgrades — next 15.5.15 to
    15.5.28, next-auth 4.24.13 to 4.24.15 — closed two criticals.
    Those were the ones that mattered: the Next.js middleware
    bypasses are the same category that bit the public-routes list
    on 10 Oct, and the next-auth issues included OAuth state not
    bound to its provider. Both fixed, build passes, 60 pages, app
    running.

    The count stayed at 51 because the safe upgrades cannot touch
    the rest — they need major version upgrades:
      - nodemailer 7 to 10 (breaking — invoice, waitlist, and
        support email all need re-testing)
      - prisma 6 to 7 (breaking — schema and client both change)
      - the DoS set in build tooling (tar, brace-expansion,
        minimatch and the rest) — low priority, not in the runtime
        path

    And one lesson: npm audit fix --force would have upgraded
    nodemailer, prisma, sharp and about 90 other packages in one go,
    and closed zero vulnerabilities. The dry-run showed that. Do not
    run it. The two criticals were fixable within the same major;
    everything else needs a planned migration.

    caniuse-lite updated to 1.0.30001816; the build warning is gone.

    Still to do: basesec on the existing code, and the two major
    upgrades, each its own session.

    Raised 15 Oct, updated 16 Oct.


[x] [LIVE] accord.seo_ai_discoverability — CLOSED 3 Dec (Jamie): steps 1-3 done (Cloudflare crawlers, public/llms.txt, JSON-LD in app/layout.tsx and the FAQ); no RSS until there is a blog. Was: Make Bosly discoverable
    to AI systems and search engines. Priority order, highest
    value first:

    1. [DONE 23 Sept] Cloudflare crawler check. Found GPTBot
       and ClaudeBot returning 403 from Cloudflare's edge
       (blocked before the request reached the site, despite
       robots.txt explicitly allowing them). Unblocked all AI
       crawlers, then selectively re-blocked Bytespider
       (ByteDance) and CCBot (Common Crawl). Current state,
       verified by curl 23 Sept:

         ALLOWED: GPTBot, ClaudeBot, PerplexityBot,
                  Google-Extended, OAI-SearchBot, ChatGPT-User,
                  Claude-User, Applebot, Applebot-Extended,
                  DuckAssistBot, MistralAI-User, Meta-ExternalAgent
         BLOCKED: Bytespider, CCBot

       Cloudflare's "always allowed" list (configured under
       the block response settings) includes /robots.txt,
       /llms.txt, /llms-full.txt, /sitemap.xml, and
       /.well-known/*. Even blocked crawlers can read those.
       Note: /mcp (Model Context Protocol) is also on the
       default list.

       Impact: the site was unreachable by GPTBot and ClaudeBot
       for an unknown period. It's now visible to every major
       AI crawler and assistant. This is step 1 of 4.

    2. llms.txt + llms-full.txt. Static files in public/.
       Emerging standard. Low cost, low risk, forward-looking.

    3. JSON-LD schema markup:
       - Organization on the homepage
       - SoftwareApplication on the product page
       - FAQPage if there's an FAQ section
       - Product/Offer if pricing is shown

    4. RSS/JSON feeds — deferred until there's a blog or
       changelog. Check whether /changelog is a real page
       before deciding.

    llms.txt + schema are the highest value for the least
    effort. The Cloudflare check is the gate.


[x] [LIVE] accord.middleware_public_routes — DONE, option (b) (q10-public-pages-check). Test public-pages-are-public fails on a public page or crawler file left off the lists. Was: The middleware's
    isPublicRoute list is a manual enumeration of every public
    URL. It drifts as the app grows: /sitemap.xml was added as
    a route but never added to the list, so crawlers got
    redirected to sign-in for an unknown period. Same class as
    the delete route's manual table list. Options: (a) make
    public routes declarative (everything in a marketing/ route
    group is public, for example); (b) add a check that flags
    new routes not on the list. Motivated by the 23 Sept
    sitemap discovery.


[ ] [GATED] accord.social_claude_disclosure — The social media
    drafting tool sends the content brief the user writes to
    Anthropic's Claude API (app/api/social/generate-ideas and
    generate-captions, using CLAUDE_API_KEY). This was live
    for months and no document mentioned it. The privacy
    page, the FAQ, the README, and the Accord all claimed no
    cloud AI of any kind. All four were corrected 27 Sept.
    What still needs doing:

      - Decide whether to sign a data processing agreement
        with Anthropic. Until one is in place, the privacy
        page says the text is processed under Anthropic's
        standard API terms, which is true. With a DPA in
        place, the page can state Anthropic does not train
        on the data.

      - Check whether any other feature has an undisclosed
        external AI or third-party connection. The lesson
        from this one is that we assumed, we did not audit.

      - Decide whether the local model replaces the Claude
        connection (per Article IV 4.9), or whether the
        Claude connection stays and Article IV 4.9 is
        revised.

    Related: accord.doc_consistency_audit, gov.claim_invariants
    (which would catch this class of drift if it existed).
    Estimate: half a session for the DPA decision and the
    audit of other connections.


[x] keep.price_history_missing — FOUND 16 Oct, DESIGN GAP.
    DEPRIORITISED 18 Oct: Keep is personal and off the critical
    path. This is real work and worth doing, but it does not block
    January, and the interesting-ness of the bug is not a reason to
    work on it before the consultancy. Do it when there is spare
    time, not before.
    CLOSED 8 Nov: parked — Keep, off the critical path

    This is the systemic finding; the four entries below are its
    symptoms.

    The app records the current price of each asset
    (Asset.currentPrice) and the current portfolio value
    (PortfolioSnapshot). It does not record the history of either.
    PricePoint exists in the schema and has 0 rows. Consequence: the
    evolution engine cannot compare "what I did" to "what could have
    happened" — it has no price series to evaluate rules against.
    EthicalScoreHistory has 242 rows and Trade has 73, but the prices
    between the two are not stored. A system that only knows "now"
    cannot learn.

    Three-layer fix:
      L1. app/api/prices/route.ts appends one PricePoint per asset
          per day. Not a rewrite of currentPrice — an append. Ten
          lines. Small enough to apply this week.
      L2. Backfill PricePoint from Yahoo daily history for the gap
          (10 Sept → 16 Oct, and back as far as wanted). Yahoo's
          chart endpoint returns daily bars for any range; fetch
          once, insert many. Real work, next session.
      L3. Derive PortfolioSnapshot from PricePoint × holdings per
          day. Snapshot becomes computable rather than primary.
          Then a backfilled snapshot history is correct rather than
          approximated.

    This is the foundation for gov.evolve_loop_feedback. The
    evolution engine needs a price ledger to evolve against.


[x] keep.price_cron_missing — CLOSED 10 Dec (Jamie, QUEUE-9 Q6): leave Keep prices alone; they are updated by hand with scripts/update-prices.ts, no cron. Was: FOUND 16 Oct. Bosly Keep has no NOTE 10 Dec (q45): the open /api/prices route is deleted; scripts/update-prices.ts is the only way to update prices, by hand. A cron line for it is a question in ~/audit/QUEUE-9.md.
    heartbeat. The user crontab runs five jobs (sync-email every 10
    min, backup, monitor, two gov check tiers), none of them touch
    Keep. app/api/prices/route.ts works — it fetches Yahoo, updates
    every asset, and writes a PortfolioSnapshot — but nothing calls
    it. Result: Asset.priceUpdatedAt and PortfolioSnapshot were both
    frozen at 2026-09-10 14:07, five weeks ago. Fix: a weekday
    22:00 UTC cron line POSTing to the endpoint. Installed 16 Oct.
    Verify tomorrow that Asset.priceUpdatedAt has advanced.
    PART DONE 8 Nov: route works; STILL OPEN: nothing calls it — no cron line anywhere. Keep is SQLite (file:./dev.db); verify via the app, not psql


[x] keep.snapshot_backfill — FOUND 16 Oct. PortfolioSnapshot has a
    five-week gap (10 Sept → 16 Oct) with no rows. Snapshots are
    point-in-time; the gap cannot be filled with today's prices
    without lying. Backfill requires fetching daily Yahoo closes
    for each held asset across the gap and recomputing the
    portfolio value per day. Real feature, not tonight's work.
    CLOSED 8 Nov: parked — Keep, off the critical path


[x] keep.pricepoint_empty — FOUND 16 Oct. The PricePoint table
    exists (schema is present) but has 0 rows. app/api/prices/route.ts
    updates Asset.currentPrice but never inserts PricePoint. There
    is no per-asset price history — only the latest value. Cannot
    answer "what was X worth on date Y". Same class as the missing
    snapshots: a table designed to record history, and it isn't.
    CLOSED 8 Nov: parked — Keep, off the critical path


[~] [GATED] keep.udmy_404 — PART DONE 18 Dec (Jamie, QUEUE-37), q146: a holding with no price says "no price": no value and no loss on Holdings, totals over priced holdings only, and Signals names it. Test verify-no-price.ts. STILL OPEN: decide what to do with UDMY. AFTER LAUNCH. GATED ON: the 9 must-do patches done and tested (batch 40), then Jamie's go. The closing of 8 Nov below no longer stands. Was: FOUND 16 Oct. Yahoo returns HTTP 404 for UDMY
      PROGRESS 20 Dec (Jamie, QUEUE-40) (q160): old prices and missing exchange rates are said too, and nothing is suggested from them. STILL OPEN: what to do with UDMY.
    (Udemy). One of 83 assets has no price. Every portfolio total
    either misvalues the position or omits it. Decide: delisted?
    Acquired? Remove from the screened universe, or hold and mark
    it manually.
    CLOSED 8 Nov: parked — Keep, off the critical path


[ ] [GATED] keep.trade_idempotency — One real trade is recorded once. The 10-second check is in, but 5 copies sent at once were all saved, and so was one sent 11 seconds later. Use the broker's own trade id, unique in the database. RE-OPENED 17 Dec (Jamie, KEEP-AUDIT.md). AFTER LAUNCH. GATED ON: the 9 must-do patches done and tested (batch 40), then Jamie's go. The closing of 8 Nov below no longer stands. Was: FOUND 16 Oct. /api/trades has no
      PROGRESS 20 Dec (Jamie, QUEUE-39) (q155): the same trade again within a minute, or with shares or price within 0.5%, is refused; a real second trade is saved with confirmSecond. STILL OPEN: the broker's own trade id, unique in the database (keep.ibkr_trade_import).
      PROGRESS 18 Dec (q148): the same trade sent 5 times at once is now saved once, because trades are saved one at a time. STILL OPEN: one sent 11 seconds later, and the broker's own trade id.
    deduplication, and the "Execute Buy" button re-enables before the
    new signals land: fetchSignals() is not awaited and
    setExecuting(null) runs immediately after. A double-click, a
    network retry, or a fast user creates duplicate trades. Evidence:
    four identical £300 TRIG buys on 2026-09-10, one second apart,
    strategy "Bosly Keep Engine", manuallyExecuted: true, from the
    signals page. Cash £1,813.16 → £613.16 in four steps. The
    maxTradesPerDay guard lives in generateSignals() (the read path)
    and is never consulted on write. Paper trading only — no real
    money — but the same bug would misfire in production.
    CLOSED 8 Nov: parked — Keep, off the critical path

    Fix (two parts):
    (a) app/signals/page.tsx — await fetchSignals() before clearing
        executing; add an in-flight useRef<Set<string>> guard so a
        second click on the same ticker is a no-op.
    (b) app/api/trades/route.ts — reject a duplicate trade (same
        asset, type, quantity, price) within 10 seconds with 409.
        This is the real fix; (a) only prevents honest mistakes.

    Related: the £953.31 "loss" is the P/L figure. Deposited
    £20,000, portfolio worth £19,046.69, difference = £953.31.
    Unrealised, on paper, expected. Not a bug.


[x] accord.password_recovery_gap — SUPERSEDED 13 Nov by accord.sign_in_link. DONE 24 Sept: autoComplete and save prompt. CLOSED 13 Nov: 'forgot password' is 'send me a link' — the same flow as sign-in, no separate recovery. The settings password is optional and removable; a user who loses it signs in by link and sets a new one. The
    autoComplete="new-password" attribute was added to the signup
    form, and a warning about saving the password. Browser now
    offers to save. Remaining: the recovery flow still requires
    the account password, so a user who loses it cannot recover
    even with the phrase. Options: (a) recovery flow also resets
    the password after phrase verification; (b) password reset by
    email, independent of the phrase. (b) is probably correct but
    needs SMTP-from-server work. See accord.face_id_recovery for
    the related design.
    PART DONE 8 Nov: browser save prompt; STILL OPEN: recovery without the password
    NOTE 13 Nov: with the link flow, 'forgot password' means 'send me a link' — the same flow as sign-in. The item's remaining work closes when the link flow lands and the settings password is optional and removable; it is not closed here because the route that makes it true does not exist yet.


[ ] [GATED] accord.face_id_recovery — Build Face ID + PIN recovery as
    a real feature. Currently "Face ID recovery" in the
    ceremony and vault reminders describes the browser's
    password manager prompting for Face ID to autofill the
    PIN. Bosly itself never does a Face ID check; the PIN is
    what decrypts the backup. The copy has been corrected 24
    Sept to say so. Building the real feature would mean a
    WebAuthn credential registered alongside the PIN backup,
    used to authorise the decrypt-with-PIN flow without the
    PIN ever being stored in a password manager. Bigger than
    it sounds: passkey registration, server-side verification,
    re-flow of the recovery UI. Not on the 3 Oct path.


[ ] [GATED] accord.encrypt_all_pills — Extend client-side encryption
    to the six remaining pills. Each pill's migration preserves
    the METADATA schema (Category A operational + Category B
    analytical) and encrypts everything else (Category C
    content). The schema is defined in the Accord Part III and
    in the design doc from 24 Sept. Six pills:
      - Contacts   (plaintext: status, kind, isBusiness,
                    lastContactAt)
      - Calendar   (plaintext: startTime, endTime, isAllDay,
                    status, isDone)
      - Cards/tasks (plaintext: status, priority, dueDate,
                    dueAt, completedAt)
      - Finance    (plaintext: date, type, category, book,
                    reviewed)
      - Inbox      (plaintext: date, accountId, isRead,
                    hasAttachment, kind) — most complex, email
                    is on the IMAP server. NOTE 24 Sept: the
                    inbox cache currently uses a SERVER-side key
                    (ENCRYPTION_KEY), not the user's vault key.
                    Migrating this pill changes the encryption
                    model, not just the metadata schema. See
                    accord.inbox_pill_encryption below.
      - Social     (plaintext: platform, status, scheduledAt)
    Each migration follows the invoice pattern: schema change
    (add encryptedData Json?, delete content columns), route
    hardening, client-side encryption in the pill, LLM/workflow
    prompt update, contract file update.
    BLOCKED ON: accord.workflow_engine. Do not migrate a pill
    until the workflow engine's metadata requirements for that
    pill are finalised.
    Estimate: 6 sessions, one per pill.



[ ] [GATED] accord.inbox_pill_encryption — Move the inbox cache to
    encryption with the user's vault key. Currently the cache
    at dataPath('.data', 'inbox', 'cache') is encrypted at
    rest with ENCRYPTION_KEY — a server-side key. The server
    can read every email subject whenever it wants. The
    InboxPill fetches subjects in plaintext and holds them
    in useState.
    This is not just a schema migration. It changes the
    encryption model of the pill. After this:
      - The cache is encrypted with the user's vault key
      - The browser decrypts on demand
      - Phase 1 of scan-inbox moves to the browser
      - The route-level reads become ciphertext-only
    BLOCKS: the browser-side scan-inbox (Phase 2 — a future
    improvement, not the current shipping version). The
    server-side scan-inbox workflow (Phase 1) shipped 24 Sept
    as workflow #8, reading subject lines from the encrypted
    cache. It does not need this migration. The migration is
    still worth doing for the encryption-model reason above.
    Part of: accord.encrypt_all_pills (the Inbox entry).
    Estimate: 2 sessions (schema + client + route).


[x] [DECISION] accord.kyber_status_decision — The immediate doc
    problem is fixed. The "quantum-resistant encryption"
    claim was removed from llms.txt and llms-full.txt on
    23 Sept, and from README.md on 26 Sept (was still in the
    Accord summary list as if it were a current feature; now
    says "Planned. Not yet wired into any user flow"). The
    README also gained a short paragraph above the list
    explaining that the Accord describes a direction, not a
    current state.
    CLOSED 8 Nov: decided — doc claim fixed 23-26 Sept

    Doc fix half DONE 23-26 Sept. Remaining: the decision
    itself — options (a)/(b)/(c) below.

    The decision itself is still open. lib/crypto/kyber.ts
    exports a full API (generateKyberKeyPair, encapsulate,
    decapsulate, isKyberAvailable) and is not called from
    anywhere. The encryptedKyberPrivateKey field is written
    as "" at signup. No user data is protected by Kyber.
    Options remain: (a) finish wiring it up; (b) leave the
    claim out until it's wired; (c) soften to
    "quantum-resistant encryption available". Lean was (b)
    now, (a) as a future item. The (b) half is done; the
    decision is whether to commit to (a) as a scheduled
    feature or drop it from the Accord entirely.

    Original finding (23 Sept): the claim appeared in
    llms.txt, llms-full.txt, and possibly elsewhere. The
    kyber code exists but no user data is protected by it.


[ ] [LIVE] ops.ico_registration — Register with the ICO.
    SCHEDULED: end of December, just before the day-0 emails go
    out. Not before — the fee is annual and there's no reason to
    start paying it months before there are clients to process
    data for. When done, update /privacy and the FAQ to state it.
    Until then, both documents must not claim registration.


[ ] [LIVE] gov.accord_compliance — A check that verifies the
    Accord's Part III against the code, so the Accord can be the
    source of truth rather than a document that drifts.

    FIRST VERSION (buildable now, not gated): read the pill list in
    Accord Part III, read every model with an encryptedData field
    in prisma/schema.prisma, and fail if they disagree. Confirmed
    27 Sept: the schema has encryptedData on Contact, CalendarEvent,
    Invoice, FinanceTransaction, and six Health models — five pills.
    The Accord and the plan both disagree with that list. This check
    catches the disagreement.

    SECOND VERSION (after accord.encrypt_all_pills): verify the
    metadata schemas stated in Part III match the columns left
    plaintext. Verify no content column is plaintext that Part III
    says is encrypted.

    THIRD VERSION (after gov.accord_as_source_of_truth): extend
    beyond Part III to the marketing claims — every route that calls
    an external API is named on the safety page; no user-facing
    pricing copy claims an AI feature that no longer exists.

    Runs in the fast tier. Fails when the code drifts from the
    Accord.
    Estimate: 2-3 hours for the first version.


[ ] [GATED] accord.tier_copy — Write the pricing copy for both
    tiers. Free: "Five pills, forever free. Encrypted. No
    tracking. Run your business on it." £25: "The full
    workspace. Ten pills. Replaces five apps. Sovereign by
    design." Neither tier promises AI. Copy must be honest
    (see accord.encryption_honesty_review).
    Depends on: accord.pricing_update.
    Estimate: 2 hours.



[x] [LIVE] ops.legal_compliance_payment — DONE 17 Dec (q117 and q119, QUEUE-26). Price, cancelling, refund, Terms and Privacy are beside every pay button; a full refund if asked within 14 days of the first payment (Jamie). LEFT for Jamie: have a solicitor read the Terms. Test pay-terms-shown. Was: Legal basics for when
    Bosly takes payment. Not needed before 3 Oct, but on the
    plan so it doesn't become a panic when the first payment
    lands.

    To review:
      - Terms and conditions: do they cover SALES (not just
        use)? Payment, delivery of service, refunds,
        cancellation.
      - Privacy policy: covers payment data? (Stripe handles
        card details; the policy should say so.)
      - Cookie notice: accessible before checkout?
      - All three accessible BEFORE the user commits to pay,
        not only in the footer.

    To add to the site:
      - Legal business name
      - Trading address
      - Contact information
      - (UK online business requirement — Companies Act and
        Consumer Contracts Regulations.)

    To write into policy:
      - Refund and cancellation policy.
      - UK consumers have a 14-day right to cancel online
        purchases (Consumer Contracts Regulations 2013).
      - NEW: subscription contracts regime coming spring 2027
        (Digital Markets, Competition and Consumers Act) —
        more cooling-off periods, refund obligations, renewal
        notices. The current "7-day free trial, cancel
        anytime" language will likely need review.

    Threshold awareness:
      - VAT registration threshold: £85k/year. Nowhere near
        it yet.
      - ICO registration: already on the plan.


[ ] [LIVE] ops.search_visibility_basics — Connect the site to
    search engines. Free. About an hour. Flying blind
    without it.

    To do:
      - Google Search Console: verify ownership, submit
        sitemap.
      - Bing Webmaster Tools: verify ownership, submit
        sitemap.
      - Bing matters specifically because ChatGPT and Copilot
        draw from Bing's index.

    Also:
      - Check whether at least one external link points at
        bosly.app. Google needs a link from another site to
        start indexing properly. A single relevant link gets
        you indexed within hours.

    Hygiene, not growth. Stops you getting bitten; doesn't
    make people buy.


[x] [LIVE] ops.journey_test_outbox_check — DONE, option (a) (q11-inbox-reply-one-minute). messages/send is gone (ebbc31b); tests/invariants/send-delay-claims-match-code.ts holds every queued email (Compose, assistant, Inbox reply) to SEND_DELAY_MS and the pages to the same number. Was: The retired bosly-journey-test
    had one unique check: that POST /api/messages/send returns
    { pending: true } (the outbox delay). The original plan was to
    fold it into scripts/e2e-full-test.ts — but that script was
    retired on 21 Sept. So there is no host for this check. Options:
    (a) write it as a source-level check in tests/invariants/ that
    reads app/api/messages/send/route.ts and asserts the POST path
    returns pending: true; (b) close as won't-do, since the delay
    is tested implicitly every time an email is sent.
    Lean: (a). It's small and it closes the gap.


[ ] [LIVE] accord.connection_providers — UPDATE 3 Oct:
    app/api/connect/google/** is archived to
    legacy/api-dead-20261003/connect-google/. It was unreachable
    after the calendar's Google button was removed, and broken
    besides. Rebuild it with the rest of the providers if Google
    is worth configuring — and decide where OAuth tokens live
    first.

    Original entry follows.
    The old social connections
    page (app/(settings)/connections/page.tsx) was removed 3 Oct,
    with its app-settings card and two overpromising copy lines.
    It offered Facebook, Google, Microsoft, and WhatsApp; all four
    were dead:

      - Google calendar: the callback writes ChannelAccount fields
        that do not exist (provider, accessToken, refreshToken,
        tokenExpiresAt) and a composite key the schema does not
        define. Needs a decision first: where do OAuth tokens live?
      - Microsoft: routes deleted with the Azure integration 3 Oct.
      - Facebook / WhatsApp (Meta): abandoned — as painful to set
        up as Azure. The WhatsApp guide linked to
        developers.workspace.com, which is not a real domain.

    The live connections page is the Connections pill in /settings,
    which renders the email form. Rebuild each provider against the
    current schema if it is ever worth configuring. Raised 3 Oct.


[x] [LIVE] accord.password_reset_ui — DONE 1 Dec (0d84020). Forgot password? link: app/signin/page.tsx:188; test password-reset-flow. Not yet live-tested (accord.stranger_run). Was: A signed-out user who has
    forgotten their password cannot recover. The API exists and
    works: POST /api/auth/password-reset generates a token and
    emails it; PUT verifies and sets a new password. The token is
    now SHA-256 hashed (3 Oct). But nothing in the app reaches any
    of it.

    Specifically:
      - No 'Forgot password?' link on /signin.
      - No page consumes the token. The email links to
        /signin?reset=TOKEN, and /signin reads only `reason`,
        not `reset`.
      - grep for passwordResetToken / resetToken in app/ and
        components/ returns nothing.
      - app/signup/page.tsx:137 says it plainly: 'Bosly can't
        reset it if you lose it.'

    What exists: change-password while signed in (via settings).
    What does not: reset while signed out.

    To build: a reset page (e.g. app/signin/reset/page.tsx) that
    reads ?token=, posts to PUT /api/auth/password-reset, and
    redirects to /signin; a 'Forgot password?' link on /signin;
    the email link corrected to the new page; the page added to
    the middleware's public list.

    Raised 3 Oct. A founding member who forgets their password is
    locked out, so this matters before the offer grows.


[x] accord.legacy_js_audit — DONE 9 Dec (q33). 19 dead .js files deleted (nothing imported them); robots.txt and sitemap.xml routes are now .ts; test no-stray-js; gov orphaned_routes exempts robots.txt (q33-gov). Was: there is a substantial body of
    .js code tracked in the repo alongside the .ts/.tsx source:
    app/config/*.js, app/sw-client.js, lib/imap.js, lib/user.js,
    lib/social.js, lib/social/*.js, lib/inboxStore.js,
    lib/email/safeHeaders.js, components/*.tsx.js, plus
    app/robots.txt/route.js and app/sitemap.xml/route.js.
    Some may be live (imported from .ts files), some dead. The
    all-source-tracked check ignores .js, so this is invisible to
    the pipeline. Determine live vs. dead; remove if dead; migrate
    to .ts if live. Discovered 17 Sept 2026 during the
    all_source_tracked false-positive analysis.


[ ] [LIVE] gov.weekly_health_report — A single email, every Sunday
    evening, telling the whole story of the system. It always
    arrives. A quiet week is still reported as a quiet week.
    Silence is ambiguous — a report that sometimes doesn't
    show up is indistinguishable from one that failed, and
    three systems this month have silently stopped (bosly-
    monitor, the memory orphans, usage tracking). Arrival is
    information.

    The email is detailed, not a summary — the point is that
    reading it means not having to go and find the report
    elsewhere. Seven sections:

      Pipeline state:  every check, pass/fail, duration
      Runtime state:   is the app up, is the database
                       reachable, did email sync run, did
                       the monitor run last night
      Data state:      user count, row counts per major
                       table, anomalies (test data, orphaned
                       rows, tables empty that should have
                       data)
      Doc state:       every factual claim in the docs,
                       checked against the code
      Plan state:      open items, done-but-untested, items
                       older than 30 days
      Memory state:    new entries this week, anything
                       flagged
      Change log:      commits, deploys, config changes
                       this week

    Cadence: Sunday evening. Email to the founder. Not on the
    fast tier — it reads and reports, it doesn't verify.
    Build it in one focused pass, not incrementally.

----------------------------------------------------------------
2. THE CLAIM CLASS OF CHECKS
----------------------------------------------------------------

The class that has produced eight findings in two days. Each
of these closes one instance.


[x] ops.data_folder_not_world_readable — DONE 24 Nov. /mnt/bosly/bosly-data was 755 with a 664 database dump (db-20260930-1445.sql) inside: every account on the box, www-data included, could read it. chmod 750. Evidence: sudo -u claude-audit ls → Permission denied; smoke 200.

[x] ops.anthropic_key_out_of_the_repo — DONE 28 Nov. Gov's Claude key lives in bosly-gov/.env (mode 600, ignored by git); tool_loop reads only CLAUDE_API_KEY, CLAUDE_MODEL and CHEAP_MODEL from it (396fb5a), and no longer loads Accord's whole .env.production into Gov; the stale committed config is gone (f4e135c). Models: claude-sonnet-5-5 strong, claude-haiku-5-5 cheap. Evidence: both models returned 200 from the server; the founder chat answers. Was: PART DONE 24 Nov. A live Anthropic key sat in bosly-1.0/bosly-gov-ecosystem.config.cjs, committed. Revoked in the console 15:48.  [STILL OPEN: the key out of the file and into .env; both ecosystem configs untracked; a new key wired for Gov — Gov's Copilot is down until then.]

[x] accord.the_unsigned_cookie_is_not_identity — DONE 24 Nov. getSession fell back to bosly_uid, an unsigned cookie holding the user id: setting it made you that user. db5d317 dead readers deleted (social-db trusted an email cookie), 50995c6 chat tier and key-backup on getSession, f6ac2c6 passkey off, a6721d4 fallback removed and the cookie no longer set. Evidence: curl with bosly_uid=<founder id> → {"error":"Not authenticated"}; email-link sign-in, chat and Settings work in the browser.

[x] accord.passkey_off — DONE 24 Nov (f6ac2c6). verify accepted any credential for a user with no passkey and checked no signature: an email address was enough to sign in as anyone, the founder included. Evidence: GET /api/auth/passkey → 410.

[ ] accord.passkey_rebuilt — PARKED 24 Nov. Not on the paying-user path. Rebuild with a real WebAuthn verifier; store the public key (it stored the credential id); use setSession. Hide the sign-in button until then.

[x] accord.workspace_works_without_a_key — DONE 26 Nov. Option 1 Part A: b6cadef columns, d43bc83 server wrap, 0d3d982 /api/auth/vault-key, 218dda4 VaultProvider adopts or makes the first key, a3f09dd safety and FAQ say so. Evidence: a fresh sign-up (jr-arnott+test4) gets pills, a contact survives a refresh, and a private window gets the same contact back; founder unchanged; vault-key GET answers founder_excluded for the founder, none for a new account, default with the phrase after the first POST, and already_set on a second. Was: BLOCKER, FOUND 24 Nov, CONFIRMED 16:40: a fresh email-link account signs in and chat works, but no pills render and the screen says "Unlocking your data…". A new email-link user sees "Unlocking your data…" and no pills: app/workspace/page.tsx:598 renders pills only with a key, and saves need one. Under ops.encryption_is_a_choice a default user has no key. THE CHECK: a fresh email-link account sees five working pills and can save.

[ ] ops.encryption_is_a_choice — DECIDED 24 Nov (confirms 13 Nov, ops.onboarding_is_email_and_password). REVISED 24 Nov 16:46, Option 1: every user is encrypted by default with a key Bosly also holds (the browser makes the key at signup; Bosly keeps a copy wrapped with a server key kept in .env), so Bosly can recover a default user's data; a user can turn on zero-access in Settings (password + 24-word phrase) and owns their recovery. Turning it on re-wraps the key with their own secret and deletes Bosly's copy. Bosly explains the pros and cons of both in plain words. Reason: testers did not understand full encryption. STILL TO DO: the agreement's "non-negotiable" line, the claude.ai project description, the pitch, and the privacy and safety pages say this. This also solves accord.workspace_works_without_a_key: every user has a key, so the pills need no second path.

[x] accord.me_sends_no_password_hash — DONE 25 Nov (0562f69). /me spread the password hash into its response and returned the stored key as exportedKey, which nothing read. Both gone; hasPassword kept. Evidence: /api/auth/me in the browser shows no password and no exportedKey, hasPassword true.

[x] accord.privacy_names_anthropic — DONE 27 Nov (878e99d). The claims sweep (~/audit/CLAIMS.md) found 26 false sentences; all fixed: Anthropic named, with what is sent, across privacy, terms, safety, home, Billing and the welcome email; no free plan anywhere (including Google's JSON-LD); the £15 and Social pill gone; send delays as coded; company name, number and registered office on privacy, terms, footers and emails; Cloudflare named as a processor. Evidence: the founder read the home footer, privacy and Billing in the browser. Was: FOUND 24 Nov (audit, unverified). The pages say nothing goes to an outside AI; chat sends to Anthropic, and decrypted client names and amounts can reach Gov's transcript.

[x] accord.stripe_price_is_25 — OBSERVED 27 Nov: the founder ran the Stripe payment loop and it charged £25. An observation, not a check. Was: FOUND 24 Nov. JOURNAL.md:1088 says £15; .env.example lists three old tiers and not STRIPE_PRICE_ACCORD, which the code uses. Check the live price in Stripe.

[x] accord.google_session_email — DONE 29 Nov (760c812). setSession gets the Google email: app/api/auth/google/callback/route.ts:124. Was: FOUND 24 Nov. google/callback calls setSession(res, uid, proto): the session's email is the protocol. One line.

[x] accord.signup_link_existing_user — DONE 26 Nov (df993a5). The home page's only link button calls signup-link, which sent nothing to an existing address: returning users could not sign in from the front door. It now sends a sign-in link, founder excluded. Evidence: +test4 signs in from a private window. Was: FOUND 24 Nov. An existing address on the signup form gets no email; it should get a sign-in link. login-link and login comments say the account is created on the click; signup-link creates it on the request.

[x] accord.fewer_doors — DONE 9 Dec (q32). Google sign-in (route and callback), the NextAuth stub, lib/oauth.ts, lib/nextauth.ts and lib/auth.ts authOptions removed; the privacy page no longer lists oauth_state; passkey stays a 410; test fewer-doors. Was: FOUND 24 Nov. Nine sign-in routes: signup, signup-link, signin, login, login-link, passkey, google, facebook, nextauth. Close the ones no page uses.

[x] accord.one_session_reader — DONE 29 Nov (760c812). lib/auth/session.ts deleted; lib/session.ts is the only reader. Was: FOUND 24 Nov. lib/auth/session.ts repeats lib/session.ts; only app/api/user uses it.

[x] accord.prisma_has_no_shared_user — FOUND 24 Nov. lib/prisma.ts setCurrentUserId keeps the user in one module variable shared by every request; its comment claims database RLS. Find callers; delete or prove. DONE 3 Dec (batch q1-q6, 7efe5c0..263e585).

[x] accord.data_dir_not_in_git — DONE 29 Nov (737e774 → rewritten). .data (170 files: a calendar, email logs, activity, April session transcripts, old OAuth client secrets) untracked and ignored, kept on disk. History rewritten with git filter-repo (tree identical before and after), force-pushed; old copilot/* branches deleted on GitHub; local tags refreshed; stale stash cleared. 0 commits touching .data anywhere. Backup of the old history: ~/backups/git/bosly-1.0-before-rewrite-20261129.git (local, mode 700). Old-to-new commit map: docs/commit-map-bosly-1.0-20261129.txt. .next.backup also ignored now. Only Jamie ever had repo access.

[x] gov.enquiry_status_clears — DONE 10 Dec (q50, q50-gov). A reply from the founder sent by Bosly clears an enquiry (Accord cron/outbox), and so does the butler tool enquiry_mark_handled; both append to consultancy-enquiries-handled.jsonl and the orientation leaves those out; test enquiry-cleared-by-reply, check gov.enquiries_clear. Was: FOUND 24 Nov. Nothing moves a consultancy enquiry off "new": a test sent 10 Nov showed as "1 new enquiry" in every orientation for 14 days. DECIDED 10 Dec (Jamie, Q15): a reply from Jamie clears an enquiry, or saying mark it handled to the butler. DECIDED 10 Dec (Jamie, QUEUE-9 Q2, Q3): the butler sees the business and email domain only; a reply from another mail app does not clear an enquiry, mark it handled does.

[x] gov.waiting_well_cron_runs — DONE 17 Dec (q120, QUEUE-26). The check runs at 6am (manifests/crontab.list). The stale Psychiatry UK waits are updated from their page: no standard wait for an assessment, up to 60 to 65 weeks for titration. Review again by 16 Jan. Test waiting-well-figures-agree. Was: FOUND 24 Nov. waiting_well has not run since 4 Nov; 3 claims stale.

[x] gov.executive_cache_route — DONE 3 Dec (q25-gov + q25-accord, Jamie: remove). The answer_cache tool, its tool-loop call and prompt line are gone; middleware lost its preflight exception for the route; checks gov.butler_calls_real_accord_routes and middleware-names-real-routes. Was: FOUND 24 Nov (audit). routers/tools.py:689 calls /api/executive/cache, which Accord no longer has.

[x] gov.plan_ids_are_unique — DONE 3 Dec (q22-gov). The trust-pages item is accord.trust_pages_true; checks/plan_ids_are_unique.py (gov fast tier) fails on any reused id. Was: FOUND 24 Nov. accord.client_side_calendar_join appears twice in TODO, both describing the four trust pages.


[x] accord.update_key_writes_nothing — DONE 25 Nov (bae8dcf). update-key took userId or an email from the body and wrote publicKey and the salt with no session check, and /me handed that column to the browser. Its 404 confirmed which emails had accounts. Its callers send no key, so it is now a no-op. Evidence: POST with an unknown email and a key → {"ok":true}.

[x] accord.update_key_callers_gone — DONE 9 Dec (q29). Both calls (settings/encrypt, signin/recover) and the no-op route are gone; test update-key-gone. Was: FOUND 25 Nov. settings/encrypt/page.tsx:247 and signin/recover/page.tsx:77 still call the no-op update-key. Remove the calls, then the route.

[x] accord.raw_keys_on_the_server — DONE 30 Nov in code (04feead, 1b13085): key-backup route gone; test no-raw-key-on-server. Database: pin-cleanup.sql (~/audit/PIN-FIX-1.md). Was: FOUND 25 Nov. The encrypt page's PIN backup sends the raw AES key (encrypt/page.tsx:357) and key-backup stores it in publicKey (key-backup/route.ts:76) and returns it on GET (:39). Users who finished that setup were never zero-access. Count them, then fix inside the Option 1 build.

[x] accord.option1_decisions — DECIDED 26 Nov: (1) a separate encryption password plus the 24-word phrase; (2) the same key at opt-in, with Bosly's copy deleted and the backups that still hold it named plainly; (3) existing device-only users stay zero-access and are offered a Bosly copy only if they agree; (4) the founder is left out. Was: OPEN 25 Nov. The terminal Claude's report is ~/audit/OPTION1.md on the claude-audit user: no pill code changes (ContactsPill reads the key at :45, POSTs encryptedData at :223); 7 changes to unblock; the key is made on first workspace load, not at signup-link. Four decisions wait: a separate encryption password?; the same key at opt-in?; existing device-only users; the founder left out?

[ ] ops.reboot_brings_bosly_back — REOPENED 27 Nov. Wrongly ticked that morning: the restart counts had reset because pm2 restarted, not the server. uptime -s says the last boot was 15 Nov, and the login still says System restart required. pm2 save has run (26 and 27 Nov). Still to prove: pm2 startup is installed, then a planned reboot with a smoke test after. Was: FOUND 25 Nov. The server says "System restart required". Before rebooting, prove pm2 startup and pm2 save bring every process back.


[x] accord.outbox_get_gone — DONE 25 Nov (965d802). GET /api/messages/send had no session check: it returned the whole shared outbox (every user's queued emails, invoice PDFs included) and ?cancel= cancelled anyone's send. Nothing called it. Removed. Evidence: signed in, the URL shows an empty page; a test email from the app was sent and received.

[x] accord.signup_cannot_delete_by_email — DONE 25 Nov (59ea114): signup and create-profile switched off (410); nothing called them. Evidence: curl POST to both → 410; a fresh sign-up by email link still arrives (jr-arnott+test2). Was: auth/signup/route.ts:52-55 deletes an account named by the email in the request, with no session, if it is older than 10 minutes with a "pending" key. Email-link accounts are not hit.

[x] accord.inbox_delete_checks_owner — DONE 29 Nov (a1e6325). Mailbox found with userId in the where: app/api/inbox/delete/route.ts:40; test email-owner-scoped. Was: FOUND 25 Nov (ROUTES.md, unverified). inbox/delete:83 does not check who owns the account it deletes from.

[x] accord.cron_routes_need_a_secret — DONE 29 Nov (a1e6325 sync-email; cf0e0d5 reminders and internal/smtp/deliver). All fail closed when the secret is unset; test public-routes-guarded. Was: FOUND 25 Nov (ROUTES.md, unverified). cron/sync-email:6 has no secret; smtp/deliver:50 and two cron routes are open if their secret is unset. Check .env, then fail closed when a secret is missing.

[x] accord.transcript_write_is_founder_only — DONE 27 Nov (82ace98). Worse than found: the browser decrypted invoices to answer, then posted that reply and the raw message to /api/transcript, which Gov wrote in plain text with no user id, for every trial and paid customer. Non-founder posts are now accepted and dropped. Evidence: Gov's chat-transcript-2026-W48.jsonl stayed at 26 lines while +test4 chatted. Was: FOUND 25 Nov (ROUTES.md, unverified). transcript:24 lets any trial or paying user write to Gov's transcript.

[x] accord.no_sign_in_before_the_email_is_proved — DONE 25 Nov (59ea114): signup and create-profile switched off (410); nothing called them. Evidence: curl POST to both → 410; a fresh sign-up by email link still arrives (jr-arnott+test2). Was: signup and create-profile sign a person in before the email is proved, so a stranger can pre-register someone's address and keep the password. Joins accord.fewer_doors.

[x] accord.sessions_expire_on_the_server — DONE 29 Nov (760c812). verifySession refuses a token without a live UserSession row (expiresAt, revokedAt): lib/session.ts:53-61. Was: FOUND 25 Nov (ROUTES.md). The signed token has iat, but the server never refuses an old one; only the cookie's one-day maxAge ends it.

[~] accord.send_is_bounded — PART DONE 28 Nov (b4c46b0). cron/outbox sent every queued email from noreply@bosly.app; it now sends through sendMail from the user's own connected mailbox, fails closed without CRON_SECRET, and skips cancelled entries. Inbox replies now carry to, text and userId (the cron had been dropping them). CRON_SECRET was rotated (it was printed into a chat). Evidence: cron with no secret → 401, new secret → 200.  PROGRESS 9 Dec: daily cap of 50 sends per user per UK day, one constant in lib/email/sendDelay.ts, one plain message (q27, test daily-send-cap); queue-time message when no mailbox is connected (q8). [STILL OPEN: the founder's real send test (Inbox reply and assistant email arrive from his own address).] Was: FOUND 25 Nov (ROUTES.md). Any signed-in user can send any text from Bosly's address via POST /api/messages/send; cancelling may not stop a queued send. Rate limit, sender rules, and an honest cancel.


[x] accord.option1_part_b — CLOSED 10 Dec (Jamie, Q14): no opt-in zero-access; /settings/encrypt stays for first setup only. Was: OPEN 26 Nov. Opt-in zero-access, from ~/audit/OPTION1.md: B1 encrypt page shows the existing words and never makes a new key (it makes one at encrypt/page.tsx:222 today, which would make a default user's data unreadable), B2 password not PIN and no exportedKey in the blob, B3 key-backup in one transaction nulls boslyWrappedKey and publicKey and sets keyMode, B4 recovery asks for the password, B5 Settings shows default / zero-access / locked, B7 recover signs in first. Until B ships, keep /settings/encrypt away from default users.

[x] accord.option1_words_everywhere — DONE 17 Dec (q124 and q125-gov, QUEUE-26). docs/ACCORD.md 1.1 and WORKING_AGREEMENT.md say Bosly keeps a locked copy of the key (Jamie approved). The rest of ACCORD.md is still out of date: accord.accord_document_current. Was: OPEN 26 Nov. C1 changed safety and FAQ only. Still to say Option 1: docs/ACCORD.md, the welcome email, TrustDashboard, WORKING_AGREEMENT.md:132, lib/managed.ts:8, schema.prisma:69. And A5: replace the endless "Unlocking your data…" with retry or recover. PROGRESS 9 Dec (q35): A5 done, the workspace says why it is locked and offers Try again; lib/managed.ts and schema.prisma comments say Option 1; test vault-locked-says-why. LEFT: docs/ACCORD.md and WORKING_AGREEMENT.md:132, which need Jamie's words. PROGRESS 10 Dec: Jamie said yes to rewriting docs/ACCORD.md 1.1 and WORKING_AGREEMENT.md:132 (Q10). Drafts in ~/audit/OPTION1-WORDS-DRAFT.md, waiting for Jamie to approve them before they go in.

[x] accord.faq_is_true — DONE 27 Nov (868838a). The FAQ said free indefinitely, no external AI, a free tier after cancelling, and described a duress phrase; the safety page said backups were GPG-encrypted. Now: £25 after a seven-day trial; questions go to Claude as a shape, email rewrites send the draft; the duress answer is removed until verified; backups are not yet separately encrypted. Was: FOUND 26 Nov. The FAQ says five pills are free indefinitely (Accord is £25 after the trial), the chatbot uses no cloud AI (chat goes to Anthropic: accord.privacy_names_anthropic), and describes a duress phrase. The safety page says backups are AES-256 GPG encrypted; today's dump is a plain .sql.gz. Make every line true.

[x] ops.db_password_rotated — DONE 26 Nov 18:48. New random password via ALTER USER; ~/.bashrc and .env.production updated, bosly rebuilt and deployed, bosly-gov restarted, pm2 saved. Evidence: migrate:status 'up to date' on the new password; smoke OK; +test3 loads its contact. The old password was also in bosly-1.0 git history (so on GitHub); it is dead now. Was: FOUND 26 Nov. The bosly_user database password was printed into a chat (from ~/.bashrc:122). Postgres listens on localhost only. Rotate: ALTER USER, then .bashrc, .env.production, rebuild and deploy, and any other app that uses it.

[ ] ops.server_key_kept_apart — FOUND 26 Nov. BOSLY_SERVER_KEY is in .env.production, which the build copies into .next/standalone, and deploy-safe backs up .next/standalone. Find where those backups go; the key must not sit next to the database backups. The founder holds a copy off the server.

[x] accord.stale_page_after_deploy — DONE 29 Nov (d041231). sw.js per build, never cached, old caches cleared, pages network-first; test pwa-service-worker. Was: FOUND 26 Nov. A cached copy of the home page sent sign-up requests that never reached the server until a hard refresh. Check the service worker's caching so a deploy reaches returning visitors.

[ ] ops.test_accounts_marked — NOTE 26 Nov. jr-arnott+test2 holds the public BIP39 test phrase (abandon … art): a throwaway. +test4 is the working test account (there is no +test3). Remove both before launch.


[x] accord.encrypt_page_parked — DONE 27 Nov (d285577). /settings/encrypt checked only this device for a key, and an error let the ceremony run, so a default user on a new device after one failed boot could be given a new key that orphans their data. It now asks vault-key and stops at already_on on anything but a definite none. Evidence: +test4 in a private window opens /settings/encrypt and sees "Encryption is already on". Part B replaces the page.

[x] accord.claude_key_replaced — DONE 27 Nov. Chat's CLAUDE_API_KEY was the key revoked on 24 Nov, so the assistant's model calls had failed since then. A new key with a console spend limit went into .env.production by getpass (never shown), and CLAUDE_MODEL changed from claude-sonnet-5 to claude-haiku-5-5. Evidence: a direct call from the server returned status 200 from claude-haiku-5-5. Gov's Copilot still needs a key through its own .env (ops.anthropic_key_out_of_the_repo).

[x] accord.chat_misroutes — DONE 27 Nov (0b55bb7, 6551957). Advice questions skip the workflows; email-invoice needs the invoice. Behind it were three faults: the revoked key, pm2 holding the old key and model over .env.production, and claude-haiku-5-5 putting a thinking block before the text block, which askModel read as model_failed. Evidence: +test4 asked how to word an overdue-invoice reminder and got a written answer; llmCallsThisMonth 0 → 1. Was: FOUND 27 Nov. The built-in engine answers before the model and grabs too much: "How should I word a polite reminder for an overdue invoice?" and "What's a friendly way to open a business email to a new client?" both got invoice-chasing answers, and neither reached Claude (llmCallsThisMonth stayed 0). Match intents on the whole question, and fall through to the model when unsure.

[x] ops.backups_encrypted — FOUND 27 Nov. backup_full.sh does no encryption; the database dumps and the env copies (now holding BOSLY_SERVER_KEY) are plain files. The safety page now says so. Encrypt them, and keep the key away from the dumps (ops.server_key_kept_apart). PROGRESS 17 Dec: Jamie makes a backup key on the Mac (BACKUP-KEY-MAC.md); only the public half goes on the server. The build waits for it. Found: the code archive also holds .env.production, so the server key is saved twice beside the database. CLOSED OFF 29 Dec: DONE 29 Dec: the nightly database and data backups are locked with Jamie's backup key, whose secret half is not on the server. Commit 1a400d7 (Gov, q213); check gov.keep_backups_are_safe part 7; run-66 made a real one and both files were locked. Opening one on the Mac is ops.locked_backup_opened.

[x] ops.no_env_in_archives — DONE 23 Dec (Jamie, QUEUE-53), q212. The nightly code and data archives leave out every .env file; the check makes the archives for real. Until then the code archive held .env.production, with the server key, beside the database dump (missed by q163). Old archives that may hold one are no longer deleted after 7 days: they may be the only spare copy of the keys. With the backup key set up, every .env file is locked each night, not three named ones.

[x] ops.locked_env_proved — OPEN 23 Dec (Jamie, QUEUE-53). BEFORE ADS. Jamie makes the backup key on the Mac, copies the locked .env files off the server, opens each and compares fingerprints (ENV-BACKUP-KEY-STEPS.md). DONE 23 Dec (Jamie, QUEUE-55): Jamie opened all 6 locked copies on the Mac and every one matched; the spare of the secret half is off the Mac.

[ ] ops.old_env_archives — OPEN 23 Dec (Jamie, QUEUE-53). BEFORE ADS, only after ops.locked_env_proved. Delete the old code archives and env-* copies that hold a .env, and the build copies deploy keeps with .env.production in them; then take the keep-them rule out of backup_full.sh. Its script asks Jamie first. BUILT 23 Dec (Jamie, QUEUE-55): delete-old-env-archives.py, asks first; an older .env is locked before its archive may go. DECIDED 23 Dec (Jamie, QUEUE-57): not before 28 December 2026. First of the two that day: python3 ~/delete-old-env-archives.py. WAITING 29 Dec (Jamie, QUEUE-60): Jamie says when. First of the two.

[ ] ops.change_old_secrets — OPEN 23 Dec (Jamie, QUEUE-53). After ops.old_env_archives. Change every secret that was in the archives, in the order of CHANGE-SECRETS.md. pm2's saved environment wins over the file (ops.env_one_source), so fix that first. BOSLY_SERVER_KEY and ENCRYPTION_KEY unlock users' data: never changed without a tested way to move everyone over. BUILT 23 Dec (Jamie, QUEUE-55): change-secrets.py, one a run, tried before it is kept, put back if Bosly is not well. Never BOSLY_SERVER_KEY or ENCRYPTION_KEY. DECIDED 23 Dec (Jamie, QUEUE-57): not before 28 December 2026. Second that day, straight after ops.old_env_archives: python3 ~/change-secrets.py, once per secret, after a fresh copy from ~claude-audit/audit. Its first step takes out NEW, a setting no code uses. API keys: the site's Copy button and the hidden prompt, then clear the clipboard. Then steps 10 to 16 of ENV-BACKUP-KEY-STEPS.md. WAITING 29 Dec (Jamie, QUEUE-60): Jamie says when. Only after ops.old_env_archives.

[ ] accord.finance_encrypted — OPEN 23 Dec (Jamie, QUEUE-53). Design FINANCE-ENCRYPTION.md. DECIDED: stages 1 to 3 (backups, Finance, the postbox) before ads; stage 4 (only I hold the key) after. Face ID unlock before approving from another device. A rescue waits 24 hours, the user is emailed the moment it is asked for, and can stop it. Waits for go, stage by stage. GO for stage 2 23 Dec (Jamie, QUEUE-55). RULE: Jamie's own live Finance rows are not changed until Jamie says the 2025/26 tax return is filed. PROGRESS 23 Dec (Jamie, QUEUE-56): q214 done, a statement file is read on the device and never sent; test statement-file-stays-here. NEXT: q215, imported rows locked as they are saved, for every account except Jamie's own. PROGRESS 23 Dec (Jamie, QUEUE-57): q215 done, every new imported row has its bank text and category locked on the device; rows already saved are not changed, on any account; test imported-rows-locked. NEXT: q216, one locked block per row. PROGRESS 29 Dec (Jamie, QUEUE-60): q216 done, every new Finance row is one block locked on the device, with its date, amount and what it pays; test finance-rows-sealed. Rows saved before it are not changed, on any account: their move is q217, in its own script, and Jamie's rows wait for the word filed (2025/26 return). NEXT: q218, q219, then the postbox. PROGRESS 29 Dec (Jamie, QUEUE-61): q219 done except the old finance history files and receipts from before 14 Dec, which are Jamie's own records too and go with q217. NEXT: q218, then q217, then the postbox. PROGRESS 29 Dec (Jamie, QUEUE-62): q218 first half done: hourly rates, visit costs, and bank details, address, VAT and company number in Settings are locked when saved; test rates-and-details-locked. NEXT: q218 second half (invoice dates and status), then q217. PROGRESS 29 Dec (Jamie, QUEUE-63): q218 done: a new invoice's dates, status, work month, currency and paid date are locked on the device; test invoice-dates-locked. NEXT: q217, moving what is already saved; Jamie's own rows wait for the word filed. PROGRESS 29 Dec (Jamie, QUEUE-64): q217 built and OFF: locks the older rows, invoices, rates, visit costs and business details in the browser, checks each copy before anything is emptied, and can put them back; test old-records-locked. Switched on only by move-finance.py, after Jamie says the 2025/26 return is filed. STILL TO DO: people who never open Bosly again need a one-off move before the server key goes (q224); database backups are not locked yet (q213). NEXT: stage 3, from the Face ID trial (q221). STAGE 3 STARTED 29 Dec (Jamie, QUEUE-65): q221, a Face ID trial page at /settings/face-id-trial, the owner only, made-up words; test face-id-trial. WAITS FOR JAMIE: the answers from a real iPhone, in Safari and from the home screen icon, before q222 is built on Face ID. STAGE 1 FINISHED 29 Dec (Jamie, QUEUE-66): q213, the nightly database and data backups are locked with Jamie's backup key; check keep_backups_are_safe part 7. Readable ones from before go by themselves after 7 days. WAITS FOR JAMIE: one opened on the Mac. q220 DONE 29 Dec (Jamie, QUEUE-67): every page is sent with rules, so only Bosly's own scripts run and nothing is sent to another site; test page-rules. All pages are now made per visit. NEXT: q222 and q223, after the Face ID answers. CLOSED OFF 29 Dec: Stages 1 and 2 are live: 1a400d7 (q213, Gov), e2f9f9a (q214), 96f1dd0 (q215), 37b2d63 (q216), 5e72e4d and 060e0d9 (q218), 313a048 (q219), 02b610b (q217, built, switched off). Jamie checked as a user: same totals, a row saved and deleted, invoices, PDF, receipt, bank details and chat all fine. LEFT, each its own item: accord.finance_older_rows_locked, accord.postbox.

[x] finance.work_gap_check — DONE 30 Dec (Jamie, QUEUE-73), q235: Check your jobs, in Finance's Tax tab, for Jamie's own 2025/26 return. It only reads. Jobs in the calendar against money in, by kind of work: hair in the title is hairdressing, anything else is not sure until a tap. A job with no payment is "no bank payment found", which may be cash. It says which dates the calendar and the bank cover. Choices are kept in their own locked setting: no Finance row and no visit changes. Test check-your-jobs. CLOSED OFF 30 Dec: Commit 8f9be4b.

[ ] finance.kinds_of_work — OPEN 30 Dec (Jamie). AFTER LAUNCH. People name their own kinds of work, such as Gardening and Hairdressing, and see money in, money out and what is left for each. A default for each client that can be changed for one job, shared costs split between the kinds, and cash jobs picked up from the calendar. Why: HMRC wants separate records for each business, so this comes before accord.mtd_submission.

[x] accord.finance_new_rows_locked — DONE 29 Dec (Jamie). Everything new in Finance is locked on the device before it is saved: rows, imports, invoice dates and status, hourly rates, visit costs, bank and business details. Commits e2f9f9a, 96f1dd0, 37b2d63, 5e72e4d, 060e0d9, 313a048; tests statement-file-stays-here, imported-rows-locked, finance-rows-sealed, rates-and-details-locked, invoice-dates-locked.

[x] accord.page_rules — DONE 29 Dec (Jamie). Pages run only Bosly's own scripts and send only to Bosly. Commit 4a20ede (q220); test page-rules.

[x] accord.face_id_trial — DONE 29 Dec (Jamie). A trial page with made-up words, the owner only. Commit 44742ac (q221); test face-id-trial. It worked on Jamie's iPhone. The page goes when accord.postbox is live.

[ ] [BLOCKED] accord.finance_older_rows_locked — OPEN 29 Dec (Jamie). BEFORE ADS. Lock the Finance records saved before 29 Dec 2026, for every account. Waits for Jamie to say the 2025/26 tax return is filed; until then no older row is touched. Built and rehearsed (q217, move-finance.py), switched off. Then a one-off move for people who never open Bosly again.

[ ] accord.postbox — OPEN 29 Dec (Jamie). BEFORE ADS. The ways back in that do not need the server's key: Face ID, another device, words checked on the phone (q222), then Jamie's Mac as last resort with a 24-hour wait, an email and a Stop button (q223). Off for everyone until Jamie says yes. Last, the server stops giving out keys (q224), only after the others have worked for real. Design: FINANCE-ENCRYPTION.md part 3. 3 patches. QUEUE-69, q222 (29 Dec): Face ID, another device and words checked on the phone are in the code, switched off for everybody (lib/ways/switch.ts); test ways-back-in. QUEUE-70, q223 (29 Dec): the postbox, the Mac program (scripts/postbox.py), the 24-hour wait, the warning email and Stop are in the code, with no key in it yet; test postbox-rescue. Left: Jamie makes the key, the public half goes in, a trial on Jamie's account only, then everybody, then q224. CLOSED OFF 30 Dec: Commits 8405a09 (q222), a7f4b14 (q223), live and switched off.

[x] accord.coaching_page_words — DONE 30 Dec (Jamie, QUEUE-71), q233: Jamie's own words on /coaching and /consulting, with the title and description to match; the photo, booking form, privacy note and footer kept. Test coaching-page. CLOSED OFF 30 Dec: Commit 2ed425c.

[ ] ops.locked_backup_opened — OPEN 29 Dec (Jamie). BEFORE ADS. Jamie opens one locked database backup on the Mac by 5 January, before the last readable ones go. The three commands are in QUEUE-66.md. No patch.

[ ] ops.old_readable_db_copies — OPEN 30 Dec (Jamie, QUEUE-68). BEFORE ADS, after ops.locked_backup_opened. Readable copies of Accord's database from before 30 December that the 7-day clear-out does not take: morning-check.py lists them. Jamie decides which go; nothing is deleted without a yes. Then take the last sentence out of BACKUPS in lib/encryptionWords.ts and both llms files.

[x] accord.public_words_encryption — OPEN 29 Dec (Jamie). BEFORE ADS. The safety page, the FAQ and every other list of what is and is not encrypted say what is true today: new Finance entries, older ones waiting, Inbox not yet. Jamie approves the wording first. 1 patch. DONE 29 Dec (Jamie, QUEUE-68), q232: one file, lib/encryptionWords.ts, says what is encrypted, what is older, what is not yet and what is readable on purpose, and the safety page, FAQ, privacy page, roadmap and both llms files use it; test encryption-words-one-place. Jamie read the words, asked for two changes (no reminders; older readable backups owned up to), and ran it. CLOSED OFF 30 Dec: Commit cb974fe.

[ ] [BLOCKED] accord.privacy_wording — OPEN 29 Dec (Jamie). BEFORE ADS. Waits for Jamie: a yes to PRIVACY-WORDING.md, and the ICO number. Not deployed with the gap in. 1 patch.

[ ] accord.outstanding_part_payments — FOUND 29 Dec (QUEUE-67). Outstanding on Home ignores part payments, so it can say more is owed than is. 1 patch.

[ ] accord.pa_page_gone — FOUND 29 Dec (QUEUE-67). The old page /pa asks for routes that no longer exist, so it shows nothing useful. Remove it. 1 patch.

[ ] [BLOCKED] accord.words_match_what_it_does — OPEN 23 Dec (Jamie, QUEUE-59). BEFORE ADS. Audit what Accord really does and compare it, line by line, with the terms, privacy page, front page and sign-up wording. Waits for the Finance encryption and postbox stages of accord.finance_encrypted; not to be started before them. What it covers: what Accord collects, where it is stored, what is encrypted and what is not, who else sees any of it (the AI, email, Stripe, Cloudflare), how long it is kept and how it is deleted. List every mismatch, then draft the fixes for Jamie to approve. No wording changes without that yes. STARTED 30 Dec (Jamie, QUEUE-71): Jamie asked for the front page, FAQ and terms now; 17 mismatches, worst first, in ~/audit/WORDS-AUDIT.md. Nothing fixed. Left: Jamie's yes to fixes, the privacy page and sign-up line by line, and all of it again after q224.

[x] accord.transparency_page_gone — DONE 30 Dec (Jamie, QUEUE-72), q234: the transparency page, its route and every link to it are gone, and the old address goes to the safety page. It was out of date only because nobody renewed it. Test transparency-page-gone. CLOSED OFF 30 Dec: Commit 14f8d3e.

[x] accord.duress_verified — DONE 16 Dec (q105, QUEUE-24). Checked: there was no decoy; nothing ever read the phrase. Removed from Settings, with Legacy (no contact was ever told) and the General switches nothing read. Test settings-only-what-works. Was: FOUND 27 Nov. DuressSettings is shown on the Security tab, but nobody has verified that a duress phrase unlocks a decoy, or what it means for a default user under Option 1. The FAQ answer was removed until it is proven.


[x] accord.chat_says_why_it_failed — FOUND 27 Nov. When askModel returns ok:false (not_configured, model_failed, accord_required), /api/chat logs nothing and shows the same 'I don't have a way to answer that yet' as an unknown question. Three faults hid behind that one sentence. Log the reason, and tell the user when the model is unavailable rather than unknown. DONE 3 Dec (batch q1-q6, 7efe5c0..263e585).

[x] ops.env_one_source — FOUND 27 Nov. pm2's saved environment overrides .env.production for any key it already holds: process.env wins in getEnvVar and in Next's env loading. The revoked CLAUDE_API_KEY and claude-sonnet-5 stayed live after the file changed. Until fixed, a secret change needs its value loaded into the shell before deploy (set -a; eval the line; restart --update-env; pm2 save). Fix: recreate the processes so secrets come only from .env.production. DONE 23 Dec (Jamie, QUEUE-55), q227 and q228: scripts/serve-bosly.sh and start-gov.sh read the file at every start and it wins; pm2 is given no secret; deploy-safe.sh no longer uses --update-env. Tests secrets-from-one-file, gov.secrets_from_one_file.

[ ] accord.chat_memory_route_errors — FOUND 27 Nov. pm2 logs show a repeated stack trace from .next/server/app/api/chat/memory/route.js. Find and fix. NOTE 10 Dec: the route already has a fix (create no longer writes messages: null); needs a look at pm2 logs to confirm the stack trace stopped, then tick.


[ ] ops.old_transcripts_cleaned — FOUND 27 Nov. Gov's chat-transcript-*.jsonl files from before 82ace98 may hold customers' decrypted client names and totals, mixed with the founder's. Check which entries are not the founder's, and delete them. Keeping what we should not have is a UK GDPR problem.

[x] accord.activity_log_keeps_typed_text — DONE 29 Nov (dae1795). logInteraction takes no text: lib/chat/helpers.ts:62; test chat-log-has-no-words. Was: FOUND 27 Nov. logInteraction stores the user's typed message (500 characters) and 200 characters of the reply in activityLog. A typed client name is kept in plain text. Store the shape, or less.

[x] ops.anthropic_dpa_checked — DONE 29 Nov. Anthropic's DPA (with SCCs and the UK Addendum) is automatically part of the Commercial Terms that cover API keys; nothing to sign (support.claude.com article 7996862; anthropic.com/legal/data-processing-addendum). UK customers contract with Anthropic Ireland. Anthropic may not train on API customer content.

[ ] ops.ico_fee — FOUND 27 Nov. A UK controller must pay the ICO data protection fee unless exempt: tier 1 is £52 (£47 by direct debit), and the fixed penalty for not paying is £400. Confirm Bosly Limited is registered. PROGRESS 16 Dec (Jamie): the fee is paid, application submitted 16 Dec. LEFT: the registration number on the privacy page when it comes.


[ ] accord.founder_workspace_loads_slowly — FOUND 28 Nov (founder observation). Signing in to the founder account takes a long time to show data and often needs a refresh. Likely the vault boot: /me retried three times a second apart, then for the founder vault-key answers founder_excluded and boot falls through to the key-backup check, three more tries a second apart. Measure before changing.

[x] accord.home_screen_app_can_refresh — DONE (q9-home-screen-reload; deploy side d041231). Reload button in the home-screen app; test home-screen-reload. Was: FOUND 28 Nov (founder observation). Saved to the home screen, the app has no way to refresh, so the founder deletes and re-adds it. Add pull-to-refresh or a reload control, and check the service worker serves the new build after a deploy (accord.stale_page_after_deploy).

[x] accord.inbox_shows_mail — DONE 28 Nov. The code was fine: the crontab had lost every job but the backup and the outbox on or about 4 Nov, so mail sync never ran (lastSyncAt 2026-11-04). A hand-run sync fetched 8 messages with no errors; the crontab was restored from ~/audit/CRON.md (sync every 10 min, reminders hourly, state backup 03:30, monitor 03:15, checks 06:00 and 07:00), secrets filled from .env.production, never printed. Settings now shows every provider so a second IONOS mailbox can be added (45f2ded), and the duplicate /connections/email page, the dead AddAccountModal and their two routes are gone (a1ba546). Evidence: both mailboxes show lastSyncAt 2026-11-28 16:42; mail shows in the Inbox pill; contact@bosly.app added to the founder account from Settings. Was: FOUND 28 Nov (founder observation). No emails have appeared in the Inbox pill for a while. Check cron/sync-email (no secret, ROUTES.md), the connected-account password decrypt (sendMail falls back to ENCRYPTION_KEY), and the sync logs.

[x] accord.inbox_compose_new — DONE 28 Nov. New email in the Inbox pill beside Scan and Refresh: From (pick a connected mailbox, primary first), To (any address, with suggestions from contacts decrypted in the browser), Subject, Message; queued through /api/chat/fulfil from the chosen mailbox with the 60-second delay (881afb3, efdf883); after a send to a new address, Save as contact, encrypted in the browser (e773cb1). Also an Invoice button on each contact (fb824be). Evidence: the founder sent from Green Gayte; the log shows it sent; the new contact appeared in Contacts. Was: FEATURE 28 Nov. The Inbox can only reply to someone who has already emailed. A customer wants to write a new email to any client, from their own mailbox.


[x] ops.crontab_matches_the_list — DONE 10 Dec (q47-gov). The intended crontab is manifests/crontab.list, from Jamie (Q17), secrets as ***; check gov.crontab_matches_the_list fails on a missing or an unlisted job and never prints a secret. Was: FOUND 28 Nov. cron_sanity and cron_has_no_clashes compare the live crontab only against itself, so a deleted job passes both: the mail sync and waiting_well were gone for 24 days. Keep the intended crontab in the repo (from ~/audit/CRON.md) and add a check that fails when a listed job is missing from crontab -l.

[x] ops.cron_routes_fail_closed — DONE 10 Dec (q45, deployed with batch 9). Keep /api/prices deleted (Jamie, Q4); prices are updated by hand with scripts/update-prices.ts; Keep check verify-no-open-prices-route. The Accord routes were done in q24. Was: FOUND 28 Nov (CRON.md). sync-email checks no secret, and anyone can trigger IMAP logins for every account; reminders fails open when CRON_SECRET is unset; Keep's /api/prices has no auth. Give all three the outbox's fail-closed check, and send the secret in a header, not ?secret=. PROGRESS 3 Dec: crontab sends the secret in the x-cron-secret header only (via CRON_SECRET var); secret rotated after it was printed in chat. PROGRESS 9 Dec (63892c5, q24): all three Accord cron routes read x-cron-secret only; ?secret= is refused; test cron-secret-header-only. LEFT: Keep's /api/prices has no auth.

[x] ops.night_build_and_leads_scheduled — CLOSED 10 Dec (Jamie, Q18): they stay out of cron until a build needs them, because they cost money; manifests/crontab.list leaves them out on purpose. Re-open when a build needs them. Was: DECISION 28 Nov. Gov's night build (every 10 min; it calls Claude, so it costs money) and the three lead-scout jobs were left out of the restored crontab on purpose. Jamie decides whether they come back.

[ ] accord.invoice_from_any_contact — FEATURE 28 Nov. From the Inbox or a contact, the founder wants to start an invoice or a new email for any contact, not only someone who has already emailed. Design together with accord.inbox_compose_new.

[ ] ops.duplicate_mailbox_removed — NOTE 28 Nov. contact@bosly.app is connected to both jr-arnott@outlook.com and the founder account, so it is synced twice. Remove it from jr-arnott.


[ ] accord.mailbox_signature — FEATURE 28 Nov. Mail sent through Bosly has no signature: the founder's Green Gayte signature lives in IONOS webmail, which adds it there and not over SMTP. Add a signature per connected mailbox in Settings → Connections, appended by sendMail. Decide at the same time whether customers' mail carries the 'Sent with Bosly' footer. PROGRESS 11 Dec (q71): Settings, Branding has Your email signature (plain text, optional, settings.branding.signature); lib/email/signature.ts uses it, escaped, instead of the built-in lines, with the logo under it; the Sent with Bosly footer stays trial-only (Jamie, 3 Dec); test own-email-signature. LEFT: one signature per mailbox, if wanted (QUEUE-13 Q1). PROGRESS 11 Dec (q71): Settings, Branding has Your email signature (plain text, optional, settings.branding.signature); lib/email/signature.ts uses it, escaped, instead of the built-in lines, with the logo under it; the Sent with Bosly footer stays trial-only (Jamie, 3 Dec); test own-email-signature. LEFT: one signature per mailbox, if wanted (QUEUE-13 Q1).

[x] accord.reply_says_sent_when_it_failed — DONE 2 Dec (ad4e39c). InboxPill shows sent only when the route answers ok; test user-mail-one-path. Was: FOUND 28 Nov (COMPOSE.md step 9). The Inbox Reply says sent even when the send fails.

[x] accord.undo_cancels_queued_email — FOUND 28 Nov (COMPOSE.md step 8). Undo cannot cancel an email queued by compose or the assistant; the compose box tells the user to ask Bosly to cancel it instead. DONE 3 Dec (batch q1-q6, 7efe5c0..263e585).

[x] accord.email_preview_modal_deleted — DONE 29 Nov (d6588dc; its dead routes ebbc31b). Was: DECIDED 28 Nov. EmailPreviewModal is used nowhere; delete it in its own commit.


[x] accord.finance_words_true — DONE 28 Nov (080ff31). Pages said finance records were encrypted; only descriptions and categories are. The terms page claimed MTD record-keeping assistance and tax estimates; the button said Tax Pack (PDF) for a CSV. All now say what is true. Evidence: ~/audit/FINANCE.md; git apply --check clean; 69 green.

[x] accord.finance_records_have_a_date — DONE 28 Nov (62690e0). A Date field on adding and editing a record, today by default, never in the future, checked in the form and on the server; the date shows on each record. The column already existed; all 43 stored dates were YYYY-MM-DD. Evidence: the founder added and edited dated records. Was: FINANCE A1, size S. A finance record has no date field: every record is dated the day it is entered. Without it, quarterly totals are wrong. FIRST of the Finance work.

[x] accord.finance_hmrc_categories — DONE 28 Nov (a2333e2). HMRC's Self Assessment categories, written once in lib/finance/hmrcCategories.ts; old names mapped in the browser, stored data not rewritten; old 'tax' shown as personal and left out of business totals; subcontractors (not CIS) to cost of goods; a Business/Personal switch in edit. Data fix: 32 of the founder's records from 14 Oct were marked personal but were all work; moved to business in one checked transaction (backup /tmp/ftx-book-backup-20261128.csv). Evidence: the founder's records show as business under HMRC names. Was: FINANCE A2, size S-M. Categories do not match HMRC's Self Assessment self-employment categories, which quarterly updates must use.

[x] accord.paid_invoice_becomes_income — DONE 28 Nov (3ed39d9). Mark Paid asks for the date paid and, in one transaction, writes the invoice's one income record (business, Turnover, the total, that date); its id comes from the invoice id, so there are never two. Change date updates it and replaces any record the old route left; Mark unpaid undoes both; with the key not ready nothing is marked paid. Paid is set only through this route. Evidence: the founder marked paid, changed the date and marked unpaid. Was: FINANCE A3, size S. A paid invoice becomes income only with the vault unlocked, is dated the day of the click rather than the payment, and the quarterly maths counts it as other expenses.

[x] accord.finance_quarterly_view — DONE 28 Nov (add85e5). A Quarterly tab in Finance: MTD periods, standard (from 6 April) or calendar (from 1 April), saved per user; each period is the year to date, as HMRC asks; business records only, personal and old Tax left out; totals per HMRC category, built in the browser from decrypted records. Proved by tests/invariants/finance-quarterly.ts (boundaries, cumulative, exclusions, no mixing); tested in the app by the founder. The old wrong MTD code (lib/finance/mtd, /api/finance/mtd/quarterly) is deleted. Follow-up: records without a YYYY-MM-DD date are skipped silently; show a count.

[x] accord.finance_year_view_and_estimate — DONE 28 Nov (256de72). The tax year (6 April to 5 April, whichever periods are picked) per HMRC category, and an estimate: Income Tax (rUK or Scottish bands, Personal Allowance taper), extra tax from self-employment on top of other income, Class 4 NI on profit; business entertainment added back. Rates by year in lib/finance/taxRates.ts (2025/26, 2026/27; other years refused). Tax profile (Scottish, other income) encrypted with the vault key in the browser under finance.taxProfile. Proved by tests/invariants/finance-tax-estimate.ts; 69 checks green; tested in the app by the founder.

[x] accord.old_tax_bands_removed — DONE 9 Dec (q30). overview, tax-position and the 60% trap use taxRates.ts and taxEstimate.ts; tax-bands.ts and the unused scottish-tax.ts deleted; a year with no rates gives null; test one-tax-rates. Was: FOUND 28 Nov. lib/finance/tax/tax-bands.ts has its own rates and a wrong estimator, still used by two server routes and the tax-traps code. THE BUILD: move them onto lib/finance/taxRates.ts and taxEstimate.ts, delete tax-bands.ts. WHY before advertising: the assistant could quote a wrong tax figure. THE CHECK: grep finds no import of tax-bands; finance-tax-estimate passes.

[x] accord.tax_pack_export_true — DONE 28 Nov (ee611b9). The CSV export is built in the browser from decrypted records (the old server tax pack wrote 'Encrypted transaction' and blank categories; route deleted, gov check paid_routes_gated updated). Tax year (this or last) or this month; business only, with an Include personal tick; columns Date, Type, HMRC category, Description, Amount, Book; summary per HMRC category with Profit for tax from the same functions as the Quarterly tab (rangeTotals, profitForTax). Every field quoted; formula starts defused, plain numbers (a loss) kept as numbers. Proved by tests/invariants/finance-csv.ts; 69 checks green; tested in the app by the founder.

[x] accord.bak_files_removed — FOUND 28 Nov. Old .bak copies sit beside live code (components/workspace/FinancePill.tsx.bak-20261112-*). THE BUILD: list them (find . -name '*.bak*' -not -path './node_modules/*'), check none is imported, delete them, and add *.bak* to .gitignore. THE CHECK: find returns nothing. DONE 3 Dec: archived to ~/backups/bak-files-20261203.tgz, then deleted; find shows 0.

[ ] accord.finance_simplified_expenses — FINANCE A7, size M. Mileage, use of home and cash-basis settings are missing.

[ ] accord.finance_more_than_one_business — FINANCE A8, size L. One business per user.

[x] accord.finance_amounts_encrypted — DECISION, FINANCE. Amounts, receipts and imported bank rows are stored in plain text. Decide whether to encrypt them; quarterly totals can be made in the browser, but HMRC needs the totals, so those would reach the server. PART DONE 14 Dec (q93, Jamie: option 1): receipts are now encrypted in the browser with the vault key and the route refuses new plain ones; Privacy, Safety, the FAQ, the export, the welcome email and llms.txt say so. Amounts and imported bank rows are still plain: this item stays open for them. CLOSED OFF 29 Dec: DONE 29 Dec: decided (all of Finance) and live for everything saved from now on, amounts and dates included. Commits 96f1dd0 (q215), 37b2d63 (q216); tests imported-rows-locked, finance-rows-sealed. Rows saved before it are accord.finance_older_rows_locked.

[x] accord.receipt_on_edit_and_chat — DONE 14 Dec (q93 to q95, QUEUE-18). FOUND 14 Dec by Jamie: a record added in the chat (I spent 55 on fuel) saved, but its edit screen had no way to add a receipt; receipts could only be added with a new record, and they were sent and stored as plain images. Now one module, lib/actions/receipts.ts, encrypts every receipt in the browser with the vault key (image and file name), for the add form, the edit row and the chat; the finance route stores a receipt only through receiptsToStore, which refuses a new plain one; old plain receipts still open. THE CHECKS: (1) q93: the Finance edit row can view, add, replace and remove a receipt, using the same encrypted upload as the add form; the server never gets a plain image (test receipts-encrypted; claims-honest check 5 for the wording). (2) q94: in the chat, an expense or income just added shows Add receipt next to Undo; it opens the photo or file picker and attaches the receipt to that record id through attachReceipt, the edit row function; Undo still removes the record and its receipt. (3) q95: a chat-made record gets a receipt from the edit screen and from the chat button (test receipt-on-edit-and-chat).

[x] accord.receipt_always_fits — DONE 15 Dec (q96, QUEUE-19). FOUND 15 Dec by Jamie on the phone: in the chat, Add receipt with a normal camera photo said That receipt is too large to save. The photo was drawn once at 800 pixels, JPEG 0.7, and never measured; encrypting adds about 78% and a record is capped at 700,000 characters. THE CHECKS: (1) lib/actions/receipts.ts fitReceipt steps the long edge and the JPEG quality down until the encrypted size, worked out exactly, fits RECEIPT_TARGET_CHARS, so five fit on one record; (2) the add form, the edit row and the chat all go through it, and only receipts.ts makes a JPEG; (3) test receipt-always-fits: 12MP and 48MP stand-in photos, pure noise and five on one record all save, and a PNG from the browser is said plainly.

[x] accord.chat_reads_calendar — DONE 15 Dec (q97, QUEUE-19). FOUND 15 Dec by Jamie: What is on today? got I can't see your calendar from this chat. Now read tools calendar_show (a day or a range, up to 31 days) and invoices_unpaid (by client if named); the browser decrypts and answers from a template (lib/chat/showAsk.ts). Also found and fixed: the last 6 messages went back to the model, so a contact's details or an Inbox answer reached it, masked. THE CHECKS: (1) both tools are reads on the list routes, no fetch of their own; (2) the answer is built in the browser; (3) a private answer (calendar, invoices, contact, Inbox) goes to the model only as a note (historyForModel, PRIVATE_NOTE); test chat-shows-calendar-and-invoices.

[ ] accord.finance_tax_gaps — OPEN 15 Dec, Jamie chooses. Finance read against Self Assessment (SA103S and SA103F): the gap list, 19 rows, is in ~/audit/QUEUE-19.md section 3. Rows 13 and 14 (loans) are accord.finance_loans, row 7 (mileage) is accord.finance_mileage, row 9 (use of home) is accord.finance_use_of_home. Still open: VAT split (1), trading allowance (3), SA103S box numbers in the download (4), business percentage of a record (5, 6, 8), capital allowances (10), own use (11), CIS tax taken off (12), receipts and VAT in the download (16), other income all taxed as wages (17), accruals (18), losses (19). Bosly keeps records and gives an estimate; it does not file tax returns or do MTD.

[x] accord.finance_loans — DONE 15 Dec (q98, QUEUE-19; from accord.finance_tax_gaps rows 13 and 14). A loan saved as Business income counted as turnover, and the chat could do it. THE CHECKS: (1) Loan received is never income: not in turnover, profit or the estimate (countsForBusiness leaves loans out); (2) a repayment is saved as two records by addLoanRepayment, the capital (not a cost) and the interest (a cost), or none; (3) the chat records a loan as Loan received whatever type the model picked, and asks the interest part of a repayment once; (4) the Tax tab and the download show loans apart; test finance-loans. No £500 interest cap: removed for the cash basis from 2024-25.

[x] accord.finance_mileage — DONE 15 Dec (q99, QUEUE-19; from accord.finance_tax_gaps row 7). Business miles per trip (day, miles, car or van or motorbike, from and to or a note), kept encrypted per tax year in settings. HMRC flat rates from GOV.UK (checked 15 Dec 2026): 45p to 2025-26, 55p from 2026-27 for the first 10,000 car and van miles, then 25p; motorbikes 24p. THE CHECKS: (1) the year total and the claim on the Tax tab, taken off profit for the estimate and in the download; (2) the rule against claiming the rate and the running costs for one vehicle is shown, with a warning when both appear; (3) the chat logs a trip (mileage_log) with Undo; test finance-mileage.

[x] accord.finance_use_of_home — DONE 15 Dec (q100, QUEUE-19; from accord.finance_tax_gaps row 9). Hours worked at home each month, kept encrypted per tax year. HMRC flat rate from GOV.UK (checked 15 Dec 2026): 25 to 50 hours £10, 51 to 100 £18, 101 or more £26 a month. THE CHECKS: (1) the claim on the Tax tab, taken off profit for the estimate; (2) in the download; (3) phone and internet are said to be apart; test finance-use-of-home.

[x] accord.large_bodies_outside_middleware — DONE 15 Dec (q101, QUEUE-20). FOUND 15 Dec by Jamie, live after batch 19: every receipt save failed (Finance add, the chat Add receipt), and pm2 logged Response body object should not be disturbed or locked in /api/finance/ftx and /api/user/settings: the q70 bug again. q70b took routes out of the middleware matcher by a hand list on 11 Dec, and its test pinned these two inside; receipts reached ftx later (q93, q96), and settings carries the logo and, since q99 and q100, the encrypted miles and hours. Also after a failed save, Cancel and reopen still showed the record and its receipt, and a failed edit closed its row as if saved. THE CHECKS: (1) /api/finance/ftx, /api/user/settings and /api/chat/memory are out of the matcher, in OUTSIDE_MIDDLEWARE and next.config, with the session and the per-account limit in the route; (2) test no-large-body-in-middleware finds every route that reads a receipt, photo, logo, attachment, base64, PDF, file upload, CSV, ICS, the chat history or the settings object, and fails if one is inside the matcher; (3) test failed-save-says-so: a failed save says what failed and why (lib/actions/saveFailed.ts), never shows Saved, Cancel clears the form, and the edit row stays open.

[x] accord.lists_update_after_save — DONE 15 Dec (q102, QUEUE-21). FOUND 15 Dec by Jamie, live after batch 20: after a save in Finance the new record did not show and the other records went until the app was restarted; a Home Screen app has no refresh. Two faults in the list load, there since before q93: loads overlapped (after the save, on focus, on visibilitychange, on every data-changed event) and the last to answer won, even one that began before the save; and a refused read (signed out, billing, too many) emptied the list. Invoices could be emptied the same way. THE CHECKS: (1) lib/lists/listLoad.ts: only the newest load sets a list, and a list comes only from a good answer, else it is kept and the reason shown; (2) Finance shows a new, changed or deleted record at once, then reloads; the chat's records show on the data-changed reload; (3) Finance invoices, Calendar (events and its contact picker) and Contacts load the same way; test list-shows-saved-record saves a record against a stand-in server and checks the list.

[x] accord.receipt_picker_not_camera_only — DONE 15 Dec (q103, QUEUE-22). FOUND 15 Dec by Jamie on the iPhone: Add receipt opened the camera only, with no Photo Library or Choose File. The Finance add form's input had capture=environment, and so did the calendar job editor's Take Photo input (an unused component). THE CHECKS: (1) no file input anywhere in app, components or lib has a capture attribute, in JSX or set in code, so receipts, logos and every other upload get the iOS menu; (2) pickReceiptFile (edit row and chat) makes a hidden input with no capture, accepting photos, in the page while the picker is open; test receipt-picker-no-capture. Receipts take photos only (image/*): a PDF cannot be made smaller or encrypted as a photo.

[ ] accord.receipt_pdf — IDEA 15 Dec (after launch): accept PDF receipts. Encrypted in the browser as raw bytes with the same vault key as photo receipts, with a size limit, and viewed or downloaded from the Finance edit row. Today receipts are photos only (image/*): they are made smaller and encrypted as a photo (lib/actions/receipts.ts). Jamie, 15 Dec: not now.

[x] accord.coaching_page — DONE 15 Dec (q104, QUEUE-23). Jamie, 15 Dec: the consultancy page (website repair, a day rate, maintenance from 50 pounds) became AI coaching for small businesses: two hours one to one, in Brighton or online, a cheat sheet and a 30-minute follow-up, 195 pounds. One page at /coaching and /consulting (canonical /coaching), both public and in the sitemap; the enquiry form is the call to action, Book a free 15-minute call, on the same route. llms.txt says the same. THE CHECKS: test coaching-page (both addresses, the copy, the price, the form, no old wording left).

[x] ops.health_page_honest — DONE 17 Dec (Jamie, q133, QUEUE-33, GOV-AUDIT). /api/health/smoke answered 200 with the database down. Now one failure is a 503, for the deploy and for the monitor outside. Test health-page-honest.ts.

[x] ops.stopped_jobs_are_told — DONE 17 Dec (Jamie, q134 and q136, QUEUE-33). Each email job records when it finished; runners/watch_jobs.py emails Jamie within the hour when one stops or a night's backup is missing, cut short or half the size; /api/health/jobs tells the monitor outside. Test email-jobs-watched.ts, check gov.stopped_jobs_are_told.

[x] gov.ai_emails_need_approval — DONE 17 Dec (Jamie, q135, QUEUE-33). send_email only proposes: Gov's page shows the whole email and it goes when Jamie presses Send, once, within an hour. Before, the AI set confirmed=True itself. Check gov.ai_emails_need_approval.

[x] ops.lockdown_is_real — DONE 17 Dec (Jamie, q137, QUEUE-33). bosly-lockdown stops Accord, proves it, and stays stopped after a restart; deploys and Gov's approvals refuse while it is on. Before, it only printed that it did. Check gov.lockdown_is_real.

[x] ops.home_network_closed — DONE 18 Dec (Jamie, STEPS-HOME-NETWORK.md). Part A took Gov and Keep out of nginx; Part B turned the firewall on, SSH from the home network only. Evidence: the script printed DONE, SSH from the Mac still works after a new login, and https://bosly.app/api/health/smoke says pass.

[x] ops.phone_alerts_uptimerobot — DONE 18 Dec (Jamie, STEPS-MONITOR.md). Two UptimeRobot keyword monitors, every 5 minutes, alerts in the phone app: "Bosly" on https://bosly.app/api/health/smoke and "Bosly emails" on https://bosly.app/api/health/jobs, both for "status":"pass". Evidence: a test alert reached Jamie's phone, and the keyword was put back afterwards.

[x] gov.one_next_action — DONE 18 Dec (Jamie, q139, QUEUE-34). One item, not a menu: BEFORE LAUNCH first, then BEFORE ADS, then the smallest, with one sentence of why. It is NEXT.md's first line, the box at the top of Gov's page and the first thing the bosly command prints. lib/next_action.py; check gov.one_next_action. The morning email comes with gov.morning_email.

[x] gov.todo_list_of_ten — DONE 18 Dec (Jamie, q140, QUEUE-34). TODO.md opens with the next action, then the top ten in the same order, then how many more and where: NEXT.md has all of them in that order. Check gov.todo_top_ten. Still to do, after launch: hide ideas, and retire NEXT.md.

[x] gov.start_dates_wait — DONE 18 Dec (Jamie, q141, QUEUE-35). An item with a start date still to come is never the next action and not in TODO.md's top ten until that day; NEXT.md lists it last with the date. A start date is "On when the 9 must-do patches are done and tested (batch 40)" at the start of the item, "not before the 9 must-do patches done and tested (batch 40)" or "start when the 9 must-do patches are done and tested (batch 40)"; "fails daily from" is not one. TODO.md and NEXT.md change at the next scripts/gen_todo.py; Gov's page and the bosly command at once. Checks gov.one_next_action and gov.todo_top_ten.

[ ] gov.close_session_command — FOUND 17 Dec (Jamie). scripts/close_session.py: one command records what got done and what is next, and commits it. AFTER LAUNCH. Butler 3 of 5, 1 patch. Replaces the four manual steps in WORKING_AGREEMENT.md.

[ ] gov.morning_email — FOUND 17 Dec (Jamie). One email every morning, five lines: Accord is fine or what is wrong in plain words, then the one next action. AFTER LAUNCH. Butler 4 of 5, 1 patch, after gov.one_next_action. Replaces the failure email and gov.weekly_health_report.

[ ] gov.two_kinds_of_alarm — FOUND 17 Dec (Jamie). What affects customers is told at once; Gov's own machinery once a week in one line. AFTER LAUNCH. Butler 5 of 5, 1 patch. Fix three false alarms: the cost trend, the cost table, and waiting_well, which fails daily from 17 Jan 2027.

[ ] gov.jarvis_step_1_one_gate — FOUND 17 Dec (Jamie). Everything that leaves or changes goes through the q132 gate, and each skill has its own short list of tools. AFTER LAUNCH. Jarvis step 1, 2 patches. Done when a test shows the Research skill cannot write, send or approve. Emails are done (q135).

[ ] gov.jarvis_step_2_run_the_day — FOUND 17 Dec (Jamie). "What now?" gets one action and its first small step; a bad day holds the rest; one word closes the session. AFTER LAUNCH. Jarvis step 2, the five butler fixes and then reminders, 1 more patch. Jamie decides first if it may speak unasked.

[ ] gov.jarvis_step_3_research — FOUND 17 Dec (Jamie). Reads the open web and nothing else: every claim has a link, and it says what it could not check. AFTER LAUNCH. Jarvis step 3, 2 patches. Never holds a tool that changes or sends. Takes over the Monday market watch, in three lines.

[ ] gov.jarvis_step_4_build — FOUND 17 Dec (Jamie). Hands plan items to terminal Claude and collects the QUEUE file (gov.drives_terminal_claude). AFTER LAUNCH. Jarvis step 4, 3 patches. Approval always; never deploys.

[ ] gov.jarvis_step_5_market — FOUND 17 Dec (Jamie). Drafts posts in Jamie's voice and checks the claims (no health claims, no MTD). AFTER LAUNCH. Jarvis step 5, 2 patches. Jamie approves each one before anything goes out.

[ ] gov.jarvis_step_6_invest — FOUND 17 Dec (Jamie). Teaches and explains; suggestions come from Keep's fixed rules; amounts stay on Keep's page and never reach an AI; never trades. AFTER LAUNCH. Jarvis step 6, 2 patches, after the Keep items, not before the 9 must-do patches done and tested (batch 40). FCA solicitor before any other user.

[x] gov.ai_writes_need_approval — DONE 17 Dec (Jamie, q132, QUEUE-32). write_file and patch_file only propose: Gov's page shows the exact diff, and nothing is written until Jamie approves it there, once, within an hour. Folders whose files are run are refused for good. Only committed code is run, by the AI and by the daily runner. Every attempt is in the Gov report. Also closed: grep_file read any file, .env included; plan_write took any file; /fix wrote to live files before approval. Check gov.ai_writes_need_approval.

[x] accord.outlook_in_the_words — DONE 17 Dec (Jamie, q131, QUEUE-30). public/llms-full.txt names Outlook, Hotmail and Live with the other mailboxes, and says work and school accounts are not supported yet. Nowhere else listed only the first four. Test words-match-the-app.

[x] accord.dont_invoice — DONE 17 Dec (Jamie, q130, QUEUE-29). Ready to invoice has Don't invoice, done at once with Undo. The job leaves To invoice too. Undo is also in the Calendar's panel, at any time. Kept as invoicedAt with no invoiceId, so a job on an invoice cannot be touched. Test dont-invoice.

[x] accord.active_three_sections — DONE 17 Dec (Jamie, q129, QUEUE-28). Active has Today, Ready to invoice (jobs from the last 30 days not on an invoice, newest first) and Coming up (7 days, Edit only), then Tasks. Today's job no longer goes when it starts. The Calendar's panel has the same Prepare invoice, for today and past jobs. An invoice made from a job is kept under the month of the work. Test active-three-sections.

[x] accord.mailbox_comes_back — DONE 17 Dec (q127, QUEUE-27). One failed check, even a network fault, marked a mailbox as not working and it was never tried again. Only a refused sign-in marks it now, and it is tried every hour. Test mailbox-comes-back.

[x] accord.lock_screen_ways_out — DONE 17 Dec (q114, QUEUE-26). After paying, the lock screen can check again, and asks by itself when the person comes back. Delete account opens the right place. Test lock-screen-ways-out.

[x] accord.trial_says_when — DONE 17 Dec (q116, QUEUE-26). The workspace says when the free trial ends and how many days are left. Test trial-says-when.

[x] accord.refund_stops_payments — DONE 17 Dec (q119, QUEUE-26). Jamie: a full refund cancels the subscription and locks; a part refund does neither. Test refund-stops-payments.

[x] accord.first_steps — DONE 17 Dec (q122, QUEUE-26). An empty workspace shows four first steps: a client, a job, an invoice, connect email. Test first-steps.

[x] accord.export_can_be_read — DONE 17 Dec (q123, QUEUE-26). Export my data opens the encrypted parts in the browser: a page to read, or JSON. Tasks were missing and are in it now. Test export-can-be-read.

[x] accord.trial_emails — DONE 17 Dec (q126, QUEUE-26). A welcome email on the first sign-in, and one about 3 days before the free trial ends, in UK daytime, once each (words approved by Jamie). The second is sent by the hourly reminders job. Test account-emails.

[ ] ops.backup_usb_drive — OPEN 17 Dec (Jamie). BEFORE ADS. Jamie prepares the USB drive; then run ~/audit/drive-setup.sh (asks for disk name, checks TRAN=usb and no mountpoints, typed YES before wipe, backs up /etc/fstab, adds the line only once, ends DRIVE OK); then build the nightly encrypted copy and the check that fails if the drive is missing or the last copy is older than 2 days. The copy is locked with the backup key (ops.backups_encrypted), so that key comes first. The script is written and tested with stand-ins, never on a real drive.

[ ] ops.offsite_backup_b2 — OPEN 17 Dec (Jamie). AFTER LAUNCH, once Bosly is earning. Copy the encrypted backups off the site, to Backblaze B2. The USB drive (ops.backup_usb_drive) sits beside the server, so a fire or a theft could take both. THE CHECK: restore one from B2 onto a scratch database.

[ ] accord.accord_document_current — OPEN 17 Dec. AFTER LAUNCH. docs/ACCORD.md outside section 1.1 still describes the old product: a free tier, ten pills, no cloud AI, a PIN backup. Rewrite it, or mark it as history.

[x] accord.adhd_positioning — DONE 17 Dec (q111, QUEUE-25). Jamie, 17 Dec: Bosly is the admin app for self-employed people with ADHD. The front page, title, description, share text, structured data and llms.txt say so, from lib/positioning.ts. Never a health claim: built for, never treats, helps or manages. Test adhd-positioning.

[x] accord.homepage_server_text — DONE 17 Dec (q111, QUEUE-25). The front page sent only a spinner until the browser had checked for a session. Its words are now in the HTML as sent; only the sign-in forms wait. Test adhd-positioning renders the page on the server.

[x] gov.db_checks_run_from_cron — DONE 17 Dec (q112, QUEUE-25). Checks that read DATABASE_URL only from the environment could not run from cron, and failed with COULD NOT EVALUATE. hasProduct_vault_false, invoices_month_filter and invoices_months_list now use lib/db_url.py (the environment, then .env.production). The two invoice checks test the rule the routes use, workMonth then issueDate, and fail if the route changes.

[x] gov.vault_plaintext_calendar_rule — DONE 17 Dec (q113, QUEUE-25). Jamie: the check allows events imported from a calendar file (ics-import) and fails on any other readable title, notes, place or client. It no longer counts the word [encrypted] as readable, runs from cron, and exits 1 on a fault. Encrypting imports is accord.encrypt_calendar_imports.

[x] accord.encrypt_calendar_imports — DONE 22 Dec (Jamie, QUEUE-50), q199. The file is read in the browser and the title, notes and place are locked before anything is sent. Importing the same calendar again locks the events an older import saved readable. Those not imported again stay readable, so Privacy, Safety and the FAQ say imported before 2027.

[x] accord.email_outlook_hotmail — DONE 17 Dec (q128, QUEUE-27). EVIDENCE, Jamie's live test on 17 Dec with a real Hotmail account: it connected; an invoice with its PDF was sent and is in Sent Items; an email arrived in Bosly's Inbox and was dismissed. KEEP: the Microsoft secret runs out on the date chosen when it was made, and every Outlook mailbox stops until there is a new one (MICROSOFT-ENTRA-STEPS.md, Part 4). Test outlook-connects. Was: BUILT 17 Dec (q128, QUEUE-27), off until OUTLOOK_CLIENT_ID and OUTLOOK_CLIENT_SECRET are set. Microsoft sign-in and Graph, tokens encrypted. Until then the connect screen says it is coming. LEFT for Jamie: MICROSOFT-ENTRA-STEPS.md, then Part 6 of it with a real mailbox. The secret runs out after a year. Test outlook-connects. Was: OPEN 16 Dec (Jamie). BEFORE ADS, do not build yet. Outlook.com, Hotmail and Live accounts can connect, for sending and for the Inbox. Microsoft blocks basic-auth IMAP and SMTP for these, so use OAuth: a free Microsoft Entra app registration, then Graph, or IMAP/SMTP with XOAUTH2. Tokens are stored encrypted, like the other mail credentials. Until it ships, the connect screen says plainly which providers work (Gmail, Yahoo, iCloud, IONOS) and that Outlook/Hotmail is coming. NOTE: an iCloud connection reaches only the iCloud mailbox, not other accounts added to Apple Mail on the phone.

[x] accord.trial_pays_at_the_end — DONE 16 Dec (q106, QUEUE-24). Subscribing in the trial takes the first 25 pounds when the trial ends (Jamie). In its last two days Stripe cannot wait, so it is taken today and the button says Pay 25 pounds today. Test trial-pays-at-the-end.

[x] accord.first_screen_true — DONE 16 Dec (q107, QUEUE-24). Outstanding shows what is owed (it always said 0), counts and words agree (1 item), a name is not wiped while typed or saved as Dave null, and deleting a sent invoice asks first. Test first-screen-true.

[x] accord.delete_stops_payments — DONE 16 Dec (q109, QUEUE-24). Deleting an account cancels its Stripe subscription first, and deletes nothing if that fails; then the rows, then the files (Inbox list, saved answers, logo, queued email). Test delete-stops-payments.

[x] ops.account_leftovers_cleaned — DONE 21 Dec (Jamie, QUEUE-43). FOUND 21 Dec (deletion-check.py): after 5 deletions, 2 ChatMemory and 8 UsageEvent rows, 3 undo-queue entries, 2 logo folders, 3 saved chat answers and 10 inbox lists were left (~/audit/DELETION-FINDINGS.md). cleanup-leftovers.py removed them, after asking: the rows in one transaction, the files; counts only, nothing printed. No copy kept; the nightly backup is the way back.

[x] accord.undo_queue_prunes — DONE 21 Dec (Jamie, QUEUE-43), q171. Every write to the undo queue drops every expired entry, anyone's; before, one account's were dropped only when that account added another. Test undo-queue-prunes.

[x] accord.delete_removes_every_file — DONE 21 Dec (Jamie, QUEUE-43), q172. Deleting an account also removes its undo-queue entries and any old data/finance-audit.<id>.jsonl. Test delete-removes-every-file.

[x] accord.mailbox_disconnect_removes_list — DONE 21 Dec (Jamie, QUEUE-43), q173. Disconnecting a mailbox removes its inbox list (an encrypted copy of the message list). Test mailbox-disconnect-removes-list.

[x] accord.late_writes_after_delete — DONE 21 Dec (Jamie, QUEUE-43), q174. The saved chat answers, the inbox lists and the logo upload are written only for an account or mailbox that still exists, and taken back if it was deleted meanwhile (lib/account/stillThere.ts). Test late-writes-after-delete.

[x] accord.memory_usage_linked — DONE 21 Dec (Jamie, QUEUE-43), q175. ChatMemory and UsageEvent belong to their account in the database (foreign keys, deleted with it); a late save for a deleted account is refused. Migration 20261221150000_memory_usage_linked, one transaction. Test memory-and-usage-linked.

[x] gov.no_account_leftovers — DONE 21 Dec (Jamie, QUEUE-43), q176. A daily check (fast tier, high): nothing of a deleted account or a disconnected mailbox is left, every kind above, read only and counts only (lib/account_leftovers.py). Self-test on a throwaway database with one of every kind planted.

[x] accord.statement_view_no_fake_ids — DONE 21 Dec (Jamie, QUEUE-44), q177. FOUND 21 Dec (Jamie, doing taxes month by month; ~/audit/FINANCE-FINDINGS.md). After a CSV import the list showed the file's preview rows, whose ids are made up; Delete sent one and the screen said "try again". Now the list goes back to the saved records on the statement's month, a preview row has no Edit or Delete, there is a way back, and a missing record is said plainly. Test finance-statement-view-no-fake-ids.

[x] accord.import_uk_dates — DONE 21 Dec (Jamie, QUEUE-44), q178. Bank file dates were read by JavaScript's reader first (05/11/2026 as 11 May), so the 1st to the 12th of every month landed in other months. Now one way per file, day first (UK) unless the file shows otherwise; DD/MM/YY, "05 Nov 2026", "5-Nov-26", times; account lines above the header (Nationwide), no header (HSBC), Barclays' Memo. Test import-uk-bank-layouts: 13 bank layouts (as generally described, not copied from real downloads).

[x] accord.import_fixes_swapped_dates — DONE 21 Dec (Jamie, QUEUE-44), q179. Importing the same statement again moves each row the old reading saved wrong (date, and Barclays' lost descriptions) to what the file says, adds nothing twice, says how many it moved. The old reader is kept word for word, only to find those rows (lib/finance/csv-parser-legacy.ts). Test import-fixes-swapped-dates (March, July, October, November, December; UTC and UK time).

[x] accord.statement_not_kept_in_browser — DONE 21 Dec (Jamie, QUEUE-44), q180. The parsed statement (descriptions, amounts) is no longer kept in the browser's storage; the copy earlier versions left is removed. Test statement-not-kept-in-browser.

[x] ops.finance_reimport_statements — OPEN 21 Dec (Jamie, QUEUE-44). Jamie: run ~/imported-statements.py (read only) to see every statement imported and how many rows may be on a wrong date, then import each statement again from the same file; Bosly moves those rows and says how many. Then check the months before the tax return. BEFORE LAUNCH. 1 task, no patch. REPLACED 22 Dec (QUEUE-46) by ops.check_statements: importing again was not safe for rows Jamie had edited until q184.

[x] accord.invoice_income_shows_client — DONE 21 Dec (Jamie, QUEUE-45), q181. FOUND 21 Dec (Jamie; ~/audit/INVOICE-PAYMENTS-FINDINGS.md). Transactions showed "Invoice 42" with no client: the name is only in the encrypted invoice, and the pill had only the month's invoices. Now it asks for the invoices behind the income records by id (/api/invoices?ids=, your own, still encrypted), decrypts them in the browser and shows the client. Test invoice-income-shows-client.

[x] accord.payment_belongs_to_invoice — DONE 21 Dec (Jamie, QUEUE-45), q182. Income was counted twice when the client's bank payment was made Business (choosing a category does that) beside the paid invoice's own record. A payment can now belong to its invoice (FinanceTransaction.invoiceId, migration 20261221180000_payment_belongs_to_invoice); then only the invoice's record counts: totals, tax estimate and the CSV export count the pair once. Linked when the invoice is marked paid with it (one transaction); ended when it is marked unpaid. ~/audit/finance-double-count.py counts the pairs left (read only). Test payment-belongs-to-invoice.

[x] accord.payment_match_suggestions — DONE 21 Dec (Jamie, QUEUE-45), q183. In the browser only: a money-in row with the same amount as an invoice, the client's name in the bank description and a near date is offered as that invoice's payment; "Yes, this pays it" marks an unpaid invoice paid on the bank's date and links the payment, or links a paid one; "Not this one" (ids only, this device); Undo match. Works on rows already imported. Not covered: one payment for several invoices, part payments, bank fees. Test payment-match-suggestions.

[ ] ops.match_invoice_payments — OPEN 21 Dec (Jamie, QUEUE-45). Jamie: run ~/finance-double-count.py (read only), then in Finance confirm or dismiss each suggested match until it finds none left; check the months before the tax return. BEFORE LAUNCH. 1 task, no patch. QUEUE-68: Built and live: Accord 3c841c9, 102d895 (QUEUE-45), 2b3a810, c1f642b (QUEUE-48). Counted on the live database when batch 68 ran: 1 that may be counted twice, 11 payments matched; 0 newer encrypted rows cannot be counted there. Left: match or dismiss those in Finance.

[x] accord.import_again_is_safe — DONE 22 Dec (Jamie, QUEUE-46), q184. Importing a statement a second time added a copy of every edited row and left an edited row on its wrong date; the second of two equal payments on one day, and a refund with its payment's text, were dropped. The browser now plans the import against every saved row, decrypted there (lib/finance/importPlan.ts), counting equal rows; the server saves it in one transaction (importApply.ts). Second copies already there are offered ("Put them right"), never removed by themselves. After an import each statement is shown against Bosly: rows and totals. ~/check-statements.py proves it from the database. Test import-again-is-safe.

[x] accord.bank_payments_by_client — DONE 22 Dec (Jamie, QUEUE-46), q185. Check your payments: money in, one line per client, one tap, Undo at any time. Payments are matched to invoices by client, amount and date; an invoice is paid on the bank's date and keeps its own; the rest is income, "Created from bank payment". No backdated invoices. A payment that could count twice is held with the reason. All in the browser; POST /api/finance/ftx/settle gets ids and locked text. The month list goes back to the first record. Test bank-payments-by-client.

[x] accord.bank_costs_by_shop — DONE 22 Dec (Jamie, QUEUE-46), q186. Money out, one line per shop, with a guessed or remembered category; "The rest is not work" in one tap. Test bank-costs-by-shop.

[x] accord.bank_direction — DONE 22 Dec (Jamie, QUEUE-47), q192. FOUND 22 Dec (Jamie): payments to themself, a helper and a lender were saved as money in. The bank's words ("Faster payment") beat the minus sign since July 2026. Now the in and out columns, the minus sign, then the balance decide. Importing the same CSV again offers to turn the wrong rows round, keeping edits, with Undo. Test bank-direction-proved works out in and out from the raw file, never from Bosly's reader.

[x] accord.payment_kinds — DONE 22 Dec (Jamie, QUEUE-47), q193. One list for every payment: all work costs with "Staff and helpers", "Paid to myself", "Between my own accounts", "My own money put in", loans, not work. A money in / money out switch in Edit. Test payment-kinds.

[x] accord.loan_repayment_interest — DONE 22 Dec (Jamie, QUEUE-47), q194. A loan repayment is one record with its interest on it, locked; only the interest is a cost. Test finance-loans.

[x] accord.deleted_rows_stay_deleted — DONE 22 Dec (Jamie, QUEUE-47), q195. A deleted bank row leaves a mark (HMAC with the user's key, made in the browser), so importing again leaves it out and says so, with "Bring it back". Table DeletedBankRow. Test deleted-bank-rows.

[x] accord.any_bank_csv — DONE 22 Dec (Jamie, QUEUE-47), q196 (Jamie: "this needs to work with all bank csv's"). Columns are found by name, or from the rows themselves; tabs, pipes, UTF-16, Windows letters, no header. What a file does not say is asked, never guessed; what is left out is counted. Test any-bank-csv, on made-up samples: real files of other banks still to try.

[x] accord.who_paid_this — DONE 22 Dec (Jamie, QUEUE-48), q197 (Jamie: a cheque has no name on it). "Who paid this?" on any money in, in Edit and in Check your payments: a client or a new one, then their invoices, closest amount and date first, one tap, or no invoice, with Undo. A different name can be remembered; a cheque or cash never. Matching stays in the browser. Test who-paid.

[x] accord.import_complete_in_words — DONE 22 Dec (Jamie, QUEUE-48), q198. After an import: from when to when, money in, money out, and "complete" only when the balance column shows nothing is missing; else the days of the jump. Monzo has no balance column, so the totals are for you to compare. Revolut's fee is counted. Test import-complete-in-words.

[ ] ops.check_statements — OPEN 22 Dec (Jamie, QUEUE-46). Jamie: put every bank CSV from 6 April 2025 on in ~/statements, run ~/check-statements.py, import again what it names (all in one go), and run it until it says PROVED. Then Check your payments. For the 2025/26 return, due 31 Jan 2027. Replaces ops.finance_reimport_statements. BEFORE LAUNCH. 1 task, no patch.

[x] accord.payment_for_several_invoices — DONE 22 Dec (Jamie, QUEUE-48), q187. The bank payment counts, on the bank's date; an invoice's own record counts only what no payment covers. Table InvoicePayment; old matches copied in. Part-paid invoices show what is left. Test payment-for-several-invoices.

[x] accord.paid_date_saves — DONE 23 Dec (Jamie, QUEUE-58), q230. A new date paid on an invoice saves, and says which month and tax year the money counts in, or says why not, on that invoice and in view. One paid by a bank payment has no date to pick: it says "Paid on 12 Nov 2026, from your bank" with Undo match. Test paid-date-saves-or-says. CLOSED OFF 29 Dec: Commit dc170ac.

[x] accord.fields_say_why — FOUND 23 Dec (QUEUE-58). Every date and amount box in Finance and Invoices saves what was typed or says why: no minus or zero amounts, no blank date turned into today, no greyed-out button without a reason. The 13 found are in QUEUE-58.md. 1 patch. DONE 23 Dec (Jamie, QUEUE-59), q231: all 13, and an invoice can be paid before its own date, with a note. Test fields-save-or-say-why. CLOSED OFF 29 Dec: Commit 3df8340.

[ ] accord.invoices_month_view_simple — OPEN 22 Dec (Jamie, QUEUE-46), q188. AFTER THE TAX RETURN. The month shows only invoices dated in it, and one line for older unpaid ones. 1 patch.

[x] accord.calendar_import_repeats — DONE 22 Dec (Jamie, QUEUE-50), q199. Every repeat, moved and cancelled visits, UK summer time, whole titles. Says what came in, from when to when, and what was left out and why, with Undo. An iPhone is told it needs a Mac; a Mac gets the exact clicks. Not done: linking visits to clients (accord.check_your_month). Not tried on a real Apple file. Tests calendar-file-read-right, calendar-import-steps.

[x] accord.chat_money_matches_finance — DONE 22 Dec (Jamie, QUEUE-49), q201. "How much did I earn this month?" added up every record on the server: personal money, loans, own transfers. Categories are encrypted, so the server cannot do it. Income, costs, profit and tax are now answered in the browser from Finance's own records and functions, in the app's chat and in the owner's (which sent them to the Executive). Nothing about money is cached or sent on. One client or shop: it says it cannot split it yet. Wordings it does not know go to the model, which can only ask for Finance's answer; the owner's chat has no such step. Test chat-money-matches-finance.

[x] accord.client_name_not_in_address — DONE 22 Dec (Jamie, QUEUE-50), q200 (found by Claude). Opening a day in the calendar with a client's visit sent the client's name, readable, in a web address, which a web server's log can keep, and showed every invoice as theirs at 0.00. Names are now matched in the browser. nginx logs are set to go after 14 days. Test client-name-not-in-address.

[x] accord.check_your_month — DONE 22 Dec (Jamie, QUEUE-51), q202, q203, q204, as far as Jamie asked. Visits that were over before they were imported stay out of To invoice and Ready to invoice. Whose visit is this?: one question for each title, one list of remembered names with Who paid this?, encrypted. Then the visits with no invoice and no payment: make the invoice, say what paid for it, or not charged. Undo everywhere, no total changed, matching in the browser. Not built, not asked for: invoices with no payment, and payments with no visit. Tests imported-past-visits-not-to-invoice, whose-visit-is-this, visits-not-charged.

[ ] accord.materials_by_client — OPEN 22 Dec (Jamie, QUEUE-51). AFTER THE ADS. On a payment out for materials, suggest the client from the visits on or near that date, marked as a guess; split across clients, or General stock. It never changes the tax totals. Design: CHECK-YOUR-MONTH.md, section 4. 1 patch.

[x] accord.fixes_before_ads — DONE 22 Dec (Jamie, QUEUE-52), q205 to q211. Scottish bands for 2025/26 put right, every rate checked on GOV.UK. No tax figure while payments are unsorted. An old payment never closes a new invoice without a yes, and the ones it may have hit are listed. Name and bank details asked before the first invoice; an invoice keeps its currency. VAT, CIS, limited company, partnership and landlord get no tax figure and are told why, on the front page, at the start and in the chat; Making Tax Digital answered honestly. Sorting fast no longer stops payments loading. Tests tax-rates-each-nation, tax-not-ready, old-payment-new-invoice, invoice-keeps-its-currency, invoice-says-who-and-how-to-pay, tax-not-for-you-yet, sorting-fast-keeps-loading.

[ ] accord.fewer_taps_many_names — OPEN 22 Dec (Jamie, QUEUE-52). AFTER THE ADS. Fewer questions when there are many names: one answer for all cash paid in, one for all buyers, group short shop names such as BP and O2, and save in one go. From USER-TEST.md, fix 5. 1 or 2 patches.

[ ] accord.payments_in_calendar — OPEN 22 Dec (Jamie, QUEUE-46), q190. AFTER THE TAX RETURN. Offer to show payment dates in the calendar. 1 patch.

[x] accord.suggest_missing_visits — NOT NEEDED 22 Dec (Jamie, QUEUE-51): q191 dropped by Jamie. Check your month covers it.

[x] accord.sign_in_code — DONE 16 Dec (q110, QUEUE-24). The sign-in email has a 6-digit code as well as the link, for the Home Screen app, where the link cannot sign in (Jamie). Few tries, one use, 15 minutes. A dead link says so. Test sign-in-code.

[ ] accord.calendar_job_transactions — IDEA 15 Dec (after launch): from a calendar appointment, add expenses or income linked to that job (materials, fuel, payment received). The appointment shows its linked transactions and a simple job total (income minus costs). Finance records keep a link back to the appointment (FinanceTransaction already has a jobId column). Encrypted like the rest. The chat can do it: add 30 pounds materials to Tuesday's job.

[ ] accord.hmrc_rules_one_file — IDEA 15 Dec (after launch): every HMRC figure Bosly uses (mileage, use of home, deadlines) in one file, each with its GOV.UK source and a lastChecked date; an invariant test fails if any lastChecked is older than 13 months. Today they are in lib/finance/mileage.ts, lib/finance/homeUse.ts, lib/finance/taxRates.ts and lib/finance/taxEstimate.ts.

[ ] gov.hmrc_rules_watch — IDEA 15 Dec (after launch): a Bosly Gov check, not a Claude scheduled task, that compares the HMRC rules file against GOV.UK on a schedule and flags any change in the Gov report. It never edits the figures itself. Depends on accord.hmrc_rules_one_file.

[ ] accord.mtd_submission — FINANCE B, size L. No HMRC code: no OAuth sign-in, no fraud-prevention headers, no quarterly or year-end submission, and no HMRC recognition. Until it exists, Bosly must not claim MTD compatibility. The honest offer is records and quarterly totals ready for an accountant or MTD software. UPDATE 29 Nov: HMRC paused new MTD IT production access for 2026/27 while it revises its access model; more info expected early 2027 (AccountingWEB, 6 Oct 2026). Needs: OAuth, fraud-prevention headers, quarterly updates AND final return, privacy policy and terms. DECISION FIRST: the server would see category totals at submission (zero-access tension). Revisit early 2027. Until then, never claim MTD compatibility. CLOSED OFF 30 Dec: Jamie, 30 Dec: finance.kinds_of_work comes before this, because HMRC wants separate records for each business.

[ ] accord.mtd_connection_research — OPEN 29 Dec (Jamie, QUEUE-60). Research only, by 1 February 2027: what it takes to connect Bosly to HMRC for Making Tax Digital for Income Tax. Nothing is built from it without Jamie's go. What it answers: whether HMRC is letting new software in and when, the steps to be recognised, what must be sent and how often, the fraud-prevention headers, what it costs, how it fits with encrypted Finance (the totals would have to leave the device), and what Bosly may honestly say until then. Feeds accord.mtd_submission.

[x] accord.terms_pension_claim — CHECK 28 Nov. The terms page lists pension contribution tracking and planning. Confirm it exists, or remove it. DONE 3 Dec (batch q1-q6, 7efe5c0..263e585).


[x] accord.founder_has_accord_in_app — DONE 28 Nov (61230a4). /me worked out hasAccord from the stored tier and the trial, without the founder rule, so the Finance pill told the founder to upgrade to Accord for transactions the server allowed. It now uses the effective tier. Evidence: the founder sees transactions.

[x] accord.look_calm_and_consistent — DONE 29 Nov (643c68f Look 3;463d317 Look 3;7d98df3 Look 2;db26dd9 Look 1;c841381 Look 1;). One PillShell for every pill (shrinks without losing drafts, remembered, lazy where it loaded on open); three surface levels with depth; one .bosly-input for every field and drop-down; one colour per pill (Active orange, Inbox emerald, Calendar violet, Contacts sky, Finance gold) and inside a pill only its own colour (--pill), another pill's only when pointing there, status colours for status; top stats in their pill colours. Jamie: looks better.

[x] accord.finance_clear_to_use — DONE 29 Nov (0e2f13f 6cd66ae 042a288 5c608e6 411aa92 963cabc ad9d765 b6bb91b fe34ff9 4e08811 37b8371). Audit ~/audit/FINANCE-UX.md, all 10 changes: VAT off unless a VAT number is saved; money owed never hidden by the month (Waiting to be paid, all months); plain names (Money in and out / Invoices / To invoice / Tax; Left over before tax, business only, same function as the Tax tab); plain category labels (HMRC names stored and in the CSV); one month control; bank import and download tucked away; invoice editor starts with the client; plain button words; Tax tab leads with Put aside about £X with payments-on-account and MTD-threshold caveats, one year box; expired trial opens on Invoices. Transaction rows stack on phones. Jamie: clear and calm.

[ ] accord.inbox_easy_to_scan — FOUND 29 Nov. Not clear which mailbox each email came to; the action row wraps (NEW / EMAIL); own email showed '(This message has no readable content.)'. PARKED after Finance. PROGRESS 10 Dec (q53): an email that cannot be opened now says why (plain words from the route, never the mail server text) with Try again, instead of no readable content; test inbox-says-why-not-open.

[x] accord.contacts_sorted — DONE 3 Dec (q19, Jamie unparked it). A to Z or Recent; test contacts-sorted. Was: FOUND 29 Nov. Contacts need sorting (name, recent). PARKED after Finance.

[ ] accord.look_parked — FOUND 29 Nov. From ~/audit/LOOK.md, not done: 12px text floor (154 texts under 13px), three radii, one border scale, tidy-up of one-off colours. PARKED.

[x] accord.email_routes_owner_scoped — DONE 29 Nov (fb983ba 7c4c1a4 fc43922). Audit ~/audit/INBOX-OWNER.md. Holes closed: inbox/delete let any signed-in user hide another user's mail; cron/sync-email was public and its reply listed users' email addresses. All email routes now scope by userId in the query, 404 for others' records. Sync cron sends the secret. Proved by tests/invariants/email-owner-scoped.ts; curl without secret 401; sync log errors:0.

[x] accord.public_routes_guarded — DONE 29 Nov (fb983ba 7c4c1a4 fc43922). Audit ~/audit/PUBLIC.md. Holes closed: uploaded SVG logos ran script as bosly.app (now sandboxed CSP + nosniff, extension from checked type); /api/debug public by prefix (blocked in production); smtp/deliver and cron/reminders failed open (now fail closed); health/smoke and analytics/summary leaked counts and business numbers; /api/health (medical records) and /api/calendar were on the public list by accident. Google sign-in now needs a verified email and refuses the founder. CRON_SECRET rotated (it was printed in chat). Proved by tests/invariants/public-routes-guarded.ts; reminders 401, smoke 200, outbox 200.

[x] accord.signin_open_redirect — DONE 29 Nov (38f1a0b). lib/safeNext.ts on every next/redirect read, server and browser (refuses //x, /\x, encoded tricks, schemes, control characters). Also closed: email-link login and verify-email built redirects from the Host header. Proved by tests/invariants/safe-next.ts; Jamie signed in with next=//example.com in a private window and landed on the workspace.

[x] accord.passkey_code_deleted — DONE 29 Nov (27bfbe1 ad57ed4). Passkey code removed; /api/auth/passkey answers 410 to every method; Face ID buttons gone. Columns kept (drop later). Test passkey-removed.

[x] accord.small_audit_findings — DONE 3 Dec. google callback (760c812), reminders per owner (49b5eba), messages/* gone (ebbc31b), calendar scoped (q5), WhatsApp webhook removed (q18), cron log newline (curl -w in the new crontab). Was: FOUND 29 Nov. google/callback passes proto as setSession's email argument; cron/reminders uses automationSettings.findFirst() for every user; calendar update/delete fetch by id then check owner (scope in the query); messages/send, preview and undo use prisma.message but schema.prisma has no Message model; WhatsApp webhook POST has no Meta signature check; cron logs have no newline between runs. PROGRESS 3 Dec (0266579): calendar edit/delete look up by id and owner together.

[x] accord.works_on_phone_and_desktop — DONE 29 Nov (17c8c88 841f14b bbc80b3 1724782 ea45a69 9c67a32 a491b22 5e15991). Audit ~/audit/MOBILE.md. Fixed every BREAKS: pinch-zoom allowed; safe areas (notch, home bar) for page, Ask Bosly, prompt, chat, banner; settings fields 16px; Inbox bar and Finance tabs wrap; invoice rows stack (Delete set apart) and line items two rows, PDF unchanged; inputs and grids shrink; briefing and Send invoice scroll, Send stays above the keyboard (visualViewport). Desktop: one centred column, settings centred, calendar capped, small day dot. Chat button dark, no glow. Also: unsafe email-HTML branch removed; EmailPreviewModal and three dead routes deleted. Jamie checked on his phone and desktop.

[x] accord.home_screen_app_refreshes — DONE 29 Nov (6b5a86f). Audit ~/audit/PWA.md. Causes: /sw.js was sent as cacheable for a year and Cloudflare served an old copy (HIT); cache names never changed; the worker took over mid-session; old pages asked for deleted chunks. Fix: /sw.js is a route with the build id, no-store; old caches deleted on activate; update check on every open; banner refresh swaps once. Cloudflare purge of /sw.js done; now cf-cache-status BYPASS. Proved by tests/invariants/pwa-service-worker.ts; Jamie redeployed, reopened the home-screen app without swiping, saw the banner, refreshed once.

[ ] accord.mobile_polish_parked — FOUND 29 Nov. From ~/audit/MOBILE.md, not done: tap sizes for transaction Edit/Delete, Contacts links, notification buttons, chat Close; tooltips that hold needed info (Mark sent, Mark unpaid) as visible text; one manifest with a dark theme_color; break-words on the email body; the Import CSV help paragraph; a small gap under the update banner. PARKED.


[x] accord.sessions_expire_on_server — DONE 29 Nov (27bfbe1 ad57ed4). Audit ~/audit/SESSIONS.md: sessions never expired server-side, sign-out only cleared the cookie, a password change left other sessions alive, Google stored 'https' as the email. Now: UserSession row per sign-in, token v3 with sid, 30-day fixed lifetime, sign-out revokes, password change ends other sessions, reset ends all, SameSite=Lax, constant-time signature check, API 401 JSON. Migration 20261129120000_user_sessions applied. Test session-rules. Jamie signed in and out on founder and test accounts.

[x] ops.backup_fails_loudly — DONE 29 Nov (aa636d3). backup_full.sh: set -uo pipefail; pg_dump and gzip exit codes checked; gzip -t on the dump; tar errors (other than files changed while reading) stop the backup; nothing old is deleted on failure. Real run: exit 0. Also: bosly_accord granted SELECT on UserSession and default SELECT on future tables, so pg_dump (runs as bosly_accord) covers new tables.

[ ] ops.offsite_backup — FOUND 29 Nov. Every backup is on the same server; a dead disk loses everything. THE BUILD: a free off-site copy, encrypted before it leaves (the backup holds .env.production with BOSLY_SERVER_KEY next to the DB with wrapped keys: together they would undo Option 1). The encryption key must not travel with the backup. THE CHECK: restore one backup from off-site onto a scratch database. DECIDED 17 Dec (Jamie): first an external USB drive on the server, ops.backup_usb_drive. Off the site: ops.offsite_backup_b2.

[x] ops.reboot_and_updates — DONE 29 Nov. apt upgrade (29 packages incl. kernel 6.8.0-151), reboot 16:43; pm2 (enabled) restored bosly, bosly-gov, bosly-keep, cloudflared; sphere and voice stayed stopped; local health 200, bosly.app 200; no reboot required. Fresh verified backup taken first.

[ ] ops.esm_and_release_upgrade — FOUND 29 Nov. 26 security updates need Ubuntu Pro (ESM Apps): check whether its free tier covers this server's business use. Ubuntu 26.04.1 LTS available: plan the release upgrade for a quiet day after a fresh backup, not now.


[ ] ops.revoke_old_oauth_secrets — FOUND 29 Nov. Old Google, Microsoft and Facebook OAuth client secrets were in the .data history (not the current ones). In each provider's console, delete any client secret that is not the one in .env.production. Jamie does this by hand.

[ ] ops.github_cached_refs — FOUND 29 Nov. LOW. If the deleted copilot/* branches had pull requests, GitHub keeps their commits under the PR. Ask GitHub support to purge before ever sharing the repo. A 96 MB .next.backup cache file is also in old history (size only).

[x] accord.ai_honesty_line_and_privacy_page — DONE 29 Nov. Audit ~/audit/AI-DATA.md. Honesty line under Ask Bosly; footnote says the model saw the question with names and numbers taken out, though some can be missed. Chat logs store only the kind of question (test chat-log-has-no-words); 116 old ActivityLog rows (4 accounts, 1 Oct to 27 Nov) scrubbed of words, rows kept; old ChatMemory summaries checked. Privacy page Section 4 'The assistant and Anthropic' says exactly what is sent, kept and not trained on, including client names in rewrites and the unanswered pile with account ID. No zero-access claim added.

[x] accord.claims_match_encryption_reality — FOUND 29 Nov, BEFORE ADVERTISING, DECISION. AI-DATA.md: by default Bosly keeps a locked copy of each user's key (Option 1), and finance amounts, receipts, the Active feed and inbox content are not encrypted. Bosly is described as a 'zero-access encrypted workspace'. Before advertising, either finish zero-access as a choice (Option 1 Part B) and encrypt those fields, or reword every claim (site, FAQ, terms, privacy, emails, this project's description) to what is true today. Jamie decides. DECIDED 30 Nov by Jamie: reword every claim to what is true today; do not claim zero-access. DONE 30 Nov: claims-1 6c4bc94, claims-2 17c1494; test claims-honest; Jamie approved live wording. Duress is live in-app but kept off public pages until tested. Still to do by Jamie: remove zero-access from the claude.ai project description.

[x] accord.mask_names_in_rewrite — DONE 11 Dec (q69; Jamie, QUEUE-12): a change to an invoice email goes to the model with the client name, business name, email addresses, sums of money, dates and numbers as placeholders (PERSON_1, AMOUNT_1, DATE_1), masked and put back in the browser; Privacy section 4 and the FAQ say so; test invoice-rewrite-masked. Was: FOUND 29 Nov, DEFERRED by Jamie. The email rewrite sends the decrypted client name and business name to Anthropic. Fix: placeholders before sending, restored in the browser. Disclosed on the privacy page meanwhile.

[x] accord.unknown_intents_without_user_id — DONE 3 Dec (q16 + q16-gov, Jamie said yes). Shape only, in the pile and the jsonl; privacy updated; test unanswered-has-no-account, check gov.unanswered_has_no_user. Old pile items still carry userId tags (data, not changed). Was: FOUND 29 Nov, DEFERRED by Jamie. Unanswered question shapes go to the founder pile tagged with the customer's id; the founder copilot may send them to Anthropic. Fix: drop the id. Disclosed on the privacy page meanwhile.

[x] accord.ai_small_findings — DONE 3 Dec. Retired fallback model and unused OpenAI files (q3); Gov answer_cache removed (q25). Was: FOUND 29 Nov. askModel falls back to retired claude-3-5-sonnet-20241022 if CLAUDE_MODEL is unset (it is set in production; make the fallback current or fail loudly); Gov answer_cache calls /api/executive/cache which does not exist; lib/openai.ts and lib/analyzeTask.ts unused. PROGRESS 3 Dec (9bcd44d): no fallback to a retired model; unused OpenAI files removed.

[x] accord.invoice_fixes_30nov — DONE 30 Nov. Found while sending November invoices. Client name shown instead of "[encrypted]" (placeholder from contacts API no longer passed on); contact picker in the editor; honest send errors (never a false "sent"); editable To box, corrected address saved after a good send; every line gets its own id (missing ids made one edit change all lines and delete remove all); each calendar line keeps its own appointment date; success says "Handed to your email provider for <masked>". Live check passed. November invoices sent. Commits: 5c2c4fc fix(invoices): unique line ids, per-line calendar dates, honest send wording; 8618c25 Invoices: To box editable in Send with contact picker; corrected address saved after a good send; a6137a7 Invoices: never show Sent when it failed; plain masked errors; status only after delivery; dce4856 Invoices: contact route scoped to the user in the query (test accepts the stronger form); b06214d Invoices: pick a saved contact in the editor; [encrypted] drafts fill from their contact; 0ad6f90 Fix: Create invoice from To invoice used the encrypted placeholder name and empty email; now passes the decrypted contact; refuses to save '[encrypted]'
[x] accord.invoice_save_renumbers — saving an edited draft gives it a new number. Fix next on invoices. DONE 1 Dec: number assigned once at creation; next number continues INV-NNN (old odd numbers ignored, no 200-invoice window); edits keep the issue date; all invoice dates shown as UK dates. Jamie checked live. Commits: 1f2a4d6 invoices: dates shown as UK dates everywhere;28fead8 invoices: next number continues INV-NNN; edits keep the issue date; no 200-invoice window;ccfd5f6 invoices: number assigned once at creation; edits never change it;
[x] accord.no_encrypted_placeholder_elsewhere — check Contacts → Invoice and Calendar → Create invoice never pass the "[encrypted]" placeholder as data. DONE 1 Dec (placeholder-sweep): every path passes the real value or nothing; browser backstop in encryptForServer; 11 server routes refuse it; test no-placeholder-as-data.
[x] accord.invoice_copy_to_sent — DONE 3 Dec. Every send files a Sent copy (ad4e39c); the copy now carries the PDF (q26, 07b394e, Jamie); test sent-copy-has-attachment. Was: sent invoices do not appear in the IONOS Sent folder. Options: Bcc the sender, or save a copy to Sent over IMAP. Decide later.

[x] accord.pin_accounts_check — FOUND 30 Nov (claims-1 audit). Older accounts keep a key backup locked by a 6-digit PIN; a million PINs can be tried quickly. Find which accounts have one; if only founder and test accounts, move them to the current method and remove the PIN path. PROGRESS 30 Nov: 2 accounts (founder + test), both with the raw key in publicKey and inside the backup. pin-fix-1 04feead blocks new raw keys (test no-raw-key-on-server); live sign-in checked. Still to do: clean data on both accounts; founder method decision (suggested wrapped like everyone); reset test account; old backups hold both raw keys (founder new key after first paying user). Founder has 24 words plus an offline key copy. DONE 30 Nov: founder wrapped (pin-fix-2 ffcf51f), test account deleted, verified backup taken, pin-cleanup.sql committed: raw keys 0, PIN backups 0. Founder opens data without PIN in a private window. Server key and founder key copied off the box to Jamie's Mac.
[ ] [GATED] accord.inbox_encryption_on — FOUND 30 Nov (claims-1 audit). Inbox messages are stored as plain text: the encryption code exists but the key-loading part is never switched on. Switch it on or remove it. Site wording already says inbox is not encrypted. PARKED 10 Dec (Jamie, Q13): do NOT remove the encryption code; a post-launch project. The site keeps saying the Inbox is not encrypted.
[x] accord.encrypt_page_new_key_trap — FOUND 30 Nov (pin-fix-1). Any signed-in user can open /settings/encrypt and make a new key; their existing data will not open with it. Data-loss trap for customers. Fix before advertising. DONE 30 Nov (df1674b, gov 2b5e10b): setup only runs when the server confirms the account has no key; phrase registered with the server before saving; Settings never says Ready to start on a failed check; dead /signup/keys link removed; test encrypt-never-replaces-a-key; gov rule 4 now checks the real risk. Live check passed.
[x] accord.recover_phrase_check — DONE 10 Dec (q36 checksum, q51 the account). The recover page signs in, asks /api/auth/phrase-check, and saves only on a match with the locked copy (wrapped phrase, else the raw key on record); a mismatch or a check that cannot run says so in plain words and saves nothing; test phrase-matches-account. Was: FOUND 30 Nov (encrypt-trap). The recover page saves any 24 valid words without checking them against the account, and the checksum is never checked, so one wrong word gives a different key (data will not open; not lost). Own job, careful not to refuse a right phrase. PROGRESS 9 Dec (q36): the checksum is checked up front with a plain message (it was only checked inside deriveAESFromPhrase, as a vague error); test phrase-checksum-checked. LEFT: checking the phrase against the account. DECIDED 10 Dec (Jamie, Q12): yes, as its own job. The server compares the phrase with the locked copy for default accounts and refuses with plain words.
[x] accord.pill_palette_richer — DONE 30 Nov. Jamie's palette: Active cream #EBDAAE, Inbox dark emerald #0A4434, Calendar purple #5B3A9E, Contacts navy #1F3A6E, Finance gold #B08D3F. Full header bands tried and rejected as cheap; final look is dark cards with coloured borders, lighter shade of each hue for text, stat tiles matched. Test pill-palette. Jamie checked live. Commits: d5f751f look: back to dark cards with coloured borders; stat tiles match the palette;430247d look: richer pill palette as header bands; readable text shades; palette test;
[x] accord.delete_route_refuses_token — FOUND 30 Nov (pin-fix-2). /api/user/delete accepts the founder service token, so that token can delete the founder account. Make it session-only, like vault-key and key-backup. DONE 1 Dec (6080b89): delete, export, password, email-connection removal and revoke-managed refuse any Authorization header; test delete-routes-session-only.
[x] accord.remove_pin_path — FOUND 30 Nov. No account uses the PIN backup now (0 rows). Remove the PIN unlock and PIN-backup code so no account can depend on it again. Test: no route or page offers a PIN. DONE 30 Nov (1b13085, gov vault rules updated): PIN unlock, PIN backup and key-backup route removed; test no-pin-path; live sign-in checked.
[x] accord.executive_route_allowlist — DONE 9 Dec (q31). The founder token is a session only for GET on /api/calendar/list, /api/invoices and /api/account/mode (lib/executiveRoutes.ts), in getSession and middleware; test executive-routes-allowlist. A new butler route must be added to that list. Was: FOUND 1 Dec (delete-token). Every route accepts the founder service token. Make the Executive use an allow-list of routes; item deletes (inbox, calendar, invoice, contact, card), grant-managed and reinvite-managed still accept it.
[x] accord.email_connect_session_check — DONE 2 Dec (40b28ea). Route and component deleted; test email-connect-guarded. Was: FOUND 1 Dec. /api/email/connect has no session check; only runs if BOSLY_ENABLE_EMAIL_CONNECT=1. Add the check or delete the route.
[x] accord.invoice_email_escape_name — FOUND 1 Dec. The invoice email puts the client name into HTML unescaped. Escape it. DONE 1 Dec (email-escape): shared escapeHtml/textToHtml/safeUrl; every outgoing template escapes user values; javascript: logo bug closed; test emails-escape-user-text.
[x] accord.contacts_upload_route_missing — FOUND 1 Dec. The Contacts page calls /api/contacts/upload, which does not exist. Import is broken for new customers. DONE 1 Dec (contacts-import): CSV parsed and encrypted in the browser, saved via the existing create route; Google/Outlook columns; 1 MB / 500 rows; bad rows and duplicate emails reported; test contacts-import-client-side.
[x] accord.active_mark_done_invoice_dead — FOUND 1 Dec. Active 'Mark done and invoice' saves a draft nothing reads. DONE 1 Dec: opens the invoice pre-filled; card marked done only after the invoice saves; invoice offered only on jobs, personal reminders get plain Mark done. Jamie tested live. 3ce97b8 active: done only after the invoice saves; invoice only offered on jobs;cd83b1f active: mark done and invoice opens the invoice; event edit saves and reports errors;
[x] accord.active_event_edit_400 — FOUND 1 Dec. Active event edit always fails with 400 and the page ignores the error. DONE 1 Dec: event edit saves; failed saves show a plain error. Jamie tested live. 3ce97b8 active: done only after the invoice saves; invoice only offered on jobs;cd83b1f active: mark done and invoice opens the invoice; event edit saves and reports errors;
[x] accord.chat_rewrite_updates_html — FOUND 1 Dec (email-escape). When the chat rewrites a draft email, only the plain text changes; the HTML (what most clients show) keeps the old wording. Rebuild the HTML from the rewritten text. DONE 1 Dec (rewrite-html): rewritten drafts rebuild HTML from the new text; test email-html-matches-text. Live check needs a customer account (founder gets FounderChat): do it in the stranger run.
[x] accord.sent_copy_headers — FOUND 1 Dec. The copy filed in the user's Sent folder has raw From, To and Subject headers. Sanitise them (no line breaks). DONE 1 Dec (5d6c9fb email: one header helper for all outgoing mail; no header injection): shared header helper for all 14 sends; CR/LF stripped, RFC 2047 encoding, addresses checked; consulting form refuses bad Reply-To; test email-headers-safe.
[x] accord.apple_contacts_help_text — FOUND 1 Dec. Help says export CSV from Apple Contacts; Apple exports vCard. Fix wording (or add vCard import later). DONE 1 Dec (efdb17b contacts: add and delete show plain errors; import help text is accurate): help names Google, Outlook or a spreadsheet; says Apple exports vCard, not read yet.
[x] accord.contacts_add_delete_silent_fail — FOUND 1 Dec. Add contact and Delete show nothing when the server refuses. DONE 1 Dec (efdb17b contacts: add and delete show plain errors; import help text is accurate): plain errors on refusal, nothing changes unless the save worked; test contacts-errors-shown.
[x] ops.rate_limit_per_ip_in_memory — DONE 10 Dec (q49). lib/requestLimit.ts: the address is CF-Connecting-IP (Cloudflare tunnel; X-Forwarded-For only when that is missing), 120 a minute per address on public paths and for requests with no valid session, 200 a minute per signed-in account; sign-in, password reset and analytics use the same address; test request-limit-keys. Counts are still in one process memory (one pm2 process). Was: FOUND 1 Dec. 200/min limit is per IP and per process memory; an office shares it. DECIDED 10 Dec (Jamie, Q3): 120 a minute per IP on public paths, 200 a minute per signed-in account. Not built yet (middleware).
[x] gov.route_integrity_dynamic_gap — DONE (q14-route-integrity-gap). A typed segment no longer matches [id], and the path after a template value is checked; self-checks in the test. Was: FOUND 1 Dec. Route-integrity test misses a dead call when a dynamic route sits beside it.
[ ] accord.stranger_run — before 27 Dec, once fixes settle: fresh customer account in a private window; sign up, add contact + invoice, sign in on phone; Forgot password (0d84020, not yet live-tested); chat rewrite of an invoice email sent to self (rewrite-html, needs a customer account); then the real £25 Stripe run and refund. PROGRESS 11 Dec (fresh-customer test, QUEUE-12): deleting a locked account worked. Create invoice failed only with a logo (body-locked error); q66 uploads the logo and keeps its link, and the invoice routes read the body once with a 1MB limit (test invoice-logo-is-a-link). The chat wrote [name], lost the draft and took name is Dave as the user: q67 refuses any email with a gap and drops the hard-coded name (chat-never-sends-a-gap); q68 masks names, sums, dates and numbers in the browser as PERSON_1, AMOUNT_1, DATE_1 and NUM_1, sends the last six messages, keeps an email the model writes as a draft, and sends it to the contact address or asks for one, through chat/fulfil with the same cap and delay (chat-masks-and-restores; Jamie, Q4: free-form chat emails yes). LEFT: run it again on a phone. PROGRESS 11 Dec (Jamie live test of q66-q69, QUEUE-13): the logo is on the invoice PDF too, from its link or an old embedded one (q70b, invoice-pdf-has-logo; q70 broke send and was reverted), and routes that take a large body (invoice create, edit, batch and send, the chat send, logo, statement, transaction and calendar imports) skip the middleware, which broke them by copying the body, and check the session and the per-account limit themselves (q70b, large-bodies-skip-middleware), and get the middleware security and no-cache headers from next.config.mjs (q70b, headers-outside-middleware); logo uploads take PNG, JPEG or WebP only, checked by their bytes (q72, logo-upload-refuses-svg); saving one part of Settings no longer wipes the others, which a logo upload did to the business details (q73, settings-save-merges). PROGRESS 11 Dec (Jamie tests after q70b, QUEUE-14): chat drafts never carry a model sign-off; the sender is filled from the account name or my name is X, and a gap left names its line and offers remove (q74, chat-draft-no-sign-off); the invoice email logo is under the signature, not above Dear (q75, invoice-email-logo-under-signature); AI questions are 30 in the trial and 300 a month paid, and the capped answer says how many are left and when they reset (q76, ai-question-caps); an invoice with no business name never says My Business (q77, invoice-no-my-business). PROGRESS 11 Dec (Jamie, QUEUE-15): the chat looks at the Inbox for one person, read only: has Dave replied is answered in the browser from the Inbox list with no model; summarise it or reply to it fetches the email from the Inbox route, cuts it to its own words and masks it in the browser before the model sees it, and a reply becomes a chat draft (q78, chat-reads-inbox). q79 chat tools (11 Dec): the model picks one tool from lib/chat/chatTools.ts; the browser asks before any change; a draft takes only messages about it. q80 invoice_chase: chase Dave finds Dave's unpaid invoice in the browser, asks first; email-invoice keyword workflow removed. q81 invoice_mark_paid: marks a named client's invoice paid on a date said in words, via lib/actions/invoicePaid.ts shared with the Finance pill. q82 calendar_add: the chat adds an appointment after asking, via lib/actions/calendar.ts shared with the Calendar pill; requests to act skip the keyword reads. q83 calendar_move: the chat finds an appointment by its clues and moves it after asking, via updateEvent shared with the Calendar pill (accord.butler_moves_appointments, chat half). q84 calendar_cancel: the chat deletes one appointment after asking (Delete, not cancel), via removeEvent shared with the Calendar pill. q85 invoice_create: the chat creates a draft invoice after asking, built like the editor (lib/invoices/newInvoice.ts); editor not yet switched to it. q86 contacts: contact_lookup answered in the browser from a template; contact_add after asking via addContact shared with the Contacts pill. q87 transaction_add: the chat logs an expense or income after asking, via addTransaction shared with the Finance pill; category mapped as the pill maps it. q88 threading: Inbox and chat replies carry In-Reply-To and References (checked in mailHeaders); email_write and inbox_ask tools. q89: send sends the open draft only when the message is about it (isDraftSend); send the invoice to Dave instead starts the Dave chase. q90 butler (12 Dec): no Shall I step; the chat does a request at once and says it, with Undo through the pill routes; an invoice to a client is shown in full and goes only on Send; have you added it is answered from what happened; replay test chat-butler-replay; contact names after add or save masked (was q92); the complaints line has its own retention rule. q91 complaints: privacy page section 12, Complaints about your data (email, acknowledged within 30 days, outcome given, the ICO).
[x] accord.invoice_number_unique_errors — FOUND 1 Dec in pm2 log: 3x Unique constraint failed on (userId, invoiceNumber). Find when they happened (before or after the 1 Dec number fixes) and whether any invoice save failed for a user. DONE 2 Dec (3542b01 invoices: per-user lock and retry on number clash; plain error; calendar double-click guard): per-user advisory lock + whole-transaction retry (5) in create and aggregate; plain error; Calendar busy from first press; take: 200 actually removed. Jamie tested double-click, two tabs and normal numbering live.
[x] accord.badge_count_all_users — FOUND 2 Dec. The pushed badge count counts every user's conversations, not just the user's own. Scope it to the user. DONE 2 Dec (49b6e52 conversations: badge count per user; archived social reply code removed): badge count per user; test conversations-scoped.
[x] accord.social_reply_legacy_tokens — FOUND 2 Dec. WhatsApp/Facebook/Instagram replies use Bosly's own tokens for any user's conversation. Social is archived: remove the code. DONE 2 Dec (49b6e52 conversations: badge count per user; archived social reply code removed): archived social reply code removed.
[x] accord.billing_access_from_status — DONE 2 Dec (4d5e474, gov 165607f, migration 20261202180000_billing_access): access from subscription status in one place (accessFrom); payment failed starts 7-day grace, invoice.paid clears it; refund and dispute lock; out-of-order events ignored; no second subscription; portal fallback bosly.app. Stripe: 7 events enabled, failed-payment retries end in cancel.
[x] accord.billing_gate_routes — billing-2: paid check on every ungated route and the mail sync; lock screen (Pay, Export, Settings, Delete only); terms and FAQ match. DONE 2 Dec (76e3c57 billing: unpaid users locked except Pay, Export, Settings, Delete; jobs skip them; one wording file): 49 handlers in 39 files gated; outbox holds locked users' mail (sends if paid within a day), IMAP sync and reminders skip them; one lock screen; terms s7 and FAQ from lib/billing/lockWording.ts; gov checks all 78 signed-in routes. Founder checked live. Locked-user view to test in the stranger run.
[x] ops.imap_worker_logs_addresses — FOUND 2 Dec. imap-worker.ts logs mailbox addresses on every sync ('Processing account:'). Mask them. DONE 2 Dec (91aa1e8 logs: mask mailbox addresses in IMAP sync and cron logs): 8 places masked (maskEmail, new maskEmailsIn for error text); test logs-mask-addresses.

[ ] accord.butler_moves_appointments — FOUND 3 Dec (founder feedback). The butler can only read the calendar, so it cannot move an appointment to another day and keep its time. Today the only route is delete and recreate. read_accord is read-only; a move needs an Accord action that edits the date and keeps the time. Friction item thing-1796295817424-440b. Related: thing-1796295715793-f2bb (cannot move an event in Accord).

[x] accord.chat_jump_to_latest — DONE (q13-chat-jump-to-latest). The chat opens at the latest message; a ↓ Latest button when scrolled up. Cause: ChatShell scrolled only when messages changed, not on open. Test chat-jump-to-latest. Was: FOUND 3 Dec (founder feedback). Reopening the chat means scrolling a long way to reach the last message. Wanted: a small arrow tab that jumps straight to the latest entry. UI change in the chat drawer; the file is not yet located. Friction item thing-1796295817433-38bf.

[ ] gov.orientation_findable_remote — FOUND 3 Dec. The founder wants the orientation (where things are and what is in them: the plan, the pile, the memory, the transcript, the checks, the repos) easy to find without being at the computer. Step: write one short orientation file in bosly-gov that lists each store, what it holds, and how to ask for it from the app or the phone, so the butler can read it first in any session.

[x] gov.orientation_order — DONE 21 Dec (Jamie, QUEUE-42), q168. bosly (bin/bosly runs lib/orientation.py) prints, most important first: CUSTOMERS, USAGE, NEEDS YOU, NEXT, MARKETING, then one line for the checks, recent commits and locations. NEEDS YOU: failed and not-run checks with their severity (never the passing ones), new consultancy enquiries, emails Bosly gave up sending, Waiting Well only when something is stale or broken, and what Gov's AI tried. Left out: the full check list, Unanswered questions, the TODO top ten, Recent memory. Check gov.orientation_report.

[x] gov.orientation_customers — DONE 21 Dec (Jamie, QUEUE-42), q169. CUSTOMERS from Accord's database, read only (psql, read-only session, address not on the command line): sign-ups (all, 7 days), in trial with days left, subscribed in trial, paying and about how much a month (× £25), card-failed grace, paused, cancelled, trial ended, trial to paid. Accord's own billing rule, copied and held to Accord's by running both on 1,260 cases. Left out: the founder and the test accounts in ~/.config/bosly-gov/test-accounts.txt (Jamie's list, compared as md5 inside the database; never printed). Check gov.orientation_customers, on a throwaway copy of Accord's database made from Accord's schema.

[x] gov.orientation_usage — DONE 21 Dec (Jamie, QUEUE-42), q170. USAGE, last 7 days: active users (signed in, or made an invoice, a transaction, an appointment or a chat question), invoices made, receipts added, appointments added in Bosly (a repeating series once; iCloud, imported and deleted left out), chat questions and how many Bosly could not answer (usage-limit stops said apart). Counts only; nothing encrypted is read. Check gov.orientation_usage.

[x] accord.chat_counted — NOT NEEDED 21 Dec (Jamie, QUEUE-42): Accord already records each chat question with its account and whether it was answered (ActivityLog chat_interaction, lib/chat/helpers.ts logInteraction), so no Accord change was made. The anonymous chat_* events stay anonymous, as the privacy page says.

[x] gov.orientation_chat — DONE 21 Dec (Jamie, QUEUE-42), in q170: chat questions and could-not-answer come from ActivityLog, the founder and test accounts left out.

[x] gov.orientation_marketing — DECIDED 21 Dec (Jamie, QUEUE-42): no Buffer on the server for now. MARKETING says to look in Buffer itself. Reopen if a read-only way to count scheduled posts is wanted.
[ ] ops.dependency_audit — 9 Dec: 15 unused packages removed (all 4 criticals, next-auth gone), pnpm lockfile deleted. Next: step 2 upgrades (mailparser, imapflow, nodemailer, next 15.5.29, qs; sharp off). See ~/audit/DEPS.md. PROGRESS 9 Dec evening: mailparser 3.15.2, imapflow 2.12.2, nodemailer 10.6.3, next 15.5.29, qs updated, sharp out and image optimizer off (5c1c197); email send and receive tested live.
[x] accord.inbox_reply_address — DONE 10 Dec: replies failed since the 1 Dec header helper because To was 'Name <addr>'; now parsed to a plain address (Reply-To first); outbox logs real codes; opening an email checks the mail server certificate. Jamie tested a reply live. 5e709f3 security: opening an email checks the mail server certificate;420a9a7 inbox: reply To parsed to a plain address; outbox logs the real error;
[x] ops.keep_local_and_signin — DONE 20 Dec (Jamie, QUEUE-40), q165 and q166. Keep listens on 127.0.0.1 only and is off the tunnel (earlier), and now shows nothing until you sign in with your password and a 6-digit code from an authenticator app (set up by scripts/signin-setup.ts, which writes .env itself). Sessions end after 30 minutes unused or 8 hours; 5 wrong tries in 15 minutes stop tries for 15 minutes; a code is used once; signing out ends the session on the server. Tests verify-signin.ts, verify-signin-hardening.ts.
      FIX 21 Dec (Jamie, QUEUE-41), q167: keep.invariants failed after Jamie's first real sign-in: verify-signin-hardening wanted Keep's own .keep-state absent. It now checks the tests leave it exactly as it was. Not the shell's DATABASE_URL: run-tests.sh gives every test its own throwaway database.
      DECIDED 21 Dec (Jamie, QUEUE-41): Keep is reached only through the SSH tunnel (ssh -N -L 8101:127.0.0.1:3101 bosly_accord@192.168.1.150, then http://localhost:8101). keep.bosly.app (Access app, DNS record, any tunnel rule) to be removed: ~/audit/REMOVE-KEEP-BOSLY-APP.md.

[x] keep.start_2_jan — CLOSED 21 Dec (Jamie, QUEUE-41): its job is done or tracked item by item. The 9 must-do patches are in (batch 40); next is keep.ibkr_setup_by_jamie, then the 4 IBKR patches; the stage 2 items keep their own gates. Was: STARTED 18 Dec (Jamie): stage 1 bug fixes only, early: q142 to q146 (QUEUE-37). No broker code and no read-only connection yet. The rest of stage 1, and stage 2, not before the 9 must-do patches done and tested (batch 40): then take [GATED] off the Keep items below and start at the top. DECIDED 17 Dec (Jamie): read, then advise. Keep gets a read-only broker key and Jamie places every order in the broker's own app. Keep is an ADHD-friendly ethical investing guide that teaches and explains: plain English, one thing at a time, the why behind every suggestion, never pushy. Education and guidance, not personal advice, so a version for others stays possible. Long term: sell it, and pensions. The audit is ~/audit/KEEP-AUDIT.md. About 17 patches, smallest first.
      CHANGE 20 Dec (Jamie, QUEUE-40): no 2 Jan date. The IBKR read-only connection starts when the 9 must-do patches are done and tested (batch 40: q158 to q166, all in), then Jamie sets IBKR up (keep.ibkr_setup_by_jamie, IBKR-READONLY-STEPS.md), then the 4 connection patches.
      PROGRESS 20 Dec (Jamie, QUEUE-39): batch 39 early too: practice mode (q149, q150, q154), others cannot read (q151), the guidelines said (q152), funds and price sells (q153), the same trade within a minute (q155), the integrity check (q156). CHANGE OF PLAN 20 Dec (Jamie): the broker is Interactive Brokers, read only; prepare only, no connection code or keys until Jamie says go. See keep.ibkr_* and ~/audit/IBKR-READONLY-STEPS.md.

[x] keep.sell_button_loses_cash — DONE 18 Dec (Jamie, QUEUE-37), q142. "Sell if you choose" saves a sell: bought 50 at £10 with £1,000, pressed it, £1,000 back. Test verify-sell-if-you-choose.ts.

[x] keep.old_packages — DONE 20 Dec (Jamie, QUEUE-40), q159. Next.js and the other packages updated within their versions (Next 15, Prisma 6); npm audit: 0 known problems. Tests, typecheck and build pass.

[x] keep.tests_off_the_real_database — DONE 18 Dec (Jamie, QUEUE-38), q147. Every Keep test that uses a database makes its own empty one in a temporary folder and deletes it; run-tests.sh replaces the real address with one that cannot be opened, so a test that forgets fails instead. Proved with a stand-in real database: the old tests wrote to it, the new ones leave it byte for byte the same. Test verify-tests-use-a-throwaway.ts. Note: verify-fk-integrity now has no real rows to check.

[x] keep.refuse_other_websites — DONE 20 Dec (Jamie, QUEUE-39), q144 and q151. Another website, or another name pointed at Keep, can neither change anything nor read your balances: every request under a name other than this computer's own is refused (pages too), data asked for from another site or another port (Gov) is refused, Keep cannot be framed, and data is not cached. Links to Keep pages still open. Tests verify-same-site.ts, verify-others-cant-read.ts.

[~] [GATED] keep.trades_are_checked — PART DONE 18 Dec (Jamie, QUEUE-37), q143: buy or sell only, real positive numbers, enough cash, enough shares, and a buy of an excluded company is refused (selling one is allowed). Test verify-trade-checks.ts. STILL OPEN: warnings under £300, over 20% or over 20 positions, and a real trade from the broker always recorded. Stage 1 (read). AFTER LAUNCH. GATED ON: the 9 must-do patches done and tested (batch 40), then Jamie's go.
      PROGRESS 20 Dec (Jamie, QUEUE-39) (q152): a trade under £300, one that leaves a company at 20% or more, or a 21st company, is saved with a plain warning on Signals and the Journal; the Deploy plan has no buy under £300. STILL OPEN: a real trade from the broker always recorded (keep.ibkr_trade_import).

[x] keep.trade_and_cash_together — DONE 18 Dec (Jamie, QUEUE-38), q148. Trade, cash and snapshot are saved in one transaction, all or none; trades and cash changes run one at a time, so requests at the same moment cannot all pass the cash check; dividends and interest are added, fees and withdrawals taken, unknown cash types refused; one cash rule everywhere (lib/ledger.ts). Proved on real servers: 10 buys at once with £1,000, batch 37 saved 8 (cash −£1,430), batch 38 saved 3. Test verify-trade-cash-together.ts.

[x] keep.practice_mode — DONE 20 Dec (Jamie, QUEUE-39), q149. Practice on a separate database (practice.db or practice-NAME.db, never dev.db; the name decides, and PRACTICE shows on every page and in the title). npm run practice:replay replays the last year of real prices and dividends for your holdings and some alternatives (Yahoo, frankfurter rates) as if you pressed every suggestion; npm run practice:simulate runs made-up years with a crash, a company going to £0, an exclusion part way, missing prices, duplicate and oversized trades. Keep's own routes and engine are checked against an independent calculation every day. npm run practice:view opens it on 127.0.0.1:3111. Test verify-practice-mode.ts.

[x] keep.practice_findings — DONE 20 Dec (Jamie, QUEUE-39), q150 and q154. Practice found: a price of £0 showed as no price and made a buy suggestion of infinite shares that broke every buy after it; selling all of a company bought in fractions left a speck, so Keep still said you held it; and reviews counted Keep's own top-up suggestions, so a 5% holding was reviewed as 36% and a 50% fall read as less. All fixed; 6 simulated years and a real-price replay with no mismatches. Tests verify-practice-simulation.ts, verify-reviews-what-you-hold.ts. NOT FIXED, Jamie to decide: with nothing held in pounds and no pound company under £100 a share, the 10% pounds rule holds back every buy, so Keep suggests nothing.

[x] keep.integrity_check — DONE 20 Dec (Jamie, QUEUE-39), q156. npx tsx scripts/integrity-check.ts checks a copy of dev.db (deleted after; the real file checked unchanged): orphan trades, impossible numbers, oversells, trades without cash rows and the reverse, unknown cash types, cash below £0; notes look-alike trades, old snapshots, excluded, unchecked or unpriced holdings. No amounts printed. Test verify-integrity-check.ts.

[ ] keep.ibkr_setup_by_jamie — Jamie sets up IBKR so Keep can only read: a reporting-only user (no trading, no funding), a Flex Query (cash, positions, trades, cash transactions), a Flex Web Service token tied to the server's IP with an expiry, both in Keep's .env, never in chat or a log. Steps: ~/audit/IBKR-READONLY-STEPS.md. Not code. OPEN 20 Dec (Jamie, QUEUE-39). READY 20 Dec (Jamie, QUEUE-40): the 9 must-do patches are done and tested (batch 40).

[ ] [GATED] keep.ibkr_cannot_order — The only code that talks to IBKR, and it can only fetch two report addresses: anything else (another address, any order path, POST) is refused and nothing is sent; the token is never logged. Test: every order call refused at Keep's end, and at IBKR's end (no trading session exists; the reporting-only user cannot trade). 1 patch. OPEN 20 Dec (Jamie, QUEUE-39). GATED ON: keep.ibkr_setup_by_jamie (after the 9 must-do patches done and tested (batch 40)).

[ ] [GATED] keep.ibkr_balances_and_positions — Read cash and positions from IBKR, compare with Keep's own record, and say clearly where they differ. IBKR is the truth; Keep never changes its record by itself. 1 patch. OPEN 20 Dec (Jamie, QUEUE-39). GATED ON: keep.ibkr_setup_by_jamie (after the 9 must-do patches done and tested (batch 40)).

[ ] [GATED] keep.ibkr_trade_import — Import IBKR's trade history, each trade once by IBKR's own trade id (unique in the database: a schema change), shown first and imported only when Jamie says, tried on practice.db before dev.db. Closes keep.trade_idempotency. 1 patch. OPEN 20 Dec (Jamie, QUEUE-39). GATED ON: keep.ibkr_setup_by_jamie (after the 9 must-do patches done and tested (batch 40)).

[ ] [GATED] keep.ibkr_screen_real_holdings — Screen what IBKR says you really hold against your ethical rules: companies Keep does not know are added as not yet screened and named, funds as not looked inside. 1 patch. OPEN 20 Dec (Jamie, QUEUE-39). GATED ON: keep.ibkr_setup_by_jamie (after the 9 must-do patches done and tested (batch 40)).

[x] keep.safe_backups — DONE 20 Dec (Jamie, QUEUE-40), q163. Keep's databases (dev.db, and real.db when there) are backed up with SQLite's own backup in one read, then restored to a temporary folder and checked (integrity, every table and row count) before they count; any failure stops the backup loudly. Kept 60 days. .env files are no longer copied in the clear: only encrypted to Jamie's backup key, if one is set up (~/.config/bosly-backup/backup-key.asc), and otherwise not at all, said in the log. The hourly watch emails if Keep's backup did not run. Check gov.keep_backups_are_safe.

[x] keep.old_prices_say_so — DONE 20 Dec (Jamie, QUEUE-40), q160. A price more than 4 days old (or with no date) is still counted, named on Signals with its date and marked on Portfolio and Holdings, and Keep suggests nothing from it: no buy, no review, not in the Deploy plan. Exchange rates that could not be fetched (the May 2026 table) or are over a day old are said, and nothing in another currency is suggested. A currency with no rate has no value (100 shekels were £100). Test verify-old-prices.ts; practice mode checks it every day.
      PROGRESS 18 Dec (q146): a missing price is said on Holdings and Signals. Old prices and missing exchange rates are not yet.

[x] keep.excluded_holdings_are_told — DONE 20 Dec (Jamie, QUEUE-39), q145 and q153. Excluded holdings stay in the total with a sell suggestion. A fund is not suggested, planned or recorded as a buy until looked inside (scripts/fund-looked-inside.ts); one you hold stays in the total and is named. The two sell suggestions because of price are gone (README rule 3). Test verify-funds-and-sells.ts.

[x] keep.splits_and_pence — DONE 20 Dec (Jamie, QUEUE-40), q161. A split changes only trades made before it (a split from before you bought changes nothing), and all of it is saved at once or none. UK shares in pence count as pounds for the posture rules and are in the Deploy plan. Prices are not rounded to a penny (10,000 shares at 12.4p are £1,240 everywhere). Test verify-splits-and-pence.ts.

[x] keep.gov_ai_kept_out — DONE 20 Dec (Jamie, QUEUE-40), q158. Gov's AI cannot read, write, run or reach Keep: Keep is not one of its repos, its paths and any database file are refused, a Keep chat reads no files, Keep's checks and any command naming bosly-keep are not run by it, and Keep is not a write root. Gov's secret check also looks for IBKR_FLEX_TOKEN and Keep's sign-in lines. Check gov.ai_kept_out_of_keep.

[x] keep.paper_and_real_apart — DONE 20 Dec (Jamie, QUEUE-40), q162. The book is decided by the database's name (real.db is REAL, practice*.db PRACTICE, anything else, dev.db included, PAPER) and by what the database says it is (Settings.book); if they disagree, or a link points one at the other, Keep is STOPPED and saves nothing. Every page and the tab say PAPER, REAL MONEY or STOPPED. The REAL book takes no typed trades or cash (only IBKR's records, keep.ibkr_trade_import). scripts/make-real-book.ts makes an empty real.db. Test verify-paper-and-real.ts.

[x] keep.log_only_added_to — DONE 20 Dec (Jamie, QUEUE-40), q164. LogEntry: SQLite refuses any change or deletion (Keep's code, scripts or the sqlite3 tool), each line carries the hash of the one before and cannot fork, and every trade, cash entry and split is saved in the same transaction as its line. The integrity check walks the chain. Test verify-log-only-added-to.ts. The broker's reports go in it with keep.ibkr_balances_and_positions.

[ ] [GATED] keep.broker_read_only — Read real cash, holdings and prices from the broker, with a key that can only read. Stage 1 (read). No trading, withdrawal or transfer permission, tied to the server's address if the broker allows it, kept encrypted, never in a log, a backup in the clear, or an AI. The broker is the truth: Keep compares and says when they differ. Jamie picks the broker and reads its API terms first. 2 patches. OPEN 17 Dec (Jamie, KEEP-AUDIT.md). AFTER LAUNCH. GATED ON: the 9 must-do patches done and tested (batch 40), then Jamie's go.
      UPDATE 20 Dec (Jamie, QUEUE-39): broker chosen: Interactive Brokers, through its Flex Web Service (reports only). Split into keep.ibkr_setup_by_jamie, keep.ibkr_cannot_order, keep.ibkr_balances_and_positions, keep.ibkr_trade_import, keep.ibkr_screen_real_holdings.

[ ] [GATED] keep.teach_and_guide — Explain every holding, screen and suggestion in plain words, with one next step at a time. Stage 2 (advise). The why behind each suggestion, the case against it, and that doing nothing is fine. No jargon without its meaning, no urgency, no nudging to trade. Written as education and guidance, not personal advice: what a thing is and how to think about it, not what this person should buy. The buy signals with an amount need rewriting for that. Put right the words that are not true: Learn says there is an 8% stop-loss, and the Trust and README promise encryption, daily audits and withdrawals that do not exist. To be split into patches on the day. OPEN 17 Dec (Jamie, KEEP-AUDIT.md). AFTER LAUNCH. GATED ON: the 9 must-do patches done and tested (batch 40), then Jamie's go.

[ ] [GATED] keep.regulatory_check — An FCA solicitor before anyone but Jamie uses Keep, even one friend, even free. OPEN 17 Dec (Jamie). GATED ON: the first thought of another user. Calling it guidance does not settle it: a suggestion about a particular share for a particular person can be advice. Ask about advice, the pooled fund, promotions and Bosly Ltd investing. Pensions need their own authorisation. Until then: one user, no sign-up, no public address, no signals sent to anyone, nothing about Keep on Bosly's site.

[ ] [GATED] keep.places_orders — Stage 3, Keep places orders: PARKED 17 Dec (Jamie). GATED ON: a new decision by Jamie. Hard limits and a kill switch, a separate order service holding the key, the broker's demo account, a confirm screen and one id per order (KEEP-AUDIT.md, 13, 16 and 18, about 6 patches). Automatic trading is not planned.

[ ] gov.drives_terminal_claude — IDEA 12 Dec (after launch): Gov hands plan items to the terminal Claude, collects QUEUE files and reports batches to Jamie through the butler. Keep the rule: terminal Claude writes patches; only Jamie applies and deploys.
