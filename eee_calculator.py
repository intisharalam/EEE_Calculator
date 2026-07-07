# EEE module calculator - works out how much each module actually affects
# your degree classification. H604 MEng EEE @ Imperial, 2025-26 spec.
#
# years 1+2 are all core so just listed straight. years 3+4 you pick
# electives so instead of listing every single ELEC code (there's like 40)
# i just made generic slots you tick on/off, since they're all worth the
# same credits anyway within a group.

import tkinter as tk
from tkinter import ttk

YEAR_WEIGHT = {1: 7.5, 2: 20, 3: 36.25, 4: 36.25}

# row formats:
#  ('mod', code, name, credits, core)                 -> just a module
#  ('pick', code, name, [(label,credits),...], core)   -> radio choice (placement vs consultancy etc)
#  ('slots', groupcode, label, credit_each, default_on, max)  -> checkbox electives

YEAR1 = [
    ('mod', 'ELEC40013', 'Mathematics 1A', 7.5, True),
    ('mod', 'ELEC40014', 'Mathematics 1B', 7.5, True),
    ('mod', 'ELEC40009', 'Devices, Power and Communications', 7.5, True),
    ('mod', 'ELEC40002', 'Analysis and Design of Circuits', 10, True),
    ('mod', 'ELEC40003', 'Digital Electronics and Computer Architecture', 10, True),
    ('mod', 'ELEC40004', 'Programming for Engineers', 10, True),
    ('mod', 'ELEC40006', 'Electronics Design Project 1', 7.5, True),
]

YEAR2 = [
    ('mod', 'ELEC50011', 'Mathematics for Engineers', 5, True),
    ('mod', 'ELEC50013', 'Signals and Systems', 5, True),
    ('mod', 'ELEC50007', 'Electromagnetism', 10, True),
    ('mod', 'ELEC50001', 'Circuits and Systems', 7.5, True),
    ('mod', 'ELEC50012', 'Power Electronics and Power Systems', 7.5, True),
    ('mod', 'ELEC50002', 'Communications', 7.5, True),
    ('mod', 'ELEC50004', 'Control Systems', 7.5, True),
    ('mod', 'ELEC50015', 'Electronics Design Project 2', 10, True),
]

YEAR3 = [
    ('pick', 'IEXPLORE', 'I-Explore module', [('5 credits', 5), ('7.5 credits', 7.5)], True),
    ('slots', 'GROUPA', 'Elective (Group A)', 5, 4, 6),
    ('slots', 'GROUPB', 'Elective (Group B)', 5, 3, 5),
    ('pick', 'GROUPP', 'Group P (consultancy / placement)',
        [('Group Consultancy Project (20cr)', 20), ('Industrial Placement (20cr)', 20)], True),
]

YEAR4 = [
    ('mod', 'ELEC70017', 'Individual Project', 30, True),
    ('mod', 'ELEC70106', 'Ethics and Sustainability', 5, True),
    ('pick', 'PROFCOMP', 'Professional Competencies',
        [('Portfolio (5cr)', 5), ('With Industrial Experience (25cr)', 25)], True),
    ('slots', 'ELECTIVES', 'Elective (Group A/B)', 5, 6, 8),
]

YEARS = {1: YEAR1, 2: YEAR2, 3: YEAR3, 4: YEAR4}


def classification(pct):
    # standard imperial bands
    if pct >= 70: return 'First'
    if pct >= 60: return 'Upper Second'
    if pct >= 50: return 'Lower Second'
    if pct >= 40: return 'Third'
    return 'Below pass'


# colours - happyhues.co palette adapted for human-style light mode
BG = '#ffffff'      # crisp white background
PANEL = '#f8fafc'   # soft, clean off-white for cards/panels (e.g., slate-50)
LINE = '#e2e8f0'    # subtle grey borders/dividers (e.g., slate-200)
FG = '#0f172a'      # deep charcoal for highly readable text (e.g., slate-900)
MUTED = '#64748b'   # balanced slate grey for secondary text (e.g., slate-500)
ACCENT = '#3b82f6'  # vibrant blue for links/highlights/interactive (accessible on white)
GOOD = '#10b981'    # emerald green - positive numbers
BAD = '#ef4444'     # rose/red - negative numbers

# modern, typical human-style typography
FONT = ('Segoe UI', 10)       # or 'San Francisco' / 'Arial' depending on OS
FONTSM = ('Segoe UI', 9)
MONO = ('Cascadia Code', 10)  # or 'JetBrains Mono' / 'Fira Code' / 'Consolas'
MONOSM = ('Cascadia Code', 9)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('EEE Module Calculator')
        self.geometry('800x1100')
        self.configure(bg=BG)

        self.year = tk.IntVar(value=3)

        # tk variable storage per year
        self.marks = {1: {}, 2: {}, 3: {}, 4: {}}
        self.picks = {1: {}, 2: {}, 3: {}, 4: {}}
        self.slots = {1: {}, 2: {}, 3: {}, 4: {}}

        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TCombobox', fieldbackground=PANEL, background=PANEL, foreground=FG)

        self.build_header()
        self.build_tabs()
        self.build_table()

        # gotta init all years' vars before the summary box tries to average
        # across all 4 years, otherwise it KeyErrors on whatever tab isn't open
        for y in YEARS:
            self.init_state(y)
        self.draw_rows()

        self.build_summary()
        self.build_resit()
        self.build_footer()

        self.refresh_summary()

    def build_header(self):
        f = tk.Frame(self, bg=BG)
        f.pack(fill='x', padx=24, pady=(20, 10))
        tk.Label(f, text='H604 - MEng EEE', bg=BG, fg=ACCENT, font=MONOSM).pack(anchor='w')
        tk.Label(f, text='Module Impact Calculator', bg=BG, fg=FG, font=('Georgia', 18)).pack(anchor='w', pady=(4, 4))
        tk.Label(f, text='See how much a mark in one module actually moves your final grade',
                 bg=BG, fg=MUTED, font=('Segoe UI', 9), justify='left').pack(anchor='w')
        tk.Frame(self, bg=LINE, height=1).pack(fill='x', padx=24, pady=(14, 0))

    def build_tabs(self):
        f = tk.Frame(self, bg=BG)
        f.pack(fill='x', padx=24, pady=(16, 6))
        self.tabs = {}
        for y in (1, 2, 3, 4):
            b = tk.Button(f, text=f'Year {y}', font=MONO, bg=BG, fg=MUTED,
                          relief='flat', bd=1, padx=14, pady=6,
                          highlightbackground=LINE, highlightthickness=1,
                          command=lambda yy=y: self.switch(yy))
            b.pack(side='left', padx=(0, 6))
            self.tabs[y] = b
        self.info_lbl = tk.Label(self, bg=BG, fg=MUTED, font=MONOSM, anchor='w', justify='left')
        self.info_lbl.pack(fill='x', padx=24, pady=(4, 12))
        self.paint_tabs()

    def paint_tabs(self):
        for y, b in self.tabs.items():
            if y == self.year.get():
                b.configure(bg=ACCENT, fg='#201400', font=('Consolas', 10, 'bold'))
            else:
                b.configure(bg=BG, fg=MUTED, font=MONO)

    def switch(self, y):
        self.year.set(y)
        self.paint_tabs()
        self.draw_rows()
        self.fill_resit_dropdown()
        self.refresh_summary()

    def build_table(self):
        outer = tk.Frame(self, bg=BG)
        outer.pack(fill='both', padx=24)

        hdr = tk.Frame(outer, bg=BG)
        hdr.pack(fill='x')
        for txt, w, a in [('Module', 42, 'w'), ('Credits', 9, 'e'), ('Weight', 13, 'e'),
                          ('Mark %', 10, 'e'), ('Contribution', 16, 'e')]:
            tk.Label(hdr, text=txt.upper(), bg=BG, fg=MUTED, font=('Consolas', 8), width=w, anchor=a).pack(side='left', padx=4)
        tk.Frame(outer, bg=LINE, height=1).pack(fill='x', pady=(4, 4))

        wrap = tk.Frame(outer, bg=BG)
        wrap.pack(fill='both', expand=True)
        self.canvas = tk.Canvas(wrap, bg=BG, highlightthickness=0, height=380)
        sb = ttk.Scrollbar(wrap, orient='vertical', command=self.canvas.yview)
        self.rows = tk.Frame(self.canvas, bg=BG)
        self.rows.bind('<Configure>', lambda e: self.canvas.configure(scrollregion=self.canvas.bbox('all')))
        self.canvas.create_window((0, 0), window=self.rows, anchor='nw')
        self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.pack(side='left', fill='both', expand=True)
        sb.pack(side='right', fill='y')
        self.canvas.bind_all('<MouseWheel>', lambda e: self.canvas.yview_scroll(int(-e.delta / 120), 'units'))

        self.contrib_lbls = {}

    def init_state(self, y):
        for row in YEARS[y]:
            kind = row[0]
            if kind == 'mod':
                code = row[1]
                self.marks[y].setdefault(code, tk.StringVar())
            elif kind == 'pick':
                code = row[1]
                self.picks[y].setdefault(code, tk.IntVar(value=0))
                self.marks[y].setdefault(code, tk.StringVar())
            elif kind == 'slots':
                grp, credit_each, default_on, maxn = row[1], row[3], row[4], row[5]
                if grp not in self.slots[y]:
                    lst = []
                    for i in range(maxn):
                        lst.append({'on': tk.BooleanVar(value=i < default_on), 'mark': tk.StringVar()})
                    self.slots[y][grp] = lst

    # --- credit maths ---

    def credits_for(self, y, row):
        kind = row[0]
        if kind == 'mod':
            return row[3]
        if kind == 'pick':
            code, opts = row[1], row[3]
            idx = self.picks[y][code].get()
            return opts[idx][1]
        return 0

    def year_total_credits(self, y):
        tot = 0
        for row in YEARS[y]:
            if row[0] in ('mod', 'pick'):
                tot += self.credits_for(y, row)
            elif row[0] == 'slots':
                grp, credit_each = row[1], row[3]
                on_count = sum(1 for s in self.slots[y][grp] if s['on'].get())
                tot += on_count * credit_each
        return tot or 1  # avoid /0 before anything's ticked

    def year_avg(self, y):
        tot = self.year_total_credits(y)
        acc = 0
        got_any = False
        for row in YEARS[y]:
            kind = row[0]
            if kind in ('mod', 'pick'):
                code = row[1]
                cr = self.credits_for(y, row)
                try:
                    v = float(self.marks[y][code].get())
                    acc += (cr / tot) * v
                    got_any = True
                except ValueError:
                    pass
            elif kind == 'slots':
                grp, credit_each = row[1], row[3]
                for s in self.slots[y][grp]:
                    if not s['on'].get():
                        continue
                    try:
                        v = float(s['mark'].get())
                        acc += (credit_each / tot) * v
                        got_any = True
                    except ValueError:
                        pass
        return acc if got_any else None

    # --- drawing ---

    def draw_rows(self):
        for w in self.rows.winfo_children():
            w.destroy()
        self.contrib_lbls = {}

        y = self.year.get()
        tot = self.year_total_credits(y)
        self.info_lbl.config(text=f'Year {y} is worth {YEAR_WEIGHT[y]}% of your final classification. '
                                   f'Selected credits so far: {tot:g}.')

        for row in YEARS[y]:
            if row[0] == 'mod':
                self.row_mod(y, row, tot)
            elif row[0] == 'pick':
                self.row_pick(y, row, tot)
            elif row[0] == 'slots':
                self.row_slots(y, row, tot)

        self.refresh_contribs()

    def new_row(self):
        r = tk.Frame(self.rows, bg=BG)
        r.pack(fill='x', pady=3)
        return r

    def row_mod(self, y, row, tot):
        _, code, name, credits, core = row
        r = self.new_row()
        lbl = name + ('  [core]' if core else '')
        tk.Label(r, text=lbl, bg=BG, fg=FG if not core else '#64748b', font=('Segoe UI', 9),
                 width=42, anchor='w', wraplength=310, justify='left').pack(side='left', padx=4)
        tk.Label(r, text=f'{credits:g}', bg=BG, fg=MUTED, font=MONOSM, width=9, anchor='e').pack(side='left', padx=4)
        wpct = credits / tot * 100
        tk.Label(r, text=f'{wpct:.2f}%', bg=BG, fg=MUTED, font=MONOSM, width=13, anchor='e').pack(side='left', padx=4)

        e = tk.Entry(r, textvariable=self.marks[y][code], width=7, font=MONO, bg=PANEL, fg=FG,
                     insertbackground=FG, relief='flat', justify='right', highlightthickness=1,
                     highlightbackground=LINE, highlightcolor=ACCENT)
        e.pack(side='left', padx=8)
        e.bind('<KeyRelease>', lambda ev: (self.refresh_contribs(), self.refresh_summary()))

        c = tk.Label(r, text='-', bg=BG, fg=FG, font=MONOSM, width=16, anchor='e')
        c.pack(side='left', padx=4)
        self.contrib_lbls[('mod', code)] = c

    def row_pick(self, y, row, tot):
        _, code, name, opts, core = row
        r = self.new_row()
        top = tk.Frame(r, bg=BG)
        top.pack(fill='x')

        lbl = name + ('  [core]' if core else '')
        tk.Label(top, text=lbl, bg=BG, fg=FG if not core else '#64748b', font=('Segoe UI', 9),
                 width=42, anchor='w', wraplength=310, justify='left').pack(side='left', padx=4)

        credits = self.credits_for(y, row)
        tk.Label(top, text=f'{credits:g}', bg=BG, fg=MUTED, font=MONOSM, width=9, anchor='e').pack(side='left', padx=4)
        wpct = credits / tot * 100
        tk.Label(top, text=f'{wpct:.2f}%', bg=BG, fg=MUTED, font=MONOSM, width=13, anchor='e').pack(side='left', padx=4)

        e = tk.Entry(top, textvariable=self.marks[y][code], width=7, font=MONO, bg=PANEL, fg=FG,
                     insertbackground=FG, relief='flat', justify='right', highlightthickness=1,
                     highlightbackground=LINE, highlightcolor=ACCENT)
        e.pack(side='left', padx=8)
        e.bind('<KeyRelease>', lambda ev: (self.refresh_contribs(), self.refresh_summary()))

        c = tk.Label(top, text='-', bg=BG, fg=FG, font=MONOSM, width=16, anchor='e')
        c.pack(side='left', padx=4)
        self.contrib_lbls[('pick', code)] = c

        radios = tk.Frame(r, bg=BG)
        radios.pack(fill='x', padx=(46, 0), pady=(2, 0))
        var = self.picks[y][code]
        for i, (label, cr) in enumerate(opts):
            tk.Radiobutton(radios, text=label, variable=var, value=i, bg=BG, fg=MUTED,
                           selectcolor=PANEL, activebackground=BG, font=('Segoe UI', 8),
                           command=self.on_pick_changed).pack(side='left', padx=(0, 14))

    def row_slots(self, y, row, tot):
        _, grp, label, credit_each, default_on, maxn = row
        hdr = self.new_row()
        tk.Label(hdr, text=f'{label}  ({credit_each:g} credits each)', bg=BG, fg=ACCENT,
                 font=('Segoe UI', 9, 'bold')).pack(side='left', padx=4)

        for i, s in enumerate(self.slots[y][grp]):
            r = self.new_row()
            cb = tk.Checkbutton(r, text=f'{label} - slot {i+1}', variable=s['on'], bg=BG, fg=FG,
                                selectcolor=PANEL, activebackground=BG, font=('Segoe UI', 9),
                                width=36, anchor='w', command=self.on_slot_toggled)
            cb.pack(side='left', padx=4)
            tk.Label(r, text=f'{credit_each:g}', bg=BG, fg=MUTED, font=MONOSM, width=9, anchor='e').pack(side='left', padx=4)

            on = s['on'].get()
            wpct = credit_each / tot * 100 if on else 0
            tk.Label(r, text=f'{wpct:.2f}%' if on else '-', bg=BG, fg=MUTED, font=MONOSM, width=13, anchor='e').pack(side='left', padx=4)

            e = tk.Entry(r, textvariable=s['mark'], width=7, font=MONO, bg=PANEL, fg=FG,
                        insertbackground=FG, relief='flat', justify='right', highlightthickness=1,
                        highlightbackground=LINE, highlightcolor=ACCENT)
            e.pack(side='left', padx=8)
            e.bind('<KeyRelease>', lambda ev: (self.refresh_contribs(), self.refresh_summary()))

            c = tk.Label(r, text='-', bg=BG, fg=FG, font=MONOSM, width=16, anchor='e')
            c.pack(side='left', padx=4)
            self.contrib_lbls[('slot', grp, i)] = c

    def on_pick_changed(self):
        # credits change -> every weight% on screen shifts, easiest to just redraw
        self.draw_rows()
        self.fill_resit_dropdown()
        self.refresh_summary()

    def on_slot_toggled(self):
        self.draw_rows()
        self.fill_resit_dropdown()
        self.refresh_summary()

    def refresh_contribs(self):
        y = self.year.get()
        tot = self.year_total_credits(y)
        for row in YEARS[y]:
            kind = row[0]
            if kind == 'mod':
                code, credits = row[1], row[3]
                lbl = self.contrib_lbls[('mod', code)]
                wpct = credits / tot * 100
                try:
                    v = float(self.marks[y][code].get())
                    lbl.config(text=f'{wpct/100*v:.2f} pts', fg=ACCENT if wpct > 15 else FG)
                except ValueError:
                    lbl.config(text='-', fg=FG)
            elif kind == 'pick':
                code = row[1]
                credits = self.credits_for(y, row)
                lbl = self.contrib_lbls[('pick', code)]
                wpct = credits / tot * 100
                try:
                    v = float(self.marks[y][code].get())
                    lbl.config(text=f'{wpct/100*v:.2f} pts', fg=ACCENT if wpct > 15 else FG)
                except ValueError:
                    lbl.config(text='-', fg=FG)
            elif kind == 'slots':
                grp, credit_each = row[1], row[3]
                for i, s in enumerate(self.slots[y][grp]):
                    key = ('slot', grp, i)
                    if key not in self.contrib_lbls:
                        continue
                    lbl = self.contrib_lbls[key]
                    if not s['on'].get():
                        lbl.config(text='-', fg=FG)
                        continue
                    wpct = credit_each / tot * 100
                    try:
                        v = float(s['mark'].get())
                        lbl.config(text=f'{wpct/100*v:.2f} pts', fg=ACCENT if wpct > 15 else FG)
                    except ValueError:
                        lbl.config(text='-', fg=FG)

    # --- summary box ---

    def build_summary(self):
        frame = tk.Frame(self, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
        frame.pack(fill='x', padx=24, pady=(16, 10))
        inner = tk.Frame(frame, bg=PANEL)
        inner.pack(fill='x', padx=20, pady=16)

        def block(txt):
            b = tk.Frame(inner, bg=PANEL)
            tk.Label(b, text=txt.upper(), bg=PANEL, fg=MUTED, font=('Consolas', 8)).pack(anchor='w')
            v = tk.Label(b, text='-', bg=PANEL, fg=ACCENT, font=('Georgia', 20))
            v.pack(anchor='w', pady=(4, 0))
            return b, v

        b1, self.avg_lbl = block('Year average')
        b1.pack(side='left', padx=(0, 50))
        b2, self.contrib_lbl = block('Contribution to final degree')
        b2.pack(side='left', padx=(0, 50))
        self.contrib_lbl.config(fg=FG)
        b3, self.class_lbl = block('Running classification')
        b3.pack(side='left')
        self.class_lbl.config(fg=FG, font=('Georgia', 14))

    def refresh_summary(self):
        y = self.year.get()
        avg = self.year_avg(y)
        self.avg_lbl.config(text=f'{avg:.2f}%' if avg is not None else '-')

        contrib = avg * YEAR_WEIGHT[y] / 100 if avg is not None else None
        self.contrib_lbl.config(text=f'{contrib:.2f} pts' if contrib is not None else '-')

        running = 0
        got_any = False
        for yy in YEARS:
            a = self.year_avg(yy)
            if a is not None:
                running += a * YEAR_WEIGHT[yy] / 100
                got_any = True
        self.class_lbl.config(text=f'{running:.2f}% ({classification(running)} so far)' if got_any else '-')

    # --- resit checker ---

    def build_resit(self):
        f = tk.Frame(self, bg=BG)
        f.pack(fill='x', padx=24, pady=(14, 4))
        tk.Frame(f, bg=LINE, height=1).pack(fill='x', pady=(0, 14))
        tk.Label(f, text='Resit Checker', bg=BG, fg=FG, font=('Georgia', 15)).pack(anchor='w')
        tk.Label(f, text='Pick a module or elective slot, put in current + hypothetical resit mark,\n'
                          'see what it actually does to your year and final grade.',
                 bg=BG, fg=MUTED, font=('Segoe UI', 9), justify='left').pack(anchor='w', pady=(2, 12))

        row = tk.Frame(f, bg=BG)
        row.pack(fill='x', pady=(0, 12))

        b1 = tk.Frame(row, bg=BG)
        b1.pack(side='left', padx=(0, 16))
        tk.Label(b1, text='MODULE / SLOT', bg=BG, fg=MUTED, font=('Consolas', 8)).pack(anchor='w')
        self.resit_combo = ttk.Combobox(b1, state='readonly', width=38, font=('Segoe UI', 9))
        self.resit_combo.pack(pady=(4, 0))
        self.resit_combo.bind('<<ComboboxSelected>>', lambda e: self.calc_resit())

        b2 = tk.Frame(row, bg=BG)
        b2.pack(side='left', padx=(0, 16))
        tk.Label(b2, text='CURRENT %', bg=BG, fg=MUTED, font=('Consolas', 8)).pack(anchor='w')
        self.cur_mark = tk.StringVar()
        e1 = tk.Entry(b2, textvariable=self.cur_mark, width=10, font=MONO, bg=PANEL, fg=FG,
                      insertbackground=FG, relief='flat', justify='right', highlightthickness=1,
                      highlightbackground=LINE, highlightcolor=ACCENT)
        e1.pack(pady=(4, 0))
        e1.bind('<KeyRelease>', lambda e: self.calc_resit())

        b3 = tk.Frame(row, bg=BG)
        b3.pack(side='left')
        tk.Label(b3, text='TARGET RESIT %', bg=BG, fg=MUTED, font=('Consolas', 8)).pack(anchor='w')
        self.tgt_mark = tk.StringVar()
        e2 = tk.Entry(b3, textvariable=self.tgt_mark, width=10, font=MONO, bg=PANEL, fg=FG,
                      insertbackground=FG, relief='flat', justify='right', highlightthickness=1,
                      highlightbackground=LINE, highlightcolor=ACCENT)
        e2.pack(pady=(4, 0))
        e2.bind('<KeyRelease>', lambda e: self.calc_resit())

        self.resit_out = tk.Label(f, text='Fill in the fields above.', bg='#f8fafc', fg=FG, font=MONO,
                                   justify='left', anchor='w', wraplength=920, padx=16, pady=14)
        self.resit_out.pack(fill='x')

        self.fill_resit_dropdown()

    def resit_options(self, y):
        opts = []
        for row in YEARS[y]:
            if row[0] == 'mod':
                opts.append((row[2], row[3]))
            elif row[0] == 'pick':
                opts.append((row[2], self.credits_for(y, row)))
            elif row[0] == 'slots':
                grp, label, credit_each = row[1], row[2], row[3]
                for i, s in enumerate(self.slots[y][grp]):
                    if s['on'].get():
                        opts.append((f'{label} - slot {i+1}', credit_each))
        return opts

    def fill_resit_dropdown(self):
        y = self.year.get()
        self._resit_opts = self.resit_options(y)
        self.resit_combo['values'] = [o[0] for o in self._resit_opts]
        if self._resit_opts:
            self.resit_combo.current(0)
        self.calc_resit()

    def calc_resit(self):
        y = self.year.get()
        if not getattr(self, '_resit_opts', None):
            return
        idx = self.resit_combo.current()
        if idx < 0:
            return
        name, credits = self._resit_opts[idx]
        tot = self.year_total_credits(y)
        weight = credits / tot

        try:
            cur = float(self.cur_mark.get())
            tgt = float(self.tgt_mark.get())
        except ValueError:
            self.resit_out.config(text='Fill in the fields above.', fg=FG)
            return

        dy = weight * (tgt - cur)          # change in year average
        dd = dy * YEAR_WEIGHT[y] / 100     # change in final degree score
        sign = '+' if dy >= 0 else ''
        colour = GOOD if dy >= 0 else BAD

        self.resit_out.config(
            text=(f'{name} - worth {weight*100:.2f}% of Year {y}\n\n'
                  f'Going from {cur:g}% to {tgt:g}% changes your Year {y} average by {sign}{dy:.2f} points.\n'
                  f'Final classification score moves by {sign}{dd:.2f} points overall.'),
            fg=colour,
        )

    def build_footer(self):
        f = tk.Frame(self, bg=BG)
        f.pack(fill='x', padx=24, pady=(16, 20))
        txt = ('Year weights: Y1 7.5%, Y2 20%, Y3 36.25%, Y4 36.25% (2025-26 spec).\n'
               'Y3/Y4 electives shown as generic slots since modules within a group all carry equal credit.\n'
               'Module weight in a year = its credits / total credits you\'ve selected that year.\n'
               "Core modules can't be compensated - this is a planning tool, not the real regs.")
        tk.Label(f, text=txt, bg=BG, fg=MUTED, font=('Consolas', 8), justify='left').pack(anchor='w')


if __name__ == '__main__':
    App().mainloop()