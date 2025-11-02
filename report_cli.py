

#!/usr/bin/env python3
"""
Telegram Report Helper - CLI version

Interactive terminal tool to assemble a report for a Telegram account.
It does NOT send anything to Telegram. It only produces a report .txt you can
send manually via the Telegram app.

Usage:
  python report_cli.py            # interactive prompts
  python report_cli.py --user @badactor --reason "Spam" --desc-file details.txt --attach file1.png file2.log

"""
import argparse
import os
import sys
import time

REASONS = [
    "Spam / Unsolicited messages",
    "Harassment / Hate speech",
    "Impersonation",
    "Scam / Fraud",
    "Child abuse / Exploitation",
    "Other"
]

OUT_DIR = os.path.abspath('.')

# simple ANSI color helpers (works on many terminals)
class c:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    MAG = '\033[95m'


def safe_filename(s):
    return ''.join(c for c in s if c.isalnum() or c in (' ', '-', '_')).rstrip()


def prompt_multiline(prompt='Description (end with a single dot on a line):'):
    print(prompt)
    print('(Enter multiple lines. A single dot "." on a line finishes input)')
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == '.':
            break
        lines.append(line)
    return '\n'.join(lines).strip()


def build_report(username, reason, desc, url, attachments):
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    uname = username if username.startswith('@') else '@' + username
    safe_name = safe_filename(uname + '_' + time.strftime('%Y%m%d_%H%M%S'))
    out_name = safe_name + '.txt'
    out_path = os.path.join(OUT_DIR, out_name)

    report = []
    report.append('Telegram Report')
    report.append('Generated: ' + now)
    report.append('Target username: ' + uname)
    report.append('Reason: ' + reason)
    report.append('')
    report.append('Description:')
    report.append(desc)
    report.append('')
    if url:
        report.append('Evidence URL:')
        report.append(url)
        report.append('')
    if attachments:
        report.append('Attached files (paths):')
        for a in attachments:
            report.append(a)
        report.append('')
    report.append('How to submit:')
    report.append('- Open Telegram, go to the profile or @abuse, and attach this file + screenshots')
    report.append('- For serious crimes, contact local law enforcement and preserve original evidence')

    return out_path, '\n'.join(report)


def interactive_mode():
    # print header with small telegram-like icon
    try:
        dot = '●'
        plane = '✈'
        print(f"{c.CYAN}{dot}{c.RESET} {c.BOLD}{c.CYAN}Telegram Report Helper (terminal){c.RESET}  {c.MAG}{plane}{c.RESET}")
    except Exception:
        print('Telegram Report Helper (terminal)')
    print('Build a report file you can send manually via Telegram. No network action is taken by this tool.')
    print()

    username = input('Target username (with or without @): ').strip()
    if not username:
        print(c.RED + 'Username is required.' + c.RESET)
        sys.exit(1)

    print('\nSelect reason:')
    for i, r in enumerate(REASONS, start=1):
        print(f'  {i}) {r}')
    while True:
        sel = input('Reason number (1-{}): '.format(len(REASONS))).strip()
        try:
            idx = int(sel)
            if 1 <= idx <= len(REASONS):
                reason = REASONS[idx-1]
                break
        except Exception:
            pass
        print('Invalid selection, try again.')

    desc = prompt_multiline()
    if not desc:
        print(c.YELLOW + 'Warning: description is empty.' + c.RESET)

    url = input('Evidence URL (optional): ').strip()

    attachments = []
    print('\nAttach files (enter path one per line). Empty line to finish.')
    while True:
        p = input('File path: ').strip()
        if not p:
            break
        if not os.path.exists(p):
            print(c.YELLOW + 'Warning: path does not exist, saved anyway.' + c.RESET)
        attachments.append(p)

    print('\nSummary:')
    print(' Target:', username)
    print(' Reason:', reason)
    print(' URL:', url or '(none)')
    print(' Attachments:', len(attachments))
    print()

    ok = input('Generate report file? (y/N): ').strip().lower()
    if ok != 'y':
        print('Aborted.')
        return

    out_path, content = build_report(username, reason, desc, url, attachments)
    try:
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(content)
    except Exception as e:
        print(c.RED + f'Failed to write report: {e}' + c.RESET)
        sys.exit(1)

    print(c.GREEN + f'Report saved to: {out_path}' + c.RESET)
    print('You can now attach this file in Telegram (e.g. to @abuse)')


def main():
    parser = argparse.ArgumentParser(description='Telegram Report Helper (CLI)')
    parser.add_argument('--user', help='Target username (with or without @)')
    parser.add_argument('--reason', help='Reason text (one of predefined)')
    parser.add_argument('--desc-file', help='Read description from file')
    parser.add_argument('--url', help='Evidence URL')
    parser.add_argument('--attach', nargs='*', help='Attachment file paths')
    args = parser.parse_args()

    if args.user:
        username = args.user.strip()
        reason = args.reason or REASONS[0]
        if args.desc_file:
            if not os.path.exists(args.desc_file):
                print(c.RED + 'Description file not found.' + c.RESET)
                sys.exit(1)
            with open(args.desc_file, 'r', encoding='utf-8') as f:
                desc = f.read().strip()
        else:
            print('Reading description from stdin. End with EOF (Ctrl+D on *nix, Ctrl+Z Enter on Windows).')
            desc = sys.stdin.read().strip()
        url = args.url or ''
        attachments = args.attach or []

        out_path, content = build_report(username, reason, desc, url, attachments)
        try:
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(content)
        except Exception as e:
            print(c.RED + f'Failed to write report: {e}' + c.RESET)
            sys.exit(1)
        print(c.GREEN + f'Report saved to: {out_path}' + c.RESET)
        sys.exit(0)

    # otherwise interactive
    interactive_mode()


if __name__ == '__main__':
    main()
