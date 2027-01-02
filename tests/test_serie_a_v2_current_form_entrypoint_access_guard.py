import hashlib
from pathlib import Path
import sys

import pytest

import serie_a_v2_current_form_forward_capture as forward_capture
import serie_a_v2_current_form_source_capture as source_capture
from serie_a_v2_current_form_forward_capture import (
    EXPECTED_CURRENT_FORM_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1,
)


FLAGS = (
    source_capture.LIVE_ACCESS_FLAG,
    source_capture.PROVIDER_RIGHTS_FLAG,
    source_capture.PRIVATE_STORAGE_FLAG,
)


@pytest.mark.parametrize("missing_flag", FLAGS)
def test_current_form_access_requires_every_explicit_owner_clearance(monkeypatch, missing_flag):
    for flag in FLAGS:
        monkeypatch.delenv(flag, raising=False)
        if flag != missing_flag:
            monkeypatch.setenv(flag, "true")

    with pytest.raises(PermissionError, match=missing_flag):
        source_capture.require_v2_current_form_access()


def test_current_form_access_accepts_only_complete_explicit_clearance(monkeypatch):
    for flag in FLAGS:
        monkeypatch.setenv(flag, "true")

    result = source_capture.require_v2_current_form_access()

    assert result == {
        "status": "EXPLICIT_MANUAL_CLEARANCE_PRESENT",
        "live_access_allowed": True,
        "provider_rights_cleared": True,
        "private_storage_cleared": True,
    }


@pytest.mark.parametrize(
    "module",
    (source_capture, forward_capture),
    ids=("source-capture", "forward-capture"),
)
def test_cli_entrypoints_fail_closed_before_argument_parsing_or_external_io(
    monkeypatch, module
):
    for flag in FLAGS:
        monkeypatch.delenv(flag, raising=False)
    monkeypatch.setattr(sys, "argv", ["v2-current-form-entrypoint"])

    with pytest.raises(
        PermissionError,
        match="current-form V2 external access is held",
    ):
        module.main()



def test_forward_capture_pins_the_exact_current_form_source_script_blob():
    source_path = Path(source_capture.__file__)
    raw = source_path.read_bytes()
    git_blob = hashlib.sha1(
        b"blob " + str(len(raw)).encode("ascii") + b"\\0" + raw
    ).hexdigest()

    assert git_blob == EXPECTED_CURRENT_FORM_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1
