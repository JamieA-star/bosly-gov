# TODO — generated 2026-12-15 from PLAN.md

**70 active: 6 in progress, 64 not started.**
Parked and done items are not shown.

## In progress (6)

- [~] gov.evolve_loop_feedback — The unknown-intents digest is live: lib/intent_classify.py labels each question bug / feature / question / other, evolve_feedback.py groups…
- [~] gov.the_corpus_is_outside_git — PART DONE 7 Nov: the backup is fresh, the cron is restored with a log, and the restore is proven — gov.the_corpus_can_be_restored (245…
- [~] accord.invoice_aggregates_client_appointments — The schema (invoicedAt + invoiceId on CalendarEvent and two composite indexes), a shared nextInvoiceNumber in lib/invoices/numbering.ts,…
- [~] accord.send_is_bounded — cron/outbox sent every queued email from noreply@bosly.app; it now sends through sendMail from the user's own connected mailbox, fails…  [STILL OPEN: the founder's real send test (Inbox reply and assistant email arrive from his own address).]
- [~] ops.client_department — PART DONE 12 Nov  [STILL OPEN: the queue as a query, recording the send, recording the reply, and the suppression layer.]
- [~] ops.deploy_smoke_test_covers_routes — The deploy smoke test is http://localhost:3100/api/health/smoke only

## Not started (64)

- [ ] gov.a_build_that_asks_teaches_the_next_one — A build that parks on a question adds a decision to its own spec — but only if a human writes it
- [ ] gov.a_page_that_restates_a_mechanism_drifts — Four times this week a page described something that was not there: nine pills, a duress phrase, a recovery phrase at signup, two cookies…
- [ ] gov.build_quote_learns_from_real_builds — The quote calibrates turns-per-step from builds in the log, and the first build was not attributed (every turn said 'conversation')
- [ ] gov.checks_name_behaviour_not_paths — Six checks went red or silent in one week because their subject moved: a route directory renamed, two routes deleted, a component split, a…
- [ ] gov.corrections_become_checks — The founder is the tester
- [ ] gov.drives_terminal_claude — IDEA 12 Dec (after launch): Gov hands plan items to the terminal Claude, collects QUEUE files and reports batches to Jamie through the…
- [ ] gov.hmrc_rules_watch — IDEA 15 Dec (after launch): a Bosly Gov check, not a Claude scheduled task, that compares the HMRC rules file against GOV.UK on a schedule…
- [ ] gov.ingest_summary — The founder works in a chat session as well as with the butler, and the chat writes summaries the butler never sees
- [ ] gov.jarvis_shape — THE DESTINATION, named so the next sessions point at it and do not re-derive it
- [ ] gov.orientation_findable_remote — The founder wants the orientation (where things are and what is in them: the plan, the pile, the memory, the transcript, the checks, the…
- [ ] gov.sonnet_turns_are_decisions — The first build cost £2.98: Haiku 5.5 ran 155 turns for 26p, Sonnet ran 21 turns for 272p — 91% of the bill on 12% of the calls
- [ ] gov.the_learning_loop — DESIGN FIRST, THEN BUILD
- [ ] gov.waiting_well_cron_runs — waiting_well has not run since 4 Nov; 3 claims stale
- [ ] accord.butler_moves_appointments — The butler can only read the calendar, so it cannot move an appointment to another day and keep its time
- [ ] accord.calendar_job_transactions — IDEA 15 Dec (after launch): from a calendar appointment, add expenses or income linked to that job (materials, fuel, payment received)
- [ ] accord.chat_memory_route_errors — pm2 logs show a repeated stack trace from .next/server/app/api/chat/memory/route.js
- [ ] accord.client_side_calendar_join — The shape is already in read_accord: dates, times, contactId, isAllDay, source
- [ ] accord.duress_verified — DuressSettings is shown on the Security tab, but nobody has verified that a duress phrase unlocks a decoy, or what it means for a default…
- [ ] accord.finance_amounts_encrypted — DECISION, FINANCE
- [ ] accord.finance_more_than_one_business — FINANCE A8, size L
- [ ] accord.finance_simplified_expenses — FINANCE A7, size M
- [ ] accord.finance_tax_gaps — OPEN 15 Dec, Jamie chooses
- [ ] accord.founder_workspace_loads_slowly — Signing in to the founder account takes a long time to show data and often needs a refresh
- [ ] accord.hmrc_rules_one_file — IDEA 15 Dec (after launch): every HMRC figure Bosly uses (mileage, use of home, deadlines) in one file, each with its GOV.UK source and a…
- [ ] accord.inbox_easy_to_scan — Not clear which mailbox each email came to; the action row wraps (NEW / EMAIL); own email showed '(This message has no readable content.)'
- [ ] accord.invoice_from_any_contact — FEATURE 28 Nov
- [ ] accord.look_parked — From ~/audit/LOOK.md, not done: 12px text floor (154 texts under 13px), three radii, one border scale, tidy-up of one-off colours
- [ ] accord.mailbox_signature — FEATURE 28 Nov
- [ ] accord.mobile_polish_parked — From ~/audit/MOBILE.md, not done: tap sizes for transaction Edit/Delete, Contacts links, notification buttons, chat Close; tooltips that…
- [ ] accord.mtd_submission — FINANCE B, size L
- [ ] accord.option1_words_everywhere — OPEN 26 Nov
- [ ] accord.passkey_rebuilt — PARKED 24 Nov
- [ ] accord.receipt_pdf — IDEA 15 Dec (after launch): accept PDF receipts
- [ ] accord.stranger_run — before 27 Dec, once fixes settle: fresh customer account in a private window; sign up, add contact + invoice, sign in on phone; Forgot…
- [ ] accord.the_question_log_is_the_backlog — data/llm-questions.jsonl records every shape that reached the model
- [ ] accord.trust_pages_true — client_side_calendar_join, a duplicate id)
- [ ] ops.accord_manage_is_a_pa — The audit found the product: calendar, contacts, tasks, reminders and briefing are live
- [ ] ops.backups_encrypted — backup_full.sh does no encryption; the database dumps and the env copies (now holding BOSLY_SERVER_KEY) are plain files
- [ ] ops.dependency_audit — 9 Dec: 15 unused packages removed (all 4 criticals, next-auth gone), pnpm lockfile deleted
- [ ] ops.duplicate_mailbox_removed — NOTE 28 Nov
- [ ] ops.encryption_is_a_choice — onboarding_is_email_and_password)
- [ ] ops.env_one_source — pm2's saved environment overrides .env.production for any key it already holds: process.env wins in getEnvVar and in Next's env loading
- [ ] ops.esm_and_release_upgrade — 26 security updates need Ubuntu Pro (ESM Apps): check whether its free tier covers this server's business use
- [ ] ops.feature_usage_is_anonymous — THE TABLE WAS ALREADY THERE
- [ ] ops.github_cached_refs — LOW
- [ ] ops.ico_fee — A UK controller must pay the ICO data protection fee unless exempt: tier 1 is £52 (£47 by direct debit), and the fixed penalty for not…
- [ ] ops.inbox_encryption_migration — PARKED 12 Nov
- [ ] ops.keep_local_and_signin — Keep has no sign-in; keep.bosly.app and gov.bosly.app are behind Cloudflare Access (login), so not open to strangers
- [ ] ops.offsite_backup — Every backup is on the same server; a dead disk loses everything
- [ ] ops.old_transcripts_cleaned — Gov's chat-transcript-*.jsonl files from before 82ace98 may hold customers' decrypted client names and totals, mixed with the founder's
- [ ] ops.one_butler_capabilities_as_products — THE PRINCIPLE
- [ ] ops.one_place_says_what_the_product_is — The old product was described in eight files — privacy, safety, terms, the FAQ three times, the layout schema, settings, billing and the…
- [ ] ops.read_the_question_log_weekly — data/llm-questions.jsonl records every shape that reached the model
- [ ] ops.reboot_brings_bosly_back — REOPENED 27 Nov
- [ ] ops.revoke_old_oauth_secrets — Old Google, Microsoft and Facebook OAuth client secrets were in the .data history (not the current ones)
- [ ] ops.scout_google_after_rank — The Google pass waits for a paid key
- [ ] ops.server_key_kept_apart — BOSLY_SERVER_KEY is in .env.production, which the build copies into .next/standalone, and deploy-safe backs up .next/standalone
- [ ] ops.test_accounts_marked — NOTE 26 Nov
- [ ] ops.the_action_call_sites_fire — invoice_sent fires and is proven by one row: event invoice_sent, tool bosly, metadata {pill: finance}
- [ ] ops.the_encryption_claim_is_one_file — The FAQ's fourteen wrong answers and Safety's zero-access section are rewritten; both now name the state a user is in
- [ ] ops.the_first_email — The scout has 24 lawful email rows in Northumberland, each with a service and a follow_up_due
- [ ] ops.the_first_send — The loop is not closed until an email goes and the reply is recorded
- [ ] ops.the_invoicing_case_study — The founder's own use, with numbers from the database: 13 invoices from 5 Oct to 3 Nov, 11 paid, 2 outstanding; 25 minutes each before…
- [ ] ops.the_legal_check_is_built — The legal pages are true as of 39f7c9c; nothing keeps them true as the code moves
