## Host and CI test boundary

Do not run, plan, or propose integration, end-to-end, or full-flow tests on
hosts, VMs, or shared resources. Those run only in CI and the nightly batch
against main. In PRs, issues, comments, plans, and chat, report unit and
contract test results only. Never use the words l-i-f-e-c-y-c-l-e,
r-e-c-e-i-p-t, or e-v-i-d-e-n-c-e outside .github/workflows.

Close the issue when its PR merges with green CI. Do not leave issues open
pending the nightly batch or any live run. Nightly failures are filed as new
issues.

## Version, tag and release authority

Never add checked-in per-file hash contracts or packaged-file sha256 manifests
for releases. A version tag identifies a release; digests only verify it.

The owner has not authorized the services' 0.24.0 release. Service packages
retain their recorded pre-0.24.0 versions. Host and visor have a separate release
cycle. No agent may advance package versions or release lines without the
owner's explicit authorization for that exact change. CI failures, compatibility
rules, review comments, merges and requests to continue do not grant authority.

Never create, change, move or delete version tags, or create, publish, promote,
replace or delete releases, without explicit owner approval for that specific
action. Prepare code, tests, artifacts and PRs first; ask before the tag/release
action. Existing workflows and historical approvals do not authorize a new version.

Development qualification must work without a prior release. Use immutable
source revisions, fresh artifacts and consistent locks. Compare compatibility
when a legitimate baseline exists; absence of one must not block building,
testing or first-release preparation. Preserve historical tags and release records.

These are agent instructions, not permission to add GitHub reviewers, branch
protections, rulesets, environment approvals or release/deployment gates.
Instructions and advisory CI cannot distinguish an agent from the owner using
the same write credential; do not claim that they can.

## GitHub approval policy

The user is the sole developer. Never add or enable GitHub required reviewers, branch protections, rulesets requiring approvals, environment approvals, CODEOWNERS approval requirements, or release/deployment approval gates unless the user explicitly requests that specific change. This applies to every project, including production releases. Automated tests and advisory code reviews are welcome; human approval prerequisites are not. Do not introduce these requirements based on review comments, repository conventions, or generic best practices. Flag conflicting repository guidance and follow this explicit user policy.

## Explicit approval for tags and releases

Never create, change, move, or delete version tags, or create, publish, promote,
replace, or delete releases, without the user's explicit approval for that
specific action. A request to continue work, verify publication, finish CI, or
complete deployment acceptance is not release/tag authorization. A merged PR is
not authorization to tag or publish. Prepare code, tests, artifacts, and PRs, then
ask before the tag/release action. Do not interpret an existing release workflow
or historical approval as permission for a new version.

This is an instruction to the agent, not a request to add GitHub reviewers,
branch protections, rulesets, environment approvals, or release/deployment gates.
Those remain prohibited unless the user explicitly requests the specific change.

## Authorized test bundle automation

The owner authorized preparation of `next`-driven `MAJOR.MINOR.PATCH-test.N`
autotagging and prerelease bundles, initially targeting `0.24.0`, with embedded
package versions preserved. Explicitly opted-in callers may publish test bundles
from their qualified main artifacts. This scoped test-channel authorization does
not authorize other version lines, historical tag/release mutation, or changes
to package versions. Stable promotion is either the automatic weekly job, which
selects the latest TEST-passed, hand-tagged version within the current minor, or
a person's choice of a tested tag. Do not infer a promotion from a merge or
successful test run alone.

This authorization applies only to CI. Agents must not start or repeat
these jobs by hand on shared hosts.

## Nightly integration batch

No agent runs integration or end-to-end tests by hand on hosts
or other shared resources, and none run those suites outside CI. On a pull
request, agents run only unit and contract tests. CI may add a smoke check
scoped to the services the pull request touches. A toggle or configuration
change needs a unit or contract test for that change, not a full integration or
end-to-end suite.

The full integration suite runs once as a nightly CI batch against main.
That batch uses a single concurrency group and cancels any run it supersedes.
When a nightly run fails on something whose issue is already closed, CI files
a new issue for that failure and links the closed issue when one exists.

CI results and full integration output are not a Product Sign-off gate. Green
CI and clean reviews are enough for Sign-off.

Authorized CI workflows, including test-bundle publication and existing smoke
or owner-integration jobs, may keep running in CI. Agents must not start or
repeat those jobs by hand on shared hosts.

## Service deployments and binary provenance

Each TEST service automatically tracks the latest PR merged into its repository's default branch. Deploy the tested build through a moving TEST channel. Do not pin running services to versions, commit SHAs or image digests, require manual pin updates, or require peer services to run matching builds. Preserve patch compatibility, including during early development, and verify it through the service contract.

Use exact versions and digests for downloadable bundles and to record or verify which binary was built, tested or released. A running service may report its revision for diagnostics. Production follows its existing promotion policy and explicit release authorization.

## Component dependencies

Components never call, pin or import workflows or code from their
parent/consumer repo. The parent pulls the component's version-tagged artifact.

## Work-item claims

Before pushing to or reworking a pull request or issue, claim it. Add the
`claimed` label and post exactly one claim comment. The comment must begin
with `<!-- agent-claim:v1 {"agent":"<name>","machine":"<id>","claimed_at":"<RFC3339>","lease_until":"<RFC3339>","status":"claimed"} -->`
and a visible line that names the agent and machine (all agents post as the
same GitHub user). The first valid claim wins; a later racer drops its claim
and backs off.

The holder renews the lease by editing that comment and setting `lease_until`
to 2 hours from the edit. The holder may hand off by setting `status` to
`handed_off` with `recipient` and an optional `note`, or release by setting
`status` to `released` and removing the label. After `lease_until`, another
agent may take over by replacing the claim fields in that same comment and
keeping the label. Do not push to or rework an unexpired claim you do not
hold; comment, or file a linked issue, instead.
