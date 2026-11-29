# TODO — generated 2026-11-29 from PLAN.md

**90 active: 9 in progress, 81 not started.**
Parked and done items are not shown.

## In progress (9)

- [~] gov.evolve_loop_feedback — The unknown-intents digest is live: lib/intent_classify.py labels each question bug / feature / question / other, evolve_feedback.py groups…
- [~] gov.the_corpus_is_outside_git — PART DONE 7 Nov: the backup is fresh, the cron is restored with a log, and the restore is proven — gov.the_corpus_can_be_restored (245…
- [~] accord.cross_pill_propagation — Half (b) is done
- [~] accord.invoice_aggregates_client_appointments — The schema (invoicedAt + invoiceId on CalendarEvent and two composite indexes), a shared nextInvoiceNumber in lib/invoices/numbering.ts,…
- [~] accord.send_is_bounded — cron/outbox sent every queued email from noreply@bosly.app; it now sends through sendMail from the user's own connected mailbox, fails…  [STILL OPEN: the founder's real send test (Inbox reply and assistant email arrive from his own address), a daily cap per user, and telling the user at queue time when no mailbox is connected.]
- [~] ops.client_department — PART DONE 12 Nov  [STILL OPEN: the queue as a query, recording the send, recording the reply, and the suppression layer.]
- [~] ops.deploy_applies_migrations_first — Clauses 1 and 2 are closed: prisma generate now runs before the build (commit c7169f1), and the order is documented here  [STILL OPEN: clause 3 — nothing checks that DATABASE_URL is non-empty before a deploy or a migration runs; the URL must be read from pm2 jlist, not .]
- [~] ops.deploy_smoke_test_covers_routes — The deploy smoke test is http://localhost:3100/api/health/smoke only
- [~] keep.price_cron_missing — Bosly Keep has no heartbeat  [STILL OPEN: nothing calls it — no cron line anywhere.]

## Not started (81)

- [ ] gov.a_build_that_asks_teaches_the_next_one — A build that parks on a question adds a decision to its own spec — but only if a human writes it
- [ ] gov.a_page_that_restates_a_mechanism_drifts — Four times this week a page described something that was not there: nine pills, a duress phrase, a recovery phrase at signup, two cookies…
- [ ] gov.batch_is_for_many_turns — Batch is 50% off and designed for ASYNCHRONOUS WORK — large evaluations, bulk content, thousands of requests
- [ ] gov.build_quote_learns_from_real_builds — The quote calibrates turns-per-step from builds in the log, and the first build was not attributed (every turn said 'conversation')
- [ ] gov.checks_name_behaviour_not_paths — Six checks went red or silent in one week because their subject moved: a route directory renamed, two routes deleted, a component split, a…
- [ ] gov.corrections_become_checks — The founder is the tester
- [ ] gov.enquiry_status_clears — Nothing moves a consultancy enquiry off "new": a test sent 10 Nov showed as "1 new enquiry" in every orientation for 14 days
- [ ] gov.executive_cache_route — routers/tools.py:689 calls /api/executive/cache, which Accord no longer has
- [ ] gov.ingest_summary — The founder works in a chat session as well as with the butler, and the chat writes summaries the butler never sees
- [ ] gov.jarvis_shape — THE DESTINATION, named so the next sessions point at it and do not re-derive it
- [ ] gov.plan_has_a_status_view — The founder felt anxiety at "86 open items"
- [ ] gov.plan_ids_are_unique — accord.client_side_calendar_join appears twice in TODO, both describing the four trust pages
- [ ] gov.plan_updates_have_no_anchor — append_plan_entry appends to the end of PLAN.md; it cannot attach an update to the item it names
- [ ] gov.sonnet_turns_are_decisions — The first build cost £2.98: Haiku 5.5 ran 155 turns for 26p, Sonnet ran 21 turns for 272p — 91% of the bill on 12% of the calls
- [ ] gov.the_batch_is_a_policy_not_a_flag — The night job sets use_batch=True for every build, so a three-step build batches and the loop's threshold is decoration  check: gov.a_long_build_batches
- [ ] gov.the_learning_loop — DESIGN FIRST, THEN BUILD
- [ ] gov.waiting_well_cron_runs — waiting_well has not run since 4 Nov; 3 claims stale
- [ ] accord.activity_log_keeps_typed_text — logInteraction stores the user's typed message (500 characters) and 200 characters of the reply in activityLog
- [ ] accord.bak_files_removed — Old .bak copies sit beside live code (components/workspace/FinancePill.tsx.bak-20261112-*)
- [ ] accord.chat_memory_route_errors — pm2 logs show a repeated stack trace from .next/server/app/api/chat/memory/route.js
- [ ] accord.chat_says_why_it_failed — When askModel returns ok:false (not_configured, model_failed, accord_required), /api/chat logs nothing and shows the same 'I don't have a…
- [ ] accord.client_side_calendar_join — The four pages a customer can check you against — Privacy, Terms, Safety, Support — must be true line by line, and the first pass through…
- [ ] accord.client_side_calendar_join — The four pages a customer can check you against — Privacy, Terms, Safety, Support — must be true line by line, and the first pass through…
- [ ] accord.cron_routes_need_a_secret — md, unverified)
- [ ] accord.data_dir_not_in_git — bosly-1.0/.data/ is committed (governor transcripts, consent-log, bosly-memory.txt) and may hold personal data
- [ ] accord.duress_verified — DuressSettings is shown on the Security tab, but nobody has verified that a duress phrase unlocks a decoy, or what it means for a default…
- [ ] accord.email_preview_modal_deleted — EmailPreviewModal is used nowhere; delete it in its own commit
- [ ] accord.fewer_doors — Nine sign-in routes: signup, signup-link, signin, login, login-link, passkey, google, facebook, nextauth
- [ ] accord.finance_amounts_encrypted — DECISION, FINANCE
- [ ] accord.finance_more_than_one_business — FINANCE A8, size L
- [ ] accord.finance_simplified_expenses — FINANCE A7, size M
- [ ] accord.founder_workspace_loads_slowly — Signing in to the founder account takes a long time to show data and often needs a refresh
- [ ] accord.google_session_email — google/callback calls setSession(res, uid, proto): the session's email is the protocol
- [ ] accord.home_screen_app_can_refresh — Saved to the home screen, the app has no way to refresh, so the founder deletes and re-adds it
- [ ] accord.inbox_delete_checks_owner — md, unverified)
- [ ] accord.invoice_from_any_contact — FEATURE 28 Nov
- [ ] accord.look_calm_and_consistent — The app looks flat and uneven: two kinds of pill, near-black layers (contrast 1.03-1.05), native grey drop-downs, 154 texts under 13px,…
- [ ] accord.mailbox_signature — FEATURE 28 Nov
- [ ] accord.mtd_submission — FINANCE B, size L
- [ ] accord.old_tax_bands_removed — lib/finance/tax/tax-bands.ts has its own rates and a wrong estimator, still used by two server routes and the tax-traps code
- [ ] accord.one_session_reader — lib/auth/session.ts repeats lib/session.ts; only app/api/user uses it
- [ ] accord.option1_part_b — OPEN 26 Nov
- [ ] accord.option1_words_everywhere — OPEN 26 Nov
- [ ] accord.passkey_rebuilt — PARKED 24 Nov
- [ ] accord.prisma_has_no_shared_user — lib/prisma.ts setCurrentUserId keeps the user in one module variable shared by every request; its comment claims database RLS
- [ ] accord.raw_keys_on_the_server — The encrypt page's PIN backup sends the raw AES key (encrypt/page.tsx:357) and key-backup stores it in publicKey (key-backup/route.ts:76)…
- [ ] accord.reply_says_sent_when_it_failed — md step 9)
- [ ] accord.sessions_expire_on_the_server — md)
- [ ] accord.stale_page_after_deploy — A cached copy of the home page sent sign-up requests that never reached the server until a hard refresh
- [ ] accord.terms_pension_claim — CHECK 28 Nov
- [ ] accord.the_email_failure_says_what_to_fix — The invoice send returned 'Invalid login: 535 Authentication credentials invalid' to the founder, who had no idea what it meant and changed…
- [ ] accord.the_question_log_is_the_backlog — data/llm-questions.jsonl records every shape that reached the model
- [ ] accord.undo_cancels_queued_email — md step 8)
- [ ] accord.update_key_callers_gone — settings/encrypt/page.tsx:247 and signin/recover/page.tsx:77 still call the no-op update-key
- [ ] ops.accord_manage_is_a_pa — The audit found the product: calendar, contacts, tasks, reminders and briefing are live
- [ ] ops.anthropic_dpa_checked — The privacy page says transfers to Anthropic use Standard Contractual Clauses
- [ ] ops.backups_encrypted — backup_full.sh does no encryption; the database dumps and the env copies (now holding BOSLY_SERVER_KEY) are plain files
- [ ] ops.cron_routes_fail_closed — md)
- [ ] ops.crontab_matches_the_list — cron_sanity and cron_has_no_clashes compare the live crontab only against itself, so a deleted job passes both: the mail sync and…
- [ ] ops.duplicate_mailbox_removed — NOTE 28 Nov
- [ ] ops.encryption_is_a_choice — onboarding_is_email_and_password)
- [ ] ops.env_one_source — pm2's saved environment overrides .env.production for any key it already holds: process.env wins in getEnvVar and in Next's env loading
- [ ] ops.feature_usage_is_anonymous — THE TABLE WAS ALREADY THERE
- [ ] ops.ico_fee — A UK controller must pay the ICO data protection fee unless exempt: tier 1 is £52 (£47 by direct debit), and the fixed penalty for not…
- [ ] ops.inbox_encryption_migration — PARKED 12 Nov
- [ ] ops.night_build_and_leads_scheduled — DECISION 28 Nov
- [ ] ops.no_stale_patchers — The agreement says a patcher is committed, run, verified, then deleted
- [ ] ops.old_transcripts_cleaned — Gov's chat-transcript-*.jsonl files from before 82ace98 may hold customers' decrypted client names and totals, mixed with the founder's
- [ ] ops.one_butler_capabilities_as_products — THE PRINCIPLE
- [ ] ops.one_place_says_what_the_product_is — The old product was described in eight files — privacy, safety, terms, the FAQ three times, the layout schema, settings, billing and the…
- [ ] ops.read_the_question_log_weekly — data/llm-questions.jsonl records every shape that reached the model
- [ ] ops.reboot_brings_bosly_back — REOPENED 27 Nov
- [ ] ops.scout_google_after_rank — The Google pass waits for a paid key
- [ ] ops.server_key_kept_apart — BOSLY_SERVER_KEY is in .env.production, which the build copies into .next/standalone, and deploy-safe backs up .next/standalone
- [ ] ops.test_accounts_marked — NOTE 26 Nov
- [ ] ops.the_action_call_sites_fire — invoice_sent fires and is proven by one row: event invoice_sent, tool bosly, metadata {pill: finance}
- [ ] ops.the_encryption_claim_is_one_file — The FAQ's fourteen wrong answers and Safety's zero-access section are rewritten; both now name the state a user is in
- [ ] ops.the_first_email — The scout has 24 lawful email rows in Northumberland, each with a service and a follow_up_due
- [ ] ops.the_first_send — The loop is not closed until an email goes and the reply is recorded
- [ ] ops.the_invoicing_case_study — The founder's own use, with numbers from the database: 13 invoices from 5 Oct to 3 Nov, 11 paid, 2 outstanding; 25 minutes each before…
- [ ] ops.the_legal_check_is_built — The legal pages are true as of 39f7c9c; nothing keeps them true as the code moves
