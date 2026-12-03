# TODO — generated 2026-12-03 from PLAN.md

**89 active: 9 in progress, 80 not started.**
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

## Not started (80)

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
- [ ] gov.orientation_findable_remote — The founder wants the orientation (where things are and what is in them: the plan, the pile, the memory, the transcript, the checks, the…
- [ ] gov.plan_has_a_status_view — The founder felt anxiety at "86 open items"
- [ ] gov.plan_ids_are_unique — accord.client_side_calendar_join appears twice in TODO, both describing the four trust pages
- [ ] gov.plan_updates_have_no_anchor — append_plan_entry appends to the end of PLAN.md; it cannot attach an update to the item it names
- [ ] gov.sonnet_turns_are_decisions — The first build cost £2.98: Haiku 5.5 ran 155 turns for 26p, Sonnet ran 21 turns for 272p — 91% of the bill on 12% of the calls
- [ ] gov.the_batch_is_a_policy_not_a_flag — The night job sets use_batch=True for every build, so a three-step build batches and the loop's threshold is decoration  check: gov.a_long_build_batches
- [ ] gov.the_learning_loop — DESIGN FIRST, THEN BUILD
- [ ] gov.waiting_well_cron_runs — waiting_well has not run since 4 Nov; 3 claims stale
- [ ] accord.ai_small_findings — askModel falls back to retired claude-3-5-sonnet-20241022 if CLAUDE_MODEL is unset (it is set in production; make the fallback current or…
- [ ] accord.butler_moves_appointments — The butler can only read the calendar, so it cannot move an appointment to another day and keep its time
- [ ] accord.chat_memory_route_errors — pm2 logs show a repeated stack trace from .next/server/app/api/chat/memory/route.js
- [ ] accord.client_side_calendar_join — The four pages a customer can check you against — Privacy, Terms, Safety, Support — must be true line by line, and the first pass through…
- [ ] accord.client_side_calendar_join — The four pages a customer can check you against — Privacy, Terms, Safety, Support — must be true line by line, and the first pass through…
- [ ] accord.contacts_sorted — Contacts need sorting (name, recent)
- [ ] accord.duress_verified — DuressSettings is shown on the Security tab, but nobody has verified that a duress phrase unlocks a decoy, or what it means for a default…
- [ ] accord.executive_route_allowlist — Every route accepts the founder service token
- [ ] accord.fewer_doors — Nine sign-in routes: signup, signup-link, signin, login, login-link, passkey, google, facebook, nextauth
- [ ] accord.finance_amounts_encrypted — DECISION, FINANCE
- [ ] accord.finance_more_than_one_business — FINANCE A8, size L
- [ ] accord.finance_simplified_expenses — FINANCE A7, size M
- [ ] accord.founder_workspace_loads_slowly — Signing in to the founder account takes a long time to show data and often needs a refresh
- [ ] accord.inbox_easy_to_scan — Not clear which mailbox each email came to; the action row wraps (NEW / EMAIL); own email showed '(This message has no readable content.)'
- [ ] accord.inbox_encryption_on — Inbox messages are stored as plain text: the encryption code exists but the key-loading part is never switched on
- [ ] accord.invoice_copy_to_sent — sent invoices do not appear in the IONOS Sent folder
- [ ] accord.invoice_from_any_contact — FEATURE 28 Nov
- [ ] accord.look_parked — From ~/audit/LOOK.md, not done: 12px text floor (154 texts under 13px), three radii, one border scale, tidy-up of one-off colours
- [ ] accord.mailbox_signature — FEATURE 28 Nov
- [ ] accord.mask_names_in_rewrite — The email rewrite sends the decrypted client name and business name to Anthropic
- [ ] accord.mobile_polish_parked — From ~/audit/MOBILE.md, not done: tap sizes for transaction Edit/Delete, Contacts links, notification buttons, chat Close; tooltips that…
- [ ] accord.mtd_submission — FINANCE B, size L
- [ ] accord.old_tax_bands_removed — lib/finance/tax/tax-bands.ts has its own rates and a wrong estimator, still used by two server routes and the tax-traps code
- [ ] accord.option1_part_b — OPEN 26 Nov
- [ ] accord.option1_words_everywhere — OPEN 26 Nov
- [ ] accord.passkey_rebuilt — PARKED 24 Nov
- [ ] accord.recover_phrase_check — The recover page saves any 24 valid words without checking them against the account, and the checksum is never checked, so one wrong word…
- [ ] accord.small_audit_findings — google/callback passes proto as setSession's email argument; cron/reminders uses automationSettings.findFirst() for every user; calendar…
- [ ] accord.stranger_run — before 27 Dec, once fixes settle: fresh customer account in a private window; sign up, add contact + invoice, sign in on phone; Forgot…
- [ ] accord.the_question_log_is_the_backlog — data/llm-questions.jsonl records every shape that reached the model
- [ ] accord.unknown_intents_without_user_id — Unanswered question shapes go to the founder pile tagged with the customer's id; the founder copilot may send them to Anthropic
- [ ] accord.update_key_callers_gone — settings/encrypt/page.tsx:247 and signin/recover/page.tsx:77 still call the no-op update-key
- [ ] ops.accord_manage_is_a_pa — The audit found the product: calendar, contacts, tasks, reminders and briefing are live
- [ ] ops.backups_encrypted — backup_full.sh does no encryption; the database dumps and the env copies (now holding BOSLY_SERVER_KEY) are plain files
- [ ] ops.cron_routes_fail_closed — md)
- [ ] ops.crontab_matches_the_list — cron_sanity and cron_has_no_clashes compare the live crontab only against itself, so a deleted job passes both: the mail sync and…
- [ ] ops.duplicate_mailbox_removed — NOTE 28 Nov
- [ ] ops.encryption_is_a_choice — onboarding_is_email_and_password)
- [ ] ops.env_one_source — pm2's saved environment overrides .env.production for any key it already holds: process.env wins in getEnvVar and in Next's env loading
- [ ] ops.esm_and_release_upgrade — 26 security updates need Ubuntu Pro (ESM Apps): check whether its free tier covers this server's business use
- [ ] ops.feature_usage_is_anonymous — THE TABLE WAS ALREADY THERE
- [ ] ops.github_cached_refs — LOW
- [ ] ops.ico_fee — A UK controller must pay the ICO data protection fee unless exempt: tier 1 is £52 (£47 by direct debit), and the fixed penalty for not…
- [ ] ops.inbox_encryption_migration — PARKED 12 Nov
- [ ] ops.night_build_and_leads_scheduled — DECISION 28 Nov
- [ ] ops.offsite_backup — Every backup is on the same server; a dead disk loses everything
- [ ] ops.old_transcripts_cleaned — Gov's chat-transcript-*.jsonl files from before 82ace98 may hold customers' decrypted client names and totals, mixed with the founder's
- [ ] ops.one_butler_capabilities_as_products — THE PRINCIPLE
- [ ] ops.one_place_says_what_the_product_is — The old product was described in eight files — privacy, safety, terms, the FAQ three times, the layout schema, settings, billing and the…
- [ ] ops.rate_limit_per_ip_in_memory — 200/min limit is per IP and per process memory; an office shares it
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
