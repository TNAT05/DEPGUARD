# SRS Audit: DepGuard v1.0

**Document audited:** DepGuard SRS v1.0 (Draft for Team Review)
**Audit date:** 2026-12-17
**Scope:** Only the attached SRS was audited. Nothing in it has been run or checked externally. Where external facts are mentioned (PEP 503 name normalisation, PEP 592 yanked releases, OSV batch queries, pip's resolver reports), treat them as things to verify.

**Fix tags:** **[M]** = mandatory correction. **[O]** = optional improvement.

---

## A. Critical issues

These make a core claim unsupported or a core acceptance criterion unverifiable.

**A1. No threat model, and "exists" is treated as "safe" (§1.5, FR-02, FR-05, AC-02/03).** The SRS defines a hallucinated package as one that doesn't exist. The real supply-chain risk is a hallucinated name that someone has since registered, and it passes FR-02.
- The signals that could catch it (package age, release history, name similarity) appear only as "potential factors" in FR-05, with no mandatory behaviour.
- "Hallucinated" is also time-dependent. A name missing today may exist next month, so every verdict needs a check timestamp. This matters for RQ1.
- Nothing states which attacks are in or out of scope, such as typosquatting, slopsquatting, dependency confusion or a compromised legitimate package.

**A2. Interception is undefined, and core and extended scope contradict each other (FR-01, AC-01, §2.1–2.2).** The project's premise is intercepting an AI agent's installs. The only agent-facing integration (MCP) is Extended (§2.4, OD-05), and the core is "a controlled package-installation workflow."
- "Supported pip request" is never defined. Open cases include `python -m pip`, `pip3`, `-r file`, `git+https://…`, local paths and wheels, extras, `--index-url`, `-e`, `uv`, `poetry` and `conda`.
- A PATH or shell shim is not a security boundary against an agent that calls another interpreter or venv. The SRS should say so as an explicit limitation.

**A3. The assessment target is undefined (FR-01, FR-04, AC-04).** The version is optional ("if specified") and agents usually omit it, yet FR-04 checks "the requested version."
- With no version, the SRS doesn't say which version is evaluated or how it is resolved.
- pip also installs transitive dependencies. As written, DepGuard assesses one package while pip installs a tree. AC-07 ("not passed to the installer") and the vulnerability claims both depend on this.

**A4. Risk scoring, classification and the path to a decision are unspecified (FR-05, FR-06, FR-07, AC-05, AC-06).**
- There is no score scale, no factor weights, no default thresholds, and no mapping from risk category to Allow/Warn/Block.
- "Transparent rule-based scoring" is a goal, not a requirement.
- Several things are unspecified:
  - how OSV records with missing severity are scored;
  - how a vulnerability that the requested version is not affected by is treated;
  - how withdrawn advisories are treated;
  - what "no vulnerabilities found" means, since OSV coverage is not complete.
- Without these, AC-05 and AC-06 cannot be objectively verified.

**A5. Failure semantics and Warn semantics are undefined (NFR-02, AC-09, FR-02, FR-04).**
- NFR-02 says behaviour is "configurable" but gives no default. The default must be stated, and for a security tool it should be fail-closed.
- FR-02 has an "Unavailable" state but FR-04 has none, yet §9.3 tests an unavailable vulnerability service.
- "Warn" is undefined for a headless agent. Who sees the warning, the agent, a human, or a log? Can the agent proceed? If the agent can ignore a warning, Warn is a no-op in the main use case.

**A6. The research deliverable is rated High but depends on Extended features and undefined inputs (FR-13, §10, OD-10).**
- RQ2/RQ3 need P0–P5, which are Extended.
- RQ4 needs ML, which is Extended, and labelled data that doesn't exist.
- The benchmark and tasks are undecided (OD-10), and no agents are named.
- The ground truth for "unsafe" is undefined (see B11).

---

## B. Major issues

**B1. FR-07 conflates policy, action and experiment condition.**
- "Allow/Warn/Block" are decisions, not policies. The data model (§6.1) has both `policy` and `decision` with overlapping values. A policy should be a configured rule set that maps risk to a decision.
- P2 duplicates Block, P3 duplicates Warn, and P0 duplicates Allow with the guard disabled.
- P1 ("prompt-based intervention") is not a DepGuard component, since it changes the agent's prompt. It is undefined.
- P5 and the substitution caveat need a compatibility check, which no FR defines. The check would need a dependency resolver.
- Core and Extended items are bundled in one FR, so it is not individually testable.

**B2. NFR-01 is untestable and inconsistent with the stack.**
- "Warm-cache" is undefined: which cache, which TTL, which request mix, which hardware, what concurrency, how many samples.
- Redis is "optional" (§2.3), but the only performance target assumes a cache.
- No requirement sets cache TTL or the maximum staleness of vulnerability data. A cached "no vulns" verdict is a correctness risk.
- A cold-path requirement (timeout, retries, maximum added latency) is more meaningful than a 300 ms p95.
- The target is acknowledged as unproven, but nothing says how or when it would be validated.

**B3. Architecture is mixed into requirements, and API-only cannot enforce a block.**
- FastAPI, PostgreSQL, Docker and Redis appear as the environment (§2.3), though the SRS says the stack is unconfirmed.
- A `/v1/decide` service returns a verdict, but only the client-side interceptor can enforce AC-07. The SRS never separates the decision service from the enforcement point.
- For a CLI-first prototype, FastAPI plus Postgres is heavy. This is a design matter, but it affects feasibility (§F).

**B4. Scope and priority inconsistencies.**
- Core scope has "demonstration through a controlled workflow" but no FR.
- Extended scope lists CI checks and Docker environment, which have no FR. FR-10 (manifest scanning) is not in the Extended scope list.
- `/v1/scan-manifest` and `/v1/decisions` sit in the endpoint table with no priority, though FR-10 and FR-11 are Extended or conditional.
- §2.1 lists an "Administration and Monitoring Interface" as an architecture component, but no admin FR exists and the dashboard is Extended.
- Priority labels are inconsistent: "High for the research deliverable", "Medium – Core if required for demonstration". A conditional priority can't be planned against.

**B5. The problem statement promises more than the requirements deliver (§1.2).** "Outdated versions" and "unnecessary or redundant" packages have no requirement. Name similarity and age are only "potential."

**B6. Authentication and authorisation are named but not specified.** FR-11 says "authorised users," NFR-03 says "restrict administrative operations," and §1.4 has a security administrator role. No roles, mechanism or admin functions exist, and nothing says how policies are changed or versioned.

**B7. The audit log is not fit for auditing or reproducibility (FR-09, NFR-07/08, §6.1).**
- NFR-07 covers "completed" evaluations only. Errors, timeouts and fail-closed blocks could go unlogged.
- Advisory IDs (FR-04's output) and the factor breakdown that justifies the score are not in §6.1, so NFR-04 explanations can't be reconstructed.
- Also missing are the tool version, the policy/config version, the data-source timestamps, and the latency.
- There is no append-only or tamper-evidence rule.
- It doesn't say what happens if the database is down.

**B8. Check-then-install gap (TOCTOU).** If the evaluated version was "latest" and the installer re-resolves, a different version may be installed. No requirement says to install exactly what was assessed.

**B9. Input and metadata handling is vague (NFR-03).**
- The agent-supplied text is untrusted, so the interceptor must not pass it to pip unvalidated. A name like `--index-url=…` or an injected flag is an argument-injection risk.
- Registry text (descriptions, summaries) is also untrusted. If it is echoed into messages the agent reads, it is a prompt-injection channel. "Prevent metadata from being executed" doesn't cover this.
- Package-name validation and normalisation (PEP 503) are not mentioned. This is a correctness issue, since `Foo_Bar` and `foo-bar` are the same package.

**B10. Acceptance criteria are mostly not objectively verifiable.** See the acceptance criteria table in section F.

**B11. Research questions, one by one.**

| RQ | Answerable by real experiments? | Problem |
|---|---|---|
| RQ1 prevalence | Yes, and cheaply | Needs named agents, prompts, task set, trial counts and an operational definition of "suspicious." A record-only mode (log the install command, don't execute) avoids needing real installs. |
| RQ2 safety | Partly | If "unsafe" is defined by DepGuard's own detectors, Block is tautologically safe. Ground truth must be independent, for example post-hoc OSV checks on the full installed tree, or nonexistence at the time of the experiment. |
| RQ3 utility | Yes, with a small fixed task set | Needs a per-task success checker, repeats for nondeterminism, pinned model versions and a cost budget. "Safe task completion" is undefined. |
| RQ4 rule vs ML | Not as specified | No labelled data exists. If labels derive from the same features the rules use, the ML model just relearns the rules (leakage). |
| RQ5 generalisation | Only descriptively | "Generalisation" is a strong word for a handful of agents. |
| RQ6 retrospective | Not as specified | The source of "real-world dependency-change records" is unnamed. There is no ground truth for "accurately validated," and checking old changes against today's OSV data leaks future knowledge. |

Running a no-guard condition (P0) with real installs could actually install a squatted package. The experiments need a disposable sandbox with no credentials.

**B12. The testing section is not executable as written.**
- It has no strategy for network dependencies (recorded fixtures or mocks), so tests would be flaky.
- It has no traceability from requirements to tests.
- Performance tests (cache, concurrency) have no matching requirements.
- Section 9.2 assumes an interceptor/pip integration that A2 leaves undefined.

**B13. Non-PyPI sources aren't addressed.** Private indexes, extra indexes (dependency confusion), VCS URLs, local paths and wheels all bypass a "PyPI exists" check. The SRS needs an explicit rule, for example "unsupported source means warn or block by default."

---

## C. Minor issues

- "Shall" and "may" are mixed (FR-08, FR-12). "May" requirements can't be verified.
- NFR-06 is titled "Scalability" but describes extensibility.
- NFR-04 ("understandable messages") isn't measurable. It could be "every decision has a reason code and lists the triggering factors."
- NFR-05 isn't measurable. It could be "policy engine tests run with all external services mocked."
- FR-03's list ("release information," "project metadata") is vague. Yanked releases (PEP 592) and unpublished or removed packages aren't addressed.
- The risk score scale and `evaluation_id` format are undefined (§6.1).
- §6.2 lists "package metadata" separately from PyPI, and "controlled experimental observations" isn't a tool data source.
- §2.3 claims Windows and Linux support, which doubles the test matrix. NFR-09 says "the agreed environment" without stating it.
- §7.2 assumes PyPI and OSV are reachable, but no timeout, retry or rate-limit behaviour is specified.
- Key terms are undefined: "supported request," "unsafe attempt," "suspicious," "safe task completion," "utility cost."
- The OD table has no owner or decision date.
- The timeline is referenced ("academic project timeline") but never stated, so feasibility can't be checked against it.

---

## D. Missing requirements

**Mandatory for the core**
1. **Interception specification:** the supported command forms, the unsupported forms and the default action for each, and the bypass limitation.
2. **Version resolution:** what is assessed when no version is given.
3. **Transitive dependency policy:** assess it, or explicitly declare it out of scope and say what that means for the claims.
4. **Risk model specification:** factors, scale, default thresholds, and the category-to-decision mapping.
5. **Failure matrix:** for each failure (PyPI down, OSV down, timeout, 429, malformed response, DB down, invalid config), state the outcome. Default fail-closed.
6. **Warn behaviour:** interactive and headless, and whether the agent can override.
7. **CLI contract:** commands, flags, exit codes and message format, since agents read these.
8. **Install-what-was-assessed:** pin the evaluated version in the pip invocation.
9. **Input validation:** the package-name grammar, argument-injection prevention (no shell, argument list only), and sanitising registry text before it reaches agent-facing output.
10. **Policy configuration:** a file format, validation, and a version recorded in each decision.
11. **Determinism:** the same inputs and the same data snapshot give the same decision.
12. **Log completeness:** every evaluation attempt, including errors, records the fields in B7, with append-only semantics at minimum.
13. **Security basics:** secrets kept out of logs and repo, TLS verification on, parameterised queries, API bound to localhost by default, and DepGuard's own dependencies pinned and scanned.
14. **Traceability matrix:** requirement to test to acceptance criterion.
15. **Test fixtures:** recorded API responses and named fixture packages for each acceptance scenario.

**Needed for the research deliverable**
16. **Experiment harness:** run configuration, task ID, policy ID, model and agent versions, seed or repeat index, and outcome fields.
17. **Sandbox:** a disposable environment for agent runs, with no credentials.
18. **Ground-truth definition** independent of the detector, and a statistical plan covering sample size, repeats and how nondeterminism is handled.

**Desirable**
19. Allow/deny lists and a logged human override with a justification.
20. Cache TTL and maximum staleness for vulnerability data.
21. Data retention and privacy: package names queried against third-party services, including private package names.

---

## E. Requirements to remove or defer

| Item | Action | Reason |
|---|---|---|
| MCP integration | Defer (but keep one agent integration path in core, see F) | Not required to prove the pipeline. Extended already. |
| LightGBM, SHAP, RQ4 | Defer or demote to exploratory | No labelled data, and a leakage risk. |
| P1, P4, P5 | Defer | P1 isn't a DepGuard feature. P4/P5 need a resolver and compatibility checks. |
| Alternative package recommendation (FR-08) | Defer | Extended, and it carries safety risk if wrong. |
| Dashboard (FR-12) | Defer | CLI plus queryable log is enough for demonstration. |
| Manifest scanning (FR-10), `/v1/scan-manifest` | Defer, or keep as a thin wrapper over the same decision function | Needs the same transitive-dependency answer as A3. |
| Redis | Defer | Use an in-process cache. |
| PostgreSQL, FastAPI | Reconsider (see F) | Heavier than a CLI-first prototype needs. |
| Windows support | Make best-effort | Linux (or Docker) as the primary target. |
| RQ6 (retrospective) | Defer or reduce to a small manually labelled sample | The source and ground truth are undefined. |
| RQ5 | Reframe as "consistency across 2+ agents, descriptive" | |
| CI integration, npm | Keep deferred | Already outside the core. |

---

## F. Recommended corrections

### Mandatory [M]
1. [M] Add a threat model section, state that existence is necessary but not sufficient, and record a check timestamp in every verdict. (A1)
2. [M] Specify the interception mechanism for the core, including supported and unsupported forms and the bypass limitation. Pick one concrete agent-facing path for the demo, even if it is just a wrapper the agent is configured to call. (A2)
3. [M] Define version resolution and the transitive dependency policy. (A3)
4. [M] Write a risk model spec: factors, scale, weights, thresholds and the mapping to decisions. Keep it as a configuration table. (A4)
5. [M] Add the failure matrix, a fail-closed default, and Warn semantics for headless use. (A5)
6. [M] Separate policy (rule set), decision (Allow/Warn/Block/Error) and experiment condition (P0–P5). Split FR-07. (B1)
7. [M] Resolve the Redis/NFR-01 contradiction. Define cache behaviour and staleness, and reword NFR-01 into a measurable cold and warm test with stated conditions. (B2)
8. [M] Reconcile priorities with a single scheme (e.g. MoSCoW), remove conditional priorities, and mark each endpoint and FR consistently. (B4)
9. [M] Define the CLI contract and exit codes. (D7)
10. [M] Specify input validation, argument-injection prevention, registry-text sanitisation and install-what-was-assessed. (B8, B9)
11. [M] Make logging complete: errors too, advisory IDs, factor breakdown, config version, tool version and data timestamps. (B7)
12. [M] Rewrite acceptance criteria as verifiable (table below), and add a requirements-to-tests traceability matrix. (B10, B12)
13. [M] Define "unsafe," "suspicious," "safe task completion" and the ground truth for the research, independent of the detector. (A6, B11)
14. [M] Define handling for non-PyPI sources. (B13)
15. [M] State the project timeline and confirm the three core stack choices (language, interface, database) with the guide. (C, OD table)

### Optional [O]
16. [O] Replace PostgreSQL with SQLite behind a repository interface, keeping the "extensible to PostgreSQL" claim as a design note. Make FastAPI optional.
17. [O] Add allow/deny lists and a logged override.
18. [O] Add tamper-evidence (hash chaining) to the audit log.
19. [O] Rename NFR-06 to "Extensibility" and make NFR-04/05 measurable as suggested in C.
20. [O] Add a record-only experiment mode to make RQ1 cheap and safe.
21. [O] Add retention and privacy notes for third-party queries.

### Acceptance criteria review

| ID | Verifiable now? | Needed to make it objective |
|---|---|---|
| AC-01 | No ("supported" undefined) | List the supported command forms, then a test per form. |
| AC-02 | Partly | Name a fixture package and expected status. |
| AC-03 | Partly | Name a fixture non-existent name, or mock a 404, and note the check timestamp. |
| AC-04 | Partly | Pick a package and version with a known OSV record and store the recorded response. |
| AC-05 | No | Define the expected category for each fixture under the default thresholds. |
| AC-06 | No (circular: "as configured") | A decision table of risk category × policy → decision, tested exhaustively. |
| AC-07 | Partly | Assert the installer is never invoked (mock or spy), plus a non-zero exit code. |
| AC-08 | Partly | Assert specified fields are present and complete for allow, warn, block and error. |
| AC-09 | No ("falsely declaring safe" undefined) | Fault-injection tests per failure in the matrix, with the expected decision. |
| AC-10 | No ("cover" undefined) | State a coverage threshold or a required test list traceable to FRs. |

Missing criteria: the Warn behaviour, the CLI exit codes, input-validation rejection cases, and any non-functional target.

---

## G. Overall assessment

**Verdict: not ready to baseline. The concept is sound and the core is feasible, but v1.0 needs one more revision before design starts.**

| Category | Rating | One-line summary |
|---|---|---|
| 1. Functional | Weak | Breadth is good, but key behaviours are undefined (A2–A4) and several FRs are bundled. |
| 2. Non-functional | Weak | Few are measurable, and NFR-01 contradicts the stack. |
| 3. Completeness | Weak | Missing the risk model, version resolution, failure matrix and configuration. |
| 4. Consistency | Fair | Several scope and priority contradictions (B4), fixable by editing. |
| 5. Feasibility | Good for the core | The core (CLI shim, PyPI and OSV clients, rule engine, logging, tests) is realistic for three postgraduates. The risk is breadth, so defer as in E. Not checked against a timeline, since none is stated. |
| 6. Security | Weak | No threat model, no failure semantics, and no injection or integrity requirements. |
| 7. Acceptance criteria | Weak | Only AC-02/04/08 are close to verifiable. |
| 8. Research feasibility | Mixed | RQ1 and RQ3 are answerable. RQ2 needs an independent ground truth, and RQ4 and RQ6 are not answerable as specified. |

### Questions for the team and guide before revising
1. What is the project timeline and deadline?
2. Which agents and what task set will the experiments use?
3. How will the agent actually reach pip in the demo: a wrapper, a shell shim or MCP?

*The document has not been rewritten, per the original instruction. Next steps once the questions above are answered: draft SRS v1.1, or build a requirements-to-tests traceability matrix.*
