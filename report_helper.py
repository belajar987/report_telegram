#!/usr/bin/env python3
"""
Telegram Report Helper (safe)

Aplikasi GUI lokal (Tkinter) yang membantu Anda mengumpulkan bukti dan membuat file laporan
untuk dikirim secara manual ke Telegram. ALAT INI TIDAK MENGIRIM LAPORAN OTOMATIS.

Fitur:
- Tampilan dengan ikon bulat bergaya Telegram
- Input: username (@handle), alasan (dropdown), deskripsi, URL bukti
- Lampirkan file bukti (gambar, screenshot, log)
- Generate report -> menyimpan file .txt berisi struktur laporan dan salinan path lampiran
- Instruksi singkat cara melaporkan ke Telegram

Simpan: c:\coding\telegram-report-helper\report_helper.py
Jalankan: python report_helper.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import time
import json

APP_TITLE = "Telegram Report Helper"

REASONS = [
    "Spam / Unsolicited messages",
    "Harassment / Hate speech",
    "Impersonation",
    "Scam / Fraud",
    "Child abuse / Exploitation",
    "Other"
]

OUT_DIR = os.path.abspath('.')


def safe_filename(s):
    return ''.join(c for c in s if c.isalnum() or c in (' ', '-', '_')).rstrip()


class ReportHelperApp:
    def __init__(self, root):
        self.root = root
        root.title(APP_TITLE)
        root.geometry('760x520')
        root.configure(bg='#081122')

        # top card
        card = tk.Frame(root, bg='#0f1720', padx=14, pady=12)
        card.pack(fill='both', expand=True, padx=18, pady=18)

        # header with round telegram-like icon (stylized)
        header = tk.Frame(card, bg='#0f1720')
        header.grid(row=0, column=0, columnspan=3, sticky='w')

        # inline SVG not available; draw simple canvas circle with paper-plane-like triangle
        canvas = tk.Canvas(header, width=48, height=48, bg='#0f1720', highlightthickness=0)
        canvas.create_oval(2,2,46,46, fill='#2AABEE', outline='')
        # simple plane
        canvas.create_polygon(14,24, 34,14, 28,26, 34,30, fill='white', outline='')
        canvas.grid(row=0, column=0, rowspan=2, padx=(0,10))

        title = tk.Label(header, text=APP_TITLE, fg='#E6F1FF', bg='#0f1720', font=('Segoe UI', 16, 'bold'))
        title.grid(row=0, column=1, sticky='w')
        subtitle = tk.Label(header, text='Buat laporan aman untuk dikirim MANUAL ke Telegram', fg='#BFDFFF', bg='#0f1720')
        subtitle.grid(row=1, column=1, sticky='w')

        # form fields
        tk.Label(card, text='Telegram username (handle, tanpa @ or dengan @):', bg='#0f1720', fg='#dfefff').grid(row=2, column=0, sticky='w', pady=(12,2))
        self.username_entry = tk.Entry(card, width=40)
        self.username_entry.grid(row=2, column=1, columnspan=2, sticky='w')

        tk.Label(card, text='Alasan:', bg='#0f1720', fg='#dfefff').grid(row=3, column=0, sticky='w', pady=(10,2))
        self.reason_var = tk.StringVar(value=REASONS[0])
        self.reason_dd = ttk.Combobox(card, textvariable=self.reason_var, values=REASONS, state='readonly', width=38)
        self.reason_dd.grid(row=3, column=1, columnspan=2, sticky='w')

        tk.Label(card, text='Deskripsi/Detail kejadian:', bg='#0f1720', fg='#dfefff').grid(row=4, column=0, sticky='nw', pady=(10,2))
        self.desc_text = tk.Text(card, width=58, height=8, bg='#071019', fg='#eef7ff')
        self.desc_text.grid(row=4, column=1, columnspan=2, sticky='w')

        tk.Label(card, text='Bukti (URL, opsional):', bg='#0f1720', fg='#dfefff').grid(row=5, column=0, sticky='w', pady=(10,2))
        self.url_entry = tk.Entry(card, width=58)
        self.url_entry.grid(row=5, column=1, columnspan=2, sticky='w')

        # attachments list
        tk.Label(card, text='Lampiran file bukti (screenshot, log):', bg='#0f1720', fg='#dfefff').grid(row=6, column=0, sticky='nw', pady=(10,2))
        attach_frame = tk.Frame(card, bg='#0f1720')
        attach_frame.grid(row=6, column=1, columnspan=2, sticky='w')

        self.attach_listbox = tk.Listbox(attach_frame, width=56, height=6, bg='#071019', fg='#e6f7ff')
        self.attach_listbox.pack(side='left', padx=(0,6))
        attach_buttons = tk.Frame(attach_frame, bg='#0f1720')
        attach_buttons.pack(side='left')
        tk.Button(attach_buttons, text='Tambah...', command=self.add_attach).pack(fill='x')
        tk.Button(attach_buttons, text='Hapus', command=self.remove_attach).pack(fill='x', pady=(6,0))

        # generate / save
        self.status_label = tk.Label(card, text='', bg='#0f1720', fg='#cfe8ff')
        self.status_label.grid(row=8, column=1, sticky='w', pady=(12,0))

        gen_btn = tk.Button(card, text='Generate Report File', bg='#2AABEE', fg='white', command=self.generate_report, padx=10, pady=6)
        gen_btn.grid(row=8, column=2, sticky='e', pady=(12,0))

        # instructions
        instr = (
            "Cara mengirim ke Telegram (manual):\n"
            "1) Buka percakapan dengan akun atau bot relevan, atau buka @abuse di Telegram (atau gunakan menu 'Laporkan').\n"
            "2) Lampirkan file laporan yang dihasilkan, plus screenshot/log jika perlu.\n"
            "3) Sertakan ringkasan singkat dan kontak Anda jika ingin menerima update.\n"
            "Jika kasus serius (penipuan, eksploitasi anak), pertimbangkan untuk menghubungi pihak berwajib dan simpan bukti asli."
        )
        tk.Label(card, text='Petunjuk:', bg='#0f1720', fg='#bcd8ff').grid(row=9, column=0, sticky='nw', pady=(14,0))
        tk.Label(card, text=instr, bg='#0f1720', fg='#a8c9ff', justify='left').grid(row=9, column=1, columnspan=2, sticky='w', pady=(14,0))

        # keep attachments internally
        self.attachments = []

    def add_attach(self):
        files = filedialog.askopenfilenames(title='Pilih file bukti (satu atau lebih)')
        for f in files:
            if f and f not in self.attachments:
                self.attachments.append(f)
                self.attach_listbox.insert('end', os.path.basename(f))
        self.status_label.config(text=f'{len(self.attachments)} file terlampir')

    def remove_attach(self):
        sel = self.attach_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        self.attach_listbox.delete(idx)
        del self.attachments[idx]
        self.status_label.config(text=f'{len(self.attachments)} file terlampir')

    def generate_report(self):
        username = self.username_entry.get().strip()
        if not username:
            messagebox.showwarning('Missing username', 'Masukkan username target (mis. @badactor)')
            return
        reason = self.reason_var.get()
        desc = self.desc_text.get('1.0', 'end').strip()
        url = self.url_entry.get().strip()

        # prepare report content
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
        if self.attachments:
            report.append('Attached files (paths):')
            for a in self.attachments:
                report.append(a)
            report.append('')

        report.append('How to submit:')
        report.append('- Open Telegram, go to the profile or @abuse, and attach this file + screenshots')
        report.append('- For serious crimes, contact local law enforcement and preserve original evidence')

        try:
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(report))
        except Exception as e:
            messagebox.showerror('Error', f'Gagal menyimpan laporan: {e}')
            return

        messagebox.showinfo('Report saved', f'Laporan disimpan ke: {out_path}\nSilakan kirim file ini secara manual ke Telegram')
        self.status_label.config(text=f'Report saved: {out_name}')


if __name__ == '__main__':
    root = tk.Tk()
    app = ReportHelperApp(root)
    root.mainloop()
