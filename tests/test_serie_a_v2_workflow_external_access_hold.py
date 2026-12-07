"""Static contract tests for the temporary V2 live-access hold.

The current public main must not keep downloading provider CSVs, reading quote
snapshots, or publishing source archives while provider rights and private
artifact storage are unresolved. The workflows keep their offline tests and
existing schedules; live access is held and artifacts publish only after successful runs.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
FLAG = "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"
LIVE_GATE = "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true'"
UPLOAD_GATE = "success()"

WORKFLOWS = {
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml": {
        "Verify provider rights and private archive storage before any live access": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Check shared public-source download budget": {
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Recheck provider rights and private archive storage before any source artifact upload": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "cron": "13 6 * * *",
        "live": (
            "Verify provider rights and private archive storage before any live access",
            "Check shared public-source download budget",
            "Fetch and SHA-archive pre-freeze public source only (no quotes or inference)",
            "Recheck provider rights and private archive storage before any source artifact upload",
        ),
        "uploads": (
            "Upload shared public-source download attempt marker",
            "Archive source-only manifest and exact public CSV bytes for provenance",
        ),
        "upload": "Archive source-only manifest and exact public CSV bytes for provenance",
    },
    ".github/workflows/serie-a-v2-forward-preview.yml": {
        "Verify provider rights and private archive storage before any live access": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Recheck provider rights and private archive storage before any source artifact upload": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "cron": "8 8 * * *",
        "live": (
            "Verify provider rights and private archive storage before any live access",
            "Attest original historical source ZIP from real GitHub Actions (no quotes read)",
            "Generate actual original frozen V2 source-verified read-only preview",
            "Recheck provider rights and private archive storage before any source artifact upload",
        ),
        "uploads": ("Save immutable original V2 predictions and exact older source bytes",),
        "upload": "Save immutable original V2 predictions and exact older source bytes",
    },
    ".github/workflows/serie-a-v2-current-form-source-capture.yml": {
        "Verify provider rights and private archive storage before any live access": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Check shared public-source download budget": {
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Capture frozen historical seasons plus gated current-form source": {
            "SUPABASE_URL": "${{ secrets.SUPABASE_URL }}",
            "SUPABASE_KEY": "${{ secrets.SUPABASE_KEY }}",
        },
        "Recheck provider rights and private archive storage before any source artifact upload": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "cron": "50 5 * * *",
        "live": (
            "Verify provider rights and private archive storage before any live access",
            "Check shared public-source download budget",
            "Capture frozen historical seasons plus gated current-form source",
            "Recheck provider rights and private archive storage before any source artifact upload",
        ),
        "uploads": (
            "Upload shared public-source download attempt marker",
            "Archive source bytes and gate manifest for future quotes only",
        ),
        "upload": "Archive source bytes and gate manifest for future quotes only",
    },
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml": {
        "Verify provider rights and private archive storage before any live access": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Recheck provider rights and private archive storage before any source artifact upload": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "cron": "18 8 * * *",
        "live": (
            "Verify provider rights and private archive storage before any live access",
            "Generate read-only current-form V2 shadow from already saved quotes",
            "Recheck provider rights and private archive storage before any source artifact upload",
        ),
        "uploads": ("Archive pre-kickoff V2 shadow and exact source ZIPs",),
        "upload": "Archive pre-kickoff V2 shadow and exact source ZIPs",
    },
    ".github/workflows/recover-market-anchor-v2-candidate.yml": {
        "cron": None,
        "live": (
            "Verify provider rights and private archive storage before any live access",
            "Rebuild September candidate from fixed 2016-2026 training input only",
            "Prove frozen checksum, immutable recipe and research-only status",
            "Recheck provider rights and private archive storage before any source artifact upload",
        ),
        "uploads": ("Archive recovered frozen V2 research candidate",),
        "upload": "Archive recovered frozen V2 research candidate",
    },
    ".github/workflows/market-anchor-1x2-v2-prospective-evaluation.yml": {
        "cron": None,
        "live": (
            "Verify source-before-quote artifacts and evaluate only after the frozen gate",
        ),
        "uploads": ("Archive metrics-only research report",),
        "upload": "Archive metrics-only research report",
    },
}



def _workflow(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def _step_block(text: str, name: str) -> str:
    lines = text.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if line == f"      - name: {name}"),
        None,
    )
    assert start is not None, f"workflow step missing: {name}"
    end = next(
        (
            i
            for i in range(start + 1, len(lines))
            if lines[i].startswith("      - name: ")
            or lines[i].startswith("      - uses: ")
        ),
        len(lines),
    )
    return "\n".join(lines[start:end])


def _upload_names(spec: dict) -> tuple[str, ...]:
    return tuple(spec.get("uploads", (spec["upload"],)))


def _condition_line(block: str) -> str | None:
    conditions = [
        line.strip()
        for line in block.splitlines()
        if line.strip().startswith("if:")
    ]
    return conditions[0] if len(conditions) == 1 else None


def _has_live_gate(block: str) -> bool:
    condition = _condition_line(block)
    return condition is not None and LIVE_GATE in condition


def _has_upload_gate(block: str) -> bool:
    condition = _condition_line(block)
    return (
        condition is not None
        and LIVE_GATE in condition
        and UPLOAD_GATE in condition
    )


def test_all_live_v2_workflows_default_to_external_access_disabled():
    for path in WORKFLOWS:
        text = _workflow(path)
        assert f'env:\n  {FLAG}: "false"' in text, (
            f"{path} must default to a workflow-level fail-closed flag"
        )


def test_live_steps_and_public_artifact_uploads_are_gated():
    for path, spec in WORKFLOWS.items():
        text = _workflow(path)
        for name in spec["live"]:
            block = _step_block(text, name)
            assert _has_live_gate(block), (
                f"{path}: live step must have exactly one fail-closed condition: {name}"
            )
        for upload_name in _upload_names(spec):
            upload = _step_block(text, upload_name)
            assert _has_upload_gate(upload), (
                f"{path}: artifact publication must have exactly one fail-closed condition: {upload_name}"
            )


def test_failed_live_steps_cannot_publish_partial_artifacts():
    for path, spec in WORKFLOWS.items():
        for upload_name in _upload_names(spec):
            upload = _step_block(_workflow(path), upload_name)
            assert "success()" in upload, (
                f"{path}: artifact upload must require successful preceding live steps: {upload_name}"
            )
            assert "always()" not in upload, (
                f"{path}: failed live steps must never publish partial source/report artifacts: {upload_name}"
            )


def test_existing_daily_schedules_are_preserved():
    for path, spec in WORKFLOWS.items():
        text = _workflow(path)
        if spec["cron"] is None:
            continue
        assert f'cron: "{spec["cron"]}"' in text, (
            f"{path}: existing schedule changed"
        )


def _job_env_block(text: str) -> str:
    lines = text.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if line == "    env:"),
        None,
    )
    assert start is not None, "job-level env block missing"
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i] == "    steps:"),
        None,
    )
    assert end is not None, "job-level steps block missing"
    return "\n".join(lines[start:end])


CREDENTIAL_BINDINGS = {
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml": {
        "Verify provider rights and private archive storage before any live access": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Check shared public-source download budget": {
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Recheck provider rights and private archive storage before any source artifact upload": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
    },
    ".github/workflows/serie-a-v2-forward-preview.yml": {
        "Attest original historical source ZIP from real GitHub Actions (no quotes read)": {
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Generate actual original frozen V2 source-verified read-only preview": {
            "SUPABASE_URL": "${{ secrets.SUPABASE_URL }}",
            "SUPABASE_KEY": "${{ secrets.SUPABASE_KEY }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
    },
    ".github/workflows/serie-a-v2-current-form-source-capture.yml": {
        "Verify provider rights and private archive storage before any live access": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Check shared public-source download budget": {
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Capture frozen historical seasons plus gated current-form source": {
            "SUPABASE_URL": "${{ secrets.SUPABASE_URL }}",
            "SUPABASE_KEY": "${{ secrets.SUPABASE_KEY }}",
        },
        "Recheck provider rights and private archive storage before any source artifact upload": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
    },
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml": {
        "Generate read-only current-form V2 shadow from already saved quotes": {
            "SUPABASE_URL": "${{ secrets.SUPABASE_URL }}",
            "SUPABASE_KEY": "${{ secrets.SUPABASE_KEY }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
    },
    ".github/workflows/recover-market-anchor-v2-candidate.yml": {
        "Verify provider rights and private archive storage before any live access": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
        "Recheck provider rights and private archive storage before any source artifact upload": {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
    },
    ".github/workflows/market-anchor-1x2-v2-prospective-evaluation.yml": {
        "Verify source-before-quote artifacts and evaluate only after the frozen gate": {
            "SUPABASE_URL": "${{ secrets.SUPABASE_URL }}",
            "SUPABASE_KEY": "${{ secrets.SUPABASE_KEY }}",
            "GITHUB_TOKEN": "${{ github.token }}",
        },
    },
}


def test_live_credentials_are_not_exposed_to_offline_steps():
    forbidden_job_credentials = (
        "SUPABASE_URL:",
        "SUPABASE_KEY:",
        "GITHUB_TOKEN:",
        "API_FOOTBALL_KEY:",
    )
    for path, step_bindings in CREDENTIAL_BINDINGS.items():
        text = _workflow(path)
        job_env = _job_env_block(text)
        for binding in forbidden_job_credentials:
            assert binding not in job_env, (
                f"{path}: credential {binding} must not be present in job-level env"
            )
        for step_name, bindings in step_bindings.items():
            block = _step_block(text, step_name)
            assert _has_live_gate(block), (
                f"{path}: credential-bearing step must remain fail-closed: {step_name}"
            )
            assert "        env:" in block, (
                f"{path}: live credentials must be step-scoped: {step_name}"
            )
            for name, value in bindings.items():
                assert f"{name}: {value}" in block, (
                    f"{path}: {name} must be scoped only to {step_name}"
                )


def test_live_access_hold_cannot_be_overridden_at_job_or_step_scope():
    for path in WORKFLOWS:
        text = _workflow(path)
        definitions = [
            line
            for line in text.splitlines()
            if line.lstrip().startswith(f"{FLAG}:")
        ]
        assert definitions == [f'  {FLAG}: "false"'], (
            f"{path}: the fail-closed flag must have exactly one workflow-level "
            "definition and must not be overridden by job/step env"
        )


def test_every_artifact_upload_in_live_workflows_is_gated():
    for path in WORKFLOWS:
        uploads = [
            (name, block)
            for name, block in _workflow_step_blocks(_workflow(path))
            if "uses: actions/upload-artifact@" in block
        ]
        assert uploads, f"{path}: expected at least one artifact upload"
        for name, block in uploads:
            assert _has_upload_gate(block), (
                f"{path}: every artifact upload must be gated: {name}"
            )


def test_candidate_recovery_cannot_download_or_publish_until_source_clearance():
    path = ".github/workflows/recover-market-anchor-v2-candidate.yml"
    text = _workflow(path)
    assert f'env:\n  {FLAG}: "false"' in text
    assert "workflow_dispatch:" in text
    assert "pytest -q tests/test_market_anchor_v2_saved_cohort_replay.py" not in text
    assert "py_compile market_anchor_v2_saved_cohort_replay.py" not in text
    rebuild = _step_block(text, "Rebuild September candidate from fixed 2016-2026 training input only")
    assert _has_live_gate(rebuild)
    proof = _step_block(text, "Prove frozen checksum, immutable recipe and research-only status")
    assert _has_live_gate(proof)
    upload = _step_block(text, "Archive recovered frozen V2 research candidate")
    assert _has_upload_gate(upload)
    assert "--restore-candidate-only" in rebuild
    assert "--save-research-candidate" in rebuild


EXTERNAL_IO_MARKERS = (
    # GitHub artifact transfers can read or publish research/source archives
    # without binding Supabase credentials or invoking a known V2 script.
    "actions/download-artifact@",
    "actions/upload-artifact@",
    # GitHub cache and Pages artifacts are also persistent repository storage.
    "actions/cache@",
    "actions/cache/restore@",
    "actions/cache/save@",
    "actions/upload-pages-artifact@",
    "actions/deploy-pages@",
    # Inline Octokit scripts and gh CLI artifact/release commands can access GitHub data
    # without spelling a token binding or invoking a known V2 Python script.
    "actions/github-script@",
    "gh run download",
    "gh release download",
    "gh release upload ",
    "gh api -x post ",
    "gh api --method post ",
    "gh api -x put ",
    "gh api --method put ",
    "gh api -x patch ",
    "gh api --method patch ",
    "git clone ",
    "git push ",
    "git lfs push",
    # GitHub API access can discover/download public artifacts directly.
    "secrets.GITHUB_TOKEN",
    "${{ github.token }}",
    "GITHUB_TOKEN:",
    "gh api ",
    # Direct HTTP clients/commands are also external data access paths.
    "requests.get(",
    "requests.post(",
    "httpx.",
    "aiohttp",
    "urllib3.",
    "http.client",
    "urllib.request",
    "curl ",
    "curl -t ",
    "curl --upload-file ",
    "curl -x put ",
    "curl -x post ",
    "curl -x patch ",
    "curl --request put ",
    "curl --request post ",
    "curl --request patch ",
    "wget ",
    "wget --method=put ",
    "wget --method=post ",
    "fetch(",
    "axios.",
    # Alternate runtimes can perform the same network/artifact access without
    # importing a Python HTTP client or spelling curl/wget.
    "node ",
    "nodejs ",
    "npx ",
    "deno ",
    "bun ",
    "ruby ",
    "perl ",
    "pwsh ",
    "powershell ",
    "invoke-webrequest",
    "invoke-restmethod",
    # Common object-store / repository-data transfer commands.
    "aws s3 cp ",
    "aws s3 sync ",
    "aws s3api put-object",
    "gsutil cp ",
    "gsutil rsync ",
    "az storage blob download",
    "az storage blob upload",
    "az storage blob upload-batch",
    "rclone copy ",
    "rclone copyto ",
    "rclone sync ",
    "git lfs pull",
    "docker push ",
    "twine upload ",
    "npm publish",
    # Raw sockets and remote-copy tools can transfer source data without HTTP clients.
    "nc ",
    "netcat ",
    "ncat ",
    "socat ",
    "telnet ",
    "openssl s_client",
    "ssh ",
    "scp ",
    "sftp ",
    "rsync ",
    "ftp ",
    "/dev/tcp/",
    "/dev/udp/",
    "git fetch https://",
    "git fetch git://",
    "git fetch ssh://",
    "git fetch git@",
    "git pull https://",
    "git pull git://",
    "git pull ssh://",
    "git pull git@",
    "git archive --remote",
    "docker pull ",
    "podman pull ",
    "azcopy copy ",
    "s3cmd get ",
    "s3cmd put ",
    "oras pull ",
    "crane pull ",
    # Other runtimes and shell/container launchers can perform network I/O.
    "go run ",
    "go test ",
    "cargo run ",
    "cargo test ",
    "rustc ",
    "java -jar ",
    "jshell ",
    "php ",
    "Rscript ",
    "julia ",
    "swift ",
    "dotnet ",
    "lua ",
    "luajit ",
    "bash ",
    "sh ",
    "zsh ",
    "fish ",
    "docker run ",
    "podman run ",
    "nerdctl run ",
    "ctr run ",
    "buildah run ",
)


def _has_external_io(text: str) -> bool:
    normalized = text.lower()
    return any(marker.lower() in normalized for marker in EXTERNAL_IO_MARKERS)


# Only these actions are allowed in offline validation steps. Artifact uploads
# remain allowed solely in their separately named, gated upload step.
OFFLINE_ACTIONS = {
    "actions/checkout@v4",
    "actions/setup-python@v5",
    "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683",
    "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065",
}


def _action_refs(block: str) -> list[str]:
    """Return all top-level uses references in a workflow or individual step."""
    actions = []
    for line in block.splitlines():
        match = re.match(r"^      - uses:\s*(\S+)", line)
        if match is None:
            match = re.match(r"^        uses:\s*(\S+)", line)
        if match is None:
            match = re.match(r"^    uses:\s*(\S+)", line)
        if match is not None:
            actions.append(match.group(1).strip('"').strip("'").lower())
    return actions


def _has_unapproved_action(block: str) -> bool:
    return any(action not in OFFLINE_ACTIONS for action in _action_refs(block))


ORIGINAL_V2_REFERENCE_MARKERS = (
    "serie_a_v2_",
    "serie-a-v2",
    "market_anchor_v2_",
    # The original model's canonical module family includes the 1X2 token.
    # The hyphenated workflow identity is also used by its validation workflow.
    "market_anchor_1x2_v2_",
    "market-anchor-1x2-v2",
)
ORIGINAL_V2_LIVE_SCRIPT_MARKERS = (
    "python serie_a_v2_current_form_source_capture.py",
    "python serie_a_v2_current_form_forward_capture.py",
    "python serie_a_v2_forward_capture.py",
    "python serie_a_v2_attest_real_source.py",
    "python market_anchor_v2_saved_cohort_replay.py",
    "python market_anchor_1x2_v2_",
    "python -m market_anchor_1x2_v2_",
)


def _has_non_test_python_entrypoint(text: str) -> bool:
    """Treat arbitrary Python execution in an original-V2 workflow as live-capable.

    Only dependency installation, compilation and pytest are offline workflow
    commands. A new helper script can perform network I/O without spelling an
    HTTP client or credential in the YAML, so it must not escape the inventory.
    """
    import re

    for line in text.splitlines():
        command = line.strip()
        if not command or command.startswith("#"):
            continue
        invocation = re.search(r"\bpython(?:3(?:\.\d+)?)?\s+", command)
        if invocation is None:
            continue
        command = command[invocation.start():]
        if re.match(
            r"^python(?:3(?:\.\d+)?)?\s+-m\s+(?:pip|pytest|py_compile)\b",
            command,
        ):
            continue
        return True
    return False


def _is_original_v2_live_workflow(text: str, workflow_path: str = "") -> bool:
    reference_surface = f"{text} {workflow_path}".lower()
    has_v2_reference = any(
        marker in reference_surface for marker in ORIGINAL_V2_REFERENCE_MARKERS
    )
    workflow_name = next(
        (
            line.split(":", 1)[1].strip().strip("\\\"'").lower()
            for line in text.splitlines()
            if line.strip().lower().startswith("name:")
        ),
        "",
    )
    identity = f"{workflow_name} {workflow_path.lower()}"
    has_v2_workflow_identity = any(
        marker in identity
        for marker in (
            "serie a v2",
            "serie-a-v2",
            "serie_a_v2",
            "market-anchor-v2",
            "market_anchor_v2",
            "market-anchor-1x2-v2",
            "market_anchor_1x2_v2",
        )
    )
    has_live_access = (
        "secrets.SUPABASE_URL" in text
        or "secrets.SUPABASE_KEY" in text
        or _has_unapproved_action(text)
        or any(marker in text for marker in ORIGINAL_V2_LIVE_SCRIPT_MARKERS)
        or (
            has_v2_reference
            and has_v2_workflow_identity
            and (
                _has_external_io(text)
                or _has_non_test_python_entrypoint(text)
            )
        )
    )
    return has_v2_reference and has_live_access


def test_external_io_inventory_recognizes_common_artifact_and_network_paths():
    examples = (
        "uses: actions/download-artifact@v4",
        "uses: actions/upload-artifact@v4",
        "GITHUB_TOKEN: ${{ github.token }}",
        "run: gh api repos/MaksimBlud/football-ai/actions/artifacts",
        "run: curl https://example.invalid/source.csv",
        "run: wget https://example.invalid/source.csv",
        "python -c 'requests.get(url)'",
        "python -c 'urllib.request.urlopen(url)'",
    )
    assert all(_has_external_io(example) for example in examples)
    assert _has_external_io(
        "secrets.GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}"
    )


def test_external_io_inventory_recognizes_github_script_and_cli_download_paths():
    examples = (
        "uses: actions/github-script@v7\\nwith:\\n  script: await github.rest.actions.listArtifactsForRepo(...)",
        "run: gh run download 123456789",
        "run: gh release download v2.0.0",
        "run: git clone https://example.invalid/source.git",
    )
    assert all(_has_external_io(example) for example in examples)
    assert _is_original_v2_live_workflow(
        "name: market-anchor-1x2-v2 source capture\\nuses: actions/github-script@v7"
    )


def test_external_io_inventory_recognizes_repository_storage_and_upload_paths():
    examples = (
        "uses: actions/cache@v4",
        "uses: actions/cache/restore@v4",
        "uses: actions/cache/save@v4",
        "uses: actions/upload-pages-artifact@v3",
        "uses: actions/deploy-pages@v4",
        "run: gh release upload v2.0.0 source.zip",
        "run: gh api -X POST repos/owner/repo/actions/artifacts",
        "run: gh api --method PUT repos/owner/repo/contents/source.csv",
        "run: git push origin main",
        "run: git lfs push origin main",
        "run: curl -T source.csv https://example.invalid/upload",
        "run: curl --upload-file source.csv https://example.invalid/upload",
        "run: curl -X PUT https://example.invalid/upload",
        "run: wget --method=POST https://example.invalid/upload",
        "run: aws s3 sync artifacts/ s3://bucket/",
        "run: aws s3api put-object --bucket bucket --key source.csv",
        "run: gsutil rsync artifacts/ gs://bucket/",
        "run: az storage blob upload --file source.csv",
        "run: rclone copyto source.csv remote:source.csv",
        "run: docker push registry.example.invalid/model:latest",
        "run: twine upload dist/*",
        "run: npm publish",
    )
    assert all(_has_external_io(example) for example in examples)
    assert _is_original_v2_live_workflow(
        "name: market-anchor-1x2-v2 source capture\\nuses: actions/cache@v4"
    )


def test_external_io_inventory_recognizes_alternate_runtimes_and_http_clients():
    examples = (
        "run: node scripts/capture.js",
        "run: npx tsx scripts/capture.ts",
        "run: deno run scripts/capture.ts",
        "run: bun run scripts/capture.ts",
        "run: pwsh -File capture.ps1",
        "run: Invoke-WebRequest https://example.invalid/source.csv",
        "python -c 'httpx.get(url)'",
        "python -c 'aiohttp.ClientSession()'",
        "python -c 'urllib3.PoolManager()'",
        "python -c 'http.client.HTTPSConnection(host)'",
        "python -c 'fetch(url)'",
        "python -c 'axios.get(url)'",
        "run: aws s3 cp s3://bucket/source.csv .",
        "run: gsutil cp gs://bucket/source.csv .",
        "run: git lfs pull",
    )
    assert all(_has_external_io(example) for example in examples)


def test_live_v2_workflow_inventory_cannot_grow_around_the_hold():
    """New V2 live workflows must be added to the explicit fail-closed inventory."""
    workflow_dir = ROOT / ".github" / "workflows"
    discovered = set()
    for path in sorted(
        [*workflow_dir.glob("*.yml"), *workflow_dir.glob("*.yaml")]
    ):
        text = path.read_text(encoding="utf-8")
        relative_path = path.relative_to(ROOT).as_posix()
        if _is_original_v2_live_workflow(text, workflow_path=relative_path):
            discovered.add(relative_path)

    unexpected = discovered - set(WORKFLOWS)
    assert not unexpected, (
        "New V2 live-access workflow(s) bypass the explicit fail-closed "
        f"inventory: {sorted(unexpected)}"
    )



def test_original_market_anchor_1x2_v2_script_cannot_escape_live_workflow_inventory():
    # These original-model entrypoint forms must be recognized even when a new
    # workflow does not mention the older serie_a_v2_ or market_anchor_v2_ names.
    assert _is_original_v2_live_workflow(
        "run: python market_anchor_1x2_v2_forward_capture.py"
    )
    assert _is_original_v2_live_workflow(
        "run: python -m market_anchor_1x2_v2_prospective_runner"
    )


def test_serie_a_v2_workflow_with_unknown_python_helper_is_live_capable():
    # Generic helper names are not exempt just because the workflow only uses
    # the broad serie_a_v2_ family marker rather than the canonical 1X2 token.
    assert _is_original_v2_live_workflow(
        "name: serie_a_v2_source_runner\\nrun: python collect_unlisted_source.py"
    )
    assert _is_original_v2_live_workflow(
        "name: Offline Helper\\nrun: python collect_unlisted_source.py",
        workflow_path=".github/workflows/serie-a-v2-source-capture.yml",
    )


def test_product_validation_with_v2_test_path_is_not_misclassified():
    product = """
name: Product PR Validation
run: |
  python -m pytest -q tests/test_serie_a_v2_dependency_lock_contract.py
"""
    assert not _is_original_v2_live_workflow(
        product,
        workflow_path=".github/workflows/product-pr-validation.yml",
    )


def test_original_market_anchor_1x2_v2_offline_validation_remains_allowed():
    # The existing pull-request-only frozen V2 test workflow compiles the
    # module and runs pytest; neither action is a live source/quote entrypoint.
    assert not _is_original_v2_live_workflow(
        "run: python -m py_compile market_anchor_1x2_v2_shadow.py"
    )
    assert not _is_original_v2_live_workflow(
        "run: pytest -q tests/test_market_anchor_1x2_v2_shadow.py"
    )



def test_hyphenated_original_v2_workflow_with_unknown_python_script_is_live_capable():
    assert _is_original_v2_live_workflow(
        "name: market-anchor-1x2-v2 source capture\nrun: python collect_source.py"
    )


def test_original_v2_pytest_and_compile_workflows_are_not_live_entrypoints():
    offline = """
name: market-anchor-1x2-v2-shadow-validation
run: |
  python -m py_compile market_anchor_1x2_v2_shadow.py
  python -m pytest -q tests/test_market_anchor_1x2_v2_shadow.py
"""
    assert not _is_original_v2_live_workflow(offline)


OFFLINE_PYTHON_STEPS = {
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml": {
        "Verify source access, no paid credentials",
    },
    ".github/workflows/market-anchor-1x2-v2-prospective-evaluation.yml": {
        "Install read-only original V2 evaluator dependencies",
        "Compile and test artifact bridge without live outcomes",
    },
}
SECRET_BINDING_MARKERS = (
    "secrets.SUPABASE_URL",
    "secrets.SUPABASE_KEY",
    "secrets.GITHUB_TOKEN",
    "SUPABASE_URL:",
    "SUPABASE_KEY:",
    "GITHUB_TOKEN:",
    "API_FOOTBALL_KEY:",
)


def _workflow_step_blocks(text: str):
    """Yield every top-level Actions step, including unnamed run/uses steps."""
    lines = text.splitlines()
    starts = [
        index
        for index, line in enumerate(lines)
        if re.match(r"^      -(?:\s|$)", line)
    ]
    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(lines)
        block_lines = lines[start:end]
        header = block_lines[0].strip()
        first_name = re.match(r"^- name:\s*(.*)$", header)
        later_name = next(
            (
                match.group(1).strip()
                for line in block_lines[1:]
                if (match := re.match(r"^        name:\s*(.*)$", line))
            ),
            None,
        )
        name = (
            (first_name.group(1).strip() if first_name else later_name)
            or f"<unnamed step line {start + 1}>"
        )
        yield name, "\n".join(block_lines)


def _unlisted_live_capable_steps(path: str, text: str, spec: dict) -> list[str]:
    """Find external-I/O, credential-bearing, or non-test Python steps outside the allowlist."""
    allowed_live = set(spec["live"])
    allowed_offline_python = OFFLINE_PYTHON_STEPS.get(path, set())
    upload_names = set(_upload_names(spec))
    unlisted = []

    for name, block in _workflow_step_blocks(text):
        has_credentials = any(marker in block for marker in SECRET_BINDING_MARKERS)
        has_external_io = _has_external_io(block)
        has_unapproved_action = _has_unapproved_action(block)
        has_python_entrypoint = _has_non_test_python_entrypoint(block)

        if name in allowed_live:
            if not _has_live_gate(block):
                unlisted.append(f"{name} (missing live gate)")
            continue
        if name in upload_names:
            if not _has_upload_gate(block):
                unlisted.append(f"{name} (missing upload gate)")
            continue
        if name in allowed_offline_python:
            if has_credentials or has_external_io or has_unapproved_action:
                unlisted.append(f"{name} (offline allowlist contains credentials, external I/O, or an unapproved action)")
            continue
        if has_credentials or has_external_io or has_python_entrypoint or has_unapproved_action:
            unlisted.append(name)

    return unlisted


def test_every_live_capable_step_in_existing_v2_workflows_is_explicitly_gated_or_offline():
    """A new step in an already-inventoried workflow must not bypass the named hold."""
    for path, spec in WORKFLOWS.items():
        text = _workflow(path)
        unexpected = _unlisted_live_capable_steps(path, text, spec)
        assert not unexpected, (
            f"{path}: unlisted live-capable step(s) bypass the explicit hold inventory: "
            f"{unexpected}"
        )

        workflow_header = text.split("\njobs:", 1)[0]
        workflow_credentials = [
            marker for marker in SECRET_BINDING_MARKERS if marker in workflow_header
        ]
        assert not workflow_credentials, (
            f"{path}: workflow-level credentials would be inherited by offline steps: "
            f"{workflow_credentials}"
        )


def test_step_inventory_detects_new_network_or_python_entrypoints_in_existing_v2_workflow():
    path = ".github/workflows/serie-a-v2-current-form-source-capture.yml"
    synthetic = """name: Serie A V2 Current-Form Source Capture
jobs:
  capture:
    steps:
      - name: Existing offline tests
        run: python -m pytest -q
      - name: Unexpected unguarded source helper
        run: python collect_source.py
      - name: Unexpected unguarded network call
        run: curl https://example.invalid/source.csv
"""
    assert _unlisted_live_capable_steps(path, synthetic, WORKFLOWS[path]) == [
        "Unexpected unguarded source helper",
        "Unexpected unguarded network call",
    ]


def test_step_inventory_rejects_workflow_level_supabase_credentials():
    path = ".github/workflows/serie-a-v2-current-form-source-capture.yml"
    synthetic = """name: Serie A V2 Current-Form Source Capture
env:
  SUPABASE_URL: ${{ secrets.SUPABASE_URL }}
jobs:
  capture:
    steps:
      - name: Offline tests
        run: python -m pytest -q
"""
    workflow_header = synthetic.split("\njobs:", 1)[0]
    assert any(marker in workflow_header for marker in SECRET_BINDING_MARKERS)

def test_unnamed_steps_and_unapproved_actions_cannot_bypass_the_hold():
    path = ".github/workflows/serie-a-v2-current-form-source-capture.yml"
    synthetic = """name: Serie A V2 Current-Form Source Capture
jobs:
  capture:
    steps:
      - name: Existing offline tests
        run: python -m pytest -q
      - run: python collect_source.py
      - run: curl https://example.invalid/source.csv
      - uses: vendor/unreviewed-source-action@v1
"""
    unexpected = _unlisted_live_capable_steps(path, synthetic, WORKFLOWS[path])
    assert len(unexpected) == 3
    assert all(item.startswith("<unnamed step line ") for item in unexpected)


def test_unknown_action_after_checkout_in_new_v2_workflow_is_live_capable():
    workflow = """name: Serie A V2 Source Helper
jobs:
  capture:
    steps:
      - uses: actions/checkout@v4
      - uses: vendor/unreviewed-source-action@v1
"""
    assert _is_original_v2_live_workflow(
        workflow,
        workflow_path=".github/workflows/serie-a-v2-unreviewed-action.yml",
    )


def test_only_existing_checkout_and_python_setup_actions_are_offline_allowlisted():
    assert not _has_unapproved_action("      - uses: actions/checkout@v4")
    assert not _has_unapproved_action(
        "      - name: Setup Python\n        uses: actions/setup-python@v5"
    )
    assert _has_unapproved_action("      - uses: actions/cache@v4")

def test_unreviewed_reusable_workflow_job_is_live_capable():
    workflow = """name: Serie A V2 Source Helper
jobs:
  capture:
    uses: vendor/collection-workflow/.github/workflows/collect.yml@v1
"""
    assert _is_original_v2_live_workflow(
        workflow,
        workflow_path=".github/workflows/serie-a-v2-reusable-source.yml",
    )


def test_external_io_inventory_recognizes_raw_socket_and_remote_transfer_paths():
    examples = (
        "run: nc -w 5 example.invalid 443",
        "run: netcat -zv example.invalid 443",
        "run: ncat example.invalid 443",
        "run: socat - TCP:example.invalid:443",
        "run: telnet example.invalid 443",
        "run: openssl s_client -connect example.invalid:443",
        "run: bash -c 'exec 3<>/dev/tcp/example.invalid/443'",
        "run: sh -c 'exec 3<>/dev/udp/example.invalid/443'",
        "run: ssh user@example.invalid",
        "run: scp source.csv user@example.invalid:/tmp/",
        "run: sftp user@example.invalid",
        "run: rsync source.csv user@example.invalid:/tmp/",
        "run: ftp example.invalid",
        "run: git fetch https://example.invalid/source.git",
        "run: git pull git://example.invalid/source.git main",
        "run: git fetch ssh://example.invalid/source.git",
        "run: git pull git@example.invalid:source.git main",
        "run: git archive --remote=https://example.invalid/source.git HEAD",
        "run: docker pull registry.example.invalid/source:latest",
        "run: podman pull registry.example.invalid/source:latest",
        "run: azcopy copy source.csv https://example.invalid/container",
        "run: s3cmd get s3://bucket/source.csv .",
        "run: s3cmd put source.csv s3://bucket/source.csv",
        "run: oras pull registry.example.invalid/source:latest",
        "run: crane pull registry.example.invalid/source:latest source.tar",
    )
    assert all(_has_external_io(example) for example in examples)
    assert _is_original_v2_live_workflow(
        "name: market-anchor-1x2-v2 source capture\nrun: nc -w 5 example.invalid 443"
    )
    assert _is_original_v2_live_workflow(
        "name: serie-a-v2 source capture\nrun: bash -c 'exec 3<>/dev/tcp/example.invalid/443'"
    )


def test_external_io_inventory_recognizes_compiled_runtimes_shells_and_containers():
    examples = (
        "run: go run cmd/capture.go",
        "run: go test ./internal/source",
        "run: cargo run --bin source_capture",
        "run: cargo test --all",
        "run: rustc capture.rs && ./capture",
        "run: java -jar source-capture.jar",
        "run: jshell capture.jsh",
        "run: php capture.php",
        "run: Rscript capture.R",
        "run: julia capture.jl",
        "run: swift run SourceCapture",
        "run: dotnet run --project SourceCapture",
        "run: lua capture.lua",
        "run: luajit capture.lua",
        "run: bash capture.sh",
        "run: sh capture.sh",
        "run: zsh capture.zsh",
        "run: fish capture.fish",
        "run: docker run --network host source-capture:latest",
        "run: podman run source-capture:latest",
        "run: nerdctl run source-capture:latest",
        "run: ctr run source-capture:latest capture",
        "run: buildah run source-capture",
    )
    assert all(_has_external_io(example) for example in examples)
    assert _is_original_v2_live_workflow(
        "name: market-anchor-1x2-v2 source capture\nrun: go run cmd/capture.go"
    )
    assert _is_original_v2_live_workflow(
        "name: serie-a-v2 source capture\nrun: docker run source-capture:latest"
    )


PINNED_LIVE_ACTIONS = {
    "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683",
    "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065",
    "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
}


def test_live_v2_workflows_pin_actions_and_disable_checkout_credentials():
    """Live-capable V2 workflows must not persist checkout tokens into later steps."""
    for path in WORKFLOWS:
        text = _workflow(path)
        for action in PINNED_LIVE_ACTIONS:
            assert f"uses: {action}" in text, f"{path}: missing immutable action pin {action}"

        checkout_lines = text.splitlines()
        checkout_index = next(
            (i for i, line in enumerate(checkout_lines)
             if line == "      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"),
            None,
        )
        assert checkout_index is not None, f"{path}: pinned checkout action missing"
        checkout_end = next(
            (i for i in range(checkout_index + 1, len(checkout_lines))
             if checkout_lines[i].startswith("      - ")),
            len(checkout_lines),
        )
        checkout_block = "\n".join(checkout_lines[checkout_index:checkout_end])
        assert "persist-credentials: false" in checkout_block, (
            f"{path}: checkout credentials must not persist into dependency/test steps"
        )
        assert "persist-credentials: true" not in checkout_block

        action_refs = [
            line.strip().split("uses:", 1)[1].strip()
            for line in checkout_lines
            if line.strip().startswith("uses:")
        ]
        for action_ref in action_refs:
            if action_ref.startswith("actions/"):
                assert re.fullmatch(r"actions/[^@]+@[0-9a-f]{40}", action_ref), (
                    f"{path}: mutable or unpinned GitHub Action reference: {action_ref}"
                )



def test_pinned_checkout_and_setup_python_are_offline_allowlisted():
    assert not _has_unapproved_action(
        "      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"
    )
    assert not _has_unapproved_action(
        "      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065"
    )

def test_frozen_v2_shadow_test_workflow_uses_immutable_actions_and_no_persisted_checkout_credentials():
    path = ".github/workflows/serie-a-frozen-v2-shadow-tests.yml"
    text = _workflow(path)
    assert _action_refs(text) == [
        "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683",
        "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065",
    ]
    lines = text.splitlines()
    checkout_index = next(
        (i for i, line in enumerate(lines)
         if line == "      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"),
        None,
    )
    assert checkout_index is not None, "immutable checkout action missing"
    checkout_end = next(
        (i for i in range(checkout_index + 1, len(lines))
         if lines[i].startswith("      - ")),
        len(lines),
    )
    checkout_block = "\\n".join(lines[checkout_index:checkout_end])
    assert "persist-credentials: false" in checkout_block
    assert "persist-credentials: true" not in checkout_block


def test_v2_live_workflows_use_explicit_read_only_permissions():
    """The live-access hold must not accidentally grant write-capable GitHub tokens."""
    allowed_permissions = {"actions", "contents"}

    for path in WORKFLOWS:
        text = _workflow(path)
        lines = text.splitlines()
        starts = [i for i, line in enumerate(lines) if line == "permissions:"]
        assert len(starts) == 1, (
            f"{path}: exactly one explicit top-level permissions block is required"
        )

        start = starts[0]
        end = next(
            (
                i for i in range(start + 1, len(lines))
                if lines[i].strip() and not lines[i].startswith(" ")
            ),
            len(lines),
        )
        entries = [line for line in lines[start + 1:end] if line.strip()]
        assert entries, f"{path}: explicit permissions block must not be empty"

        seen = set()
        for entry in entries:
            match = re.fullmatch(r"  ([a-z-]+): read", entry)
            assert match is not None, (
                f"{path}: only explicit read-only token permissions are allowed: {entry!r}"
            )
            scope = match.group(1)
            assert scope in allowed_permissions, (
                f"{path}: unexpected GitHub token scope {scope!r}"
            )
            assert scope not in seen, f"{path}: duplicate token permission {scope!r}"
            seen.add(scope)

        assert not any(
            re.match(r"^    permissions:", line) for line in lines
        ), f"{path}: job-level permissions must not override the audited workflow scope"

def test_frozen_v2_shadow_workflow_checks_committed_pickle_changes_against_main():
    """The PR guard must inspect committed branch changes, not a clean worktree."""
    path = ".github/workflows/serie-a-frozen-v2-shadow-tests.yml"
    text = _workflow(path)
    lines = text.splitlines()
    checkout_index = next(
        i for i, line in enumerate(lines)
        if line == "      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"
    )
    checkout_end = next(
        (i for i in range(checkout_index + 1, len(lines)) if lines[i].startswith("      - ")),
        len(lines),
    )
    checkout_block = "\\n".join(lines[checkout_index:checkout_end])
    assert "fetch-depth: 0" in checkout_block
    assert "persist-credentials: false" in checkout_block
    assert "git rev-parse --verify 'origin/main^{commit}'" in text
    assert "git diff --name-only origin/main...HEAD -- '*.pkl'" in text
    assert "git diff --exit-code -- '*.pkl'" not in text
