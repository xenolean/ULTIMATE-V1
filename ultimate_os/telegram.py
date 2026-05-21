from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib import parse, request
from .config import Config


TELEGRAM_LIMIT = 3900


def configured(cfg: Config) -> bool:
    return bool(cfg.telegram_bot_token and cfg.telegram_chat_id)


def send_message(cfg: Config, text: str, dry_run: bool = False) -> tuple[bool, str]:
    if dry_run:
        return True, f"DRY RUN telegram message chars={len(text)}"
    if not configured(cfg):
        return False, "missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID"
    ok = True
    notes = []
    for chunk in _chunks(text):
        sent, note = _post_message(cfg, chunk)
        ok = ok and sent
        notes.append(note)
    return ok, "; ".join(notes)


def send_file(cfg: Config, path: str | Path, caption: str = "", dry_run: bool = False) -> tuple[bool, str]:
    file_path = Path(path)
    if dry_run:
        return True, f"DRY RUN telegram document path={file_path} bytes={file_path.stat().st_size if file_path.exists() else 0}"
    if not configured(cfg):
        return False, "missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID"
    if not file_path.exists():
        return False, f"file not found: {file_path}"
    boundary = "----UltimateTradingOSBoundary"
    body = _multipart_body(cfg.telegram_chat_id, file_path, caption, boundary)
    url = f"https://api.telegram.org/bot{cfg.telegram_bot_token}/sendDocument"
    req = request.Request(url, data=body, method="POST", headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with request.urlopen(req, timeout=20) as response:
            return response.status == 200, response.read().decode("utf-8", errors="replace")[:500]
    except Exception as exc:
        return False, str(exc)


def send_trading_report(cfg: Config, report_text: str, report_path: str | Path | None = None,
                        dry_run: bool = False) -> tuple[bool, str]:
    header = "ULTIMATE TRADING OS REPORT DELIVERY\n" + "=" * 40 + "\n"
    ok_msg, note_msg = send_message(cfg, header + _short_report(report_text), dry_run)
    if report_path:
        ok_file, note_file = send_file(cfg, report_path, "Full Ultimate Trading OS report", dry_run)
        return ok_msg and ok_file, f"message={note_msg}; file={note_file}"
    return ok_msg, note_msg


def latest_report_summary(path: str | Path = "outputs/reports/latest_report.txt") -> str:
    report = Path(path)
    if not report.exists():
        return "No latest report exists yet. Run main.py with --write-report first."
    return report.read_text(encoding="utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Telegram delivery for Ultimate Trading OS reports")
    parser.add_argument("--send-latest", action="store_true", help="Send outputs/reports/latest_report.txt")
    parser.add_argument("--path", default="outputs/reports/latest_report.txt")
    parser.add_argument("--message", default="")
    parser.add_argument("--test", action="store_true", help="Send a small test message")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be sent without network")
    args = parser.parse_args(argv)
    cfg = Config.load()
    if args.test:
        ok, note = send_message(cfg, "Ultimate Trading OS Telegram test message.", args.dry_run)
    elif args.message:
        ok, note = send_message(cfg, args.message, args.dry_run)
    elif args.send_latest:
        text = latest_report_summary(args.path)
        ok, note = send_trading_report(cfg, text, args.path, args.dry_run)
    else:
        ok, note = send_message(cfg, latest_report_summary(args.path), True)
    print(f"Telegram status: {'OK' if ok else 'FAILED'}")
    print(note)
    return 0 if ok else 1


def _chunks(text: str) -> list[str]:
    return [text[i:i + TELEGRAM_LIMIT] for i in range(0, len(text), TELEGRAM_LIMIT)] or [""]


def _post_message(cfg: Config, text: str) -> tuple[bool, str]:
    url = f"https://api.telegram.org/bot{cfg.telegram_bot_token}/sendMessage"
    payload = parse.urlencode({"chat_id": cfg.telegram_chat_id, "text": text}).encode("utf-8")
    req = request.Request(url, data=payload, method="POST")
    try:
        with request.urlopen(req, timeout=20) as response:
            return response.status == 200, response.read().decode("utf-8", errors="replace")[:500]
    except Exception as exc:
        return False, str(exc)


def _short_report(report_text: str) -> str:
    wanted = []
    keep = False
    for line in report_text.splitlines():
        if line in {"RUN AUDIT", "ACCOUNTING INTEGRITY AUDIT", "STATISTICAL VALIDITY",
                    "ALPHA PROOF GATE", "QUANT VERDICT FLAGS", "PLAIN ENGLISH SUMMARY"}:
            keep = True
            wanted.append("\n" + line)
            continue
        if line.isupper() and len(line) > 5:
            keep = False
        if keep:
            wanted.append(line)
    text = "\n".join(wanted).strip()
    return text[:TELEGRAM_LIMIT] if text else report_text[:TELEGRAM_LIMIT]


def _multipart_body(chat_id: str, file_path: Path, caption: str, boundary: str) -> bytes:
    parts: list[bytes] = []
    fields = {"chat_id": chat_id, "caption": caption}
    for key, value in fields.items():
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n".encode())
    header = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; "
        f"filename=\"{file_path.name}\"\r\nContent-Type: text/plain\r\n\r\n"
    ).encode()
    parts.append(header + file_path.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts)


def json_event(event_type: str, payload: dict[str, object]) -> str:
    return json.dumps({"event_type": event_type, "payload": payload}, indent=2, default=str)
