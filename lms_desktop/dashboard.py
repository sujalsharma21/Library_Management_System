
import customtkinter as ctk
from datetime import date
from db import get_connection


class DashboardWindow(ctk.CTkFrame):
    def __init__(self, master, user):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        self.pack(fill="both", expand=True)
        self.master = master
        self.user    = user
        self.is_admin = user["role"] == "admin"

        self._build_layout()
        self._show_home()

    # ── Layout ─────────────────────────────────────────────────────────────────

    def _build_layout(self):
        # Left sidebar
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Right content area
        self.content = ctk.CTkFrame(self, corner_radius=0,
                                    fg_color=("gray95", "gray10"))
        self.content.pack(side="left", fill="both", expand=True)

        self._build_sidebar()

    def _build_sidebar(self):
        sb = self.sidebar

        # Logo
        ctk.CTkLabel(sb, text="📚 Library LMS",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20, 4), padx=16, anchor="w")
        role_color = "#e74c3c" if self.is_admin else "#3498db"
        ctk.CTkLabel(sb, text=f"● {self.user['role'].capitalize()}  |  {self.user['username']}",
                     font=ctk.CTkFont(size=11),
                     text_color=role_color).pack(padx=16, anchor="w")

        ctk.CTkFrame(sb, height=1, fg_color="gray40").pack(fill="x", padx=12, pady=12)

        # Navigation buttons
        self._nav_btn(sb, "🏠  Home",           self._show_home)

        ctk.CTkLabel(sb, text="TRANSACTIONS",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color="gray50").pack(padx=16, pady=(12, 2), anchor="w")
        self._nav_btn(sb, "🔍  Book Availability", self._show_availability)
        self._nav_btn(sb, "📤  Issue Book",         self._show_issue)
        self._nav_btn(sb, "📥  Return Book",        self._show_return)
        self._nav_btn(sb, "📋  All Transactions",   self._show_transactions)

        ctk.CTkLabel(sb, text="REPORTS",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color="gray50").pack(padx=16, pady=(12, 2), anchor="w")
        self._nav_btn(sb, "📚  Books List",       self._show_books_report)
        self._nav_btn(sb, "👥  Memberships",      self._show_memberships_report)
        self._nav_btn(sb, "✅  Active Issues",    self._show_active_issues)
        self._nav_btn(sb, "⚠️  Overdue Returns",  self._show_overdue)

        if self.is_admin:
            ctk.CTkLabel(sb, text="MAINTENANCE",
                         font=ctk.CTkFont(size=10, weight="bold"),
                         text_color="gray50").pack(padx=16, pady=(12, 2), anchor="w")
            self._nav_btn(sb, "➕  Add Book",       self._show_add_book)
            self._nav_btn(sb, "✏️  Update Book",    self._show_update_book)
            self._nav_btn(sb, "👤  Add Member",     self._show_add_member)
            self._nav_btn(sb, "🔧  Update Member",  self._show_update_member)
            self._nav_btn(sb, "👥  User Management",self._show_user_mgmt)

        # Logout at bottom
        ctk.CTkFrame(sb, height=1, fg_color="gray40").pack(fill="x", padx=12, pady=12, side="bottom")
        ctk.CTkButton(sb, text="🚪  Logout", height=36,
                      fg_color="#c0392b", hover_color="#e74c3c",
                      command=self.master.logout).pack(
                          side="bottom", padx=12, pady=(0, 8), fill="x")

    def _nav_btn(self, parent, text, command):
        ctk.CTkButton(parent, text=text, height=34, anchor="w",
                      fg_color="transparent",
                      hover_color=("gray80", "gray25"),
                      font=ctk.CTkFont(size=13),
                      command=command).pack(fill="x", padx=8, pady=1)

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _page_header(self, title, subtitle=""):
        ctk.CTkLabel(self.content, text=title,
                     font=ctk.CTkFont(size=22, weight="bold"),
                     anchor="w").pack(padx=24, pady=(20, 0), anchor="w")
        if subtitle:
            ctk.CTkLabel(self.content, text=subtitle,
                         font=ctk.CTkFont(size=12),
                         text_color="gray",
                         anchor="w").pack(padx=24, pady=(2, 12), anchor="w")
        ctk.CTkFrame(self.content, height=1,
                     fg_color="gray40").pack(fill="x", padx=24, pady=(0, 16))

    # ══════════════════════════════════════════════════════════════════════════
    # HOME
    # ══════════════════════════════════════════════════════════════════════════

    def _show_home(self):
        self._clear_content()
        self._page_header("Dashboard", f"Welcome back, {self.user['username']}!")

        try:
            conn  = get_connection()
            today = date.today()
            stats = {}
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) AS c FROM books")
                stats["books"] = cur.fetchone()["c"]
                cur.execute("SELECT COUNT(*) AS c FROM members WHERE status='active'")
                stats["members"] = cur.fetchone()["c"]
                cur.execute("SELECT COUNT(*) AS c FROM transactions WHERE status='issued'")
                stats["issued"] = cur.fetchone()["c"]
                cur.execute("SELECT COUNT(*) AS c FROM transactions WHERE status='issued' AND due_date < %s", (today,))
                stats["overdue"] = cur.fetchone()["c"]
                cur.execute("SELECT COALESCE(SUM(fine_amount),0) AS t FROM fines WHERE fine_paid=FALSE")
                stats["fines"] = cur.fetchone()["t"]
            conn.close()
        except Exception as e:
            stats = {"books": "?", "members": "?", "issued": "?", "overdue": "?", "fines": "?"}

        # Stat cards
        cards_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        cards_frame.pack(fill="x", padx=24)

        card_data = [
            ("📚", "Total Books",     str(stats["books"]),   "#3498db"),
            ("👥", "Active Members",  str(stats["members"]), "#2ecc71"),
            ("📤", "Active Issues",   str(stats["issued"]),  "#f39c12"),
            ("⚠️", "Overdue",         str(stats["overdue"]), "#e74c3c"),
            ("💰", "Pending Fines",   f"₹{stats['fines']}",  "#9b59b6"),
        ]
        for icon, label, value, color in card_data:
            card = ctk.CTkFrame(cards_frame, corner_radius=12, width=160, height=110)
            card.pack(side="left", padx=6, pady=4)
            card.pack_propagate(False)
            ctk.CTkLabel(card, text=icon, font=("Arial", 28)).pack(pady=(14, 2))
            ctk.CTkLabel(card, text=value,
                         font=ctk.CTkFont(size=22, weight="bold"),
                         text_color=color).pack()
            ctk.CTkLabel(card, text=label,
                         font=ctk.CTkFont(size=11),
                         text_color="gray").pack()

        # Quick action buttons
        ctk.CTkLabel(self.content, text="Quick Actions",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     anchor="w").pack(padx=24, pady=(24, 8), anchor="w")

        btn_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        btn_frame.pack(fill="x", padx=24)

        actions = [
            ("🔍 Check Availability", self._show_availability, "#2980b9"),
            ("📤 Issue Book",          self._show_issue,        "#27ae60"),
            ("📥 Return Book",         self._show_return,       "#e67e22"),
            ("⚠️ View Overdue",        self._show_overdue,      "#c0392b"),
        ]
        for label, cmd, color in actions:
            ctk.CTkButton(btn_frame, text=label, height=44, width=180,
                          corner_radius=10,
                          fg_color=color,
                          font=ctk.CTkFont(size=13, weight="bold"),
                          command=cmd).pack(side="left", padx=6)

    # ══════════════════════════════════════════════════════════════════════════
    # BOOK AVAILABILITY
    # ══════════════════════════════════════════════════════════════════════════

    def _show_availability(self):
        self._clear_content()
        self._page_header("Book Availability", "Search for available books")

        search_frame = ctk.CTkFrame(self.content, corner_radius=10)
        search_frame.pack(fill="x", padx=24, pady=(0, 16))

        ctk.CTkLabel(search_frame, text="Book Title:",
                     font=ctk.CTkFont(size=13)).grid(row=0, column=0, padx=16, pady=16, sticky="w")
        title_entry = ctk.CTkEntry(search_frame, width=280, height=36, placeholder_text="Search title…")
        title_entry.grid(row=0, column=1, padx=8, pady=16)

        ctk.CTkLabel(search_frame, text="Author:",
                     font=ctk.CTkFont(size=13)).grid(row=0, column=2, padx=8)
        author_entry = ctk.CTkEntry(search_frame, width=200, height=36, placeholder_text="Search author…")
        author_entry.grid(row=0, column=3, padx=8)

        # Results table
        table_frame = ctk.CTkScrollableFrame(self.content, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        headers = ["Title", "Author", "Serial No", "Status", "Action"]
        col_w   = [280, 180, 120, 100, 100]
        for i, (h, w) in enumerate(zip(headers, col_w)):
            ctk.CTkLabel(table_frame, text=h, width=w,
                         font=ctk.CTkFont(size=12, weight="bold"),
                         fg_color=("gray80", "gray25"),
                         corner_radius=4).grid(row=0, column=i, padx=2, pady=(0, 4), sticky="ew")

        result_rows = []

        def search():
            for w in result_rows:
                w.destroy()
            result_rows.clear()

            t = title_entry.get().strip()
            a = author_entry.get().strip()
            if not t and not a:
                return

            try:
                conn = get_connection()
                with conn.cursor() as cur:
                    q = """SELECT b.title, b.author, bc.copy_id, bc.serial_no, bc.status
                           FROM books b JOIN book_copies bc ON bc.book_id = b.book_id
                           WHERE 1=1"""
                    params = []
                    if t:
                        q += " AND b.title LIKE %s"; params.append(f"%{t}%")
                    if a:
                        q += " AND b.author LIKE %s"; params.append(f"%{a}%")
                    q += " ORDER BY b.title, bc.serial_no"
                    cur.execute(q, params)
                    rows = cur.fetchall()
                conn.close()
            except Exception as e:
                rows = []

            if not rows:
                lbl = ctk.CTkLabel(table_frame, text="No results found.",
                                   text_color="gray")
                lbl.grid(row=1, column=0, columnspan=5, pady=20)
                result_rows.append(lbl)
                return

            for r_i, row in enumerate(rows, start=1):
                vals = [row["title"], row["author"], row["serial_no"], row["status"]]
                clr  = "#2ecc71" if row["status"] == "available" else "#e74c3c"
                for c_i, (val, w) in enumerate(zip(vals, col_w)):
                    fg = clr if c_i == 3 else "transparent"
                    lbl = ctk.CTkLabel(table_frame, text=val, width=w,
                                       fg_color=fg, corner_radius=4,
                                       font=ctk.CTkFont(size=12))
                    lbl.grid(row=r_i, column=c_i, padx=2, pady=2, sticky="ew")
                    result_rows.append(lbl)

                if row["status"] == "available":
                    def make_issue(cid):
                        return lambda: self._quick_issue(cid)
                    btn = ctk.CTkButton(table_frame, text="Issue", width=90, height=28,
                                        fg_color="#27ae60",
                                        command=make_issue(row["copy_id"]))
                    btn.grid(row=r_i, column=4, padx=2, pady=2)
                    result_rows.append(btn)
                else:
                    lbl2 = ctk.CTkLabel(table_frame, text="Unavailable",
                                        text_color="gray", width=90)
                    lbl2.grid(row=r_i, column=4, padx=2, pady=2)
                    result_rows.append(lbl2)

        ctk.CTkButton(search_frame, text="Search", height=36, width=100,
                      command=search).grid(row=0, column=4, padx=16)
        title_entry.bind("<Return>", lambda e: search())

    def _quick_issue(self, copy_id):
        self._show_issue(prefill_copy_id=copy_id)

    # ══════════════════════════════════════════════════════════════════════════
    # ISSUE BOOK
    # ══════════════════════════════════════════════════════════════════════════

    def _show_issue(self, prefill_copy_id=None):
        self._clear_content()
        self._page_header("Issue Book", "Issue a book to a member")

        frame = ctk.CTkFrame(self.content, corner_radius=10)
        frame.pack(fill="x", padx=24, pady=(0, 16))
        frame.columnconfigure(1, weight=1)

        # Load available copies
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute("""SELECT bc.copy_id, bc.serial_no, b.title, b.author
                               FROM book_copies bc JOIN books b ON b.book_id=bc.book_id
                               WHERE bc.status='available' ORDER BY b.title""")
                copies = cur.fetchall()
            conn.close()
        except:
            copies = []

        copy_options = [f"{c['title']} — {c['serial_no']}" for c in copies]
        copy_ids     = [c["copy_id"] for c in copies]

        def label(text, row):
            ctk.CTkLabel(frame, text=text, font=ctk.CTkFont(size=13),
                         anchor="w").grid(row=row, column=0, padx=20, pady=10, sticky="w")

        label("Select Book Copy *", 0)
        copy_var = ctk.StringVar(value=copy_options[0] if copy_options else "No copies available")
        copy_menu = ctk.CTkOptionMenu(frame, values=copy_options or ["No copies available"],
                                      variable=copy_var, width=380)
        copy_menu.grid(row=0, column=1, padx=20, pady=10, sticky="w")

        if prefill_copy_id and prefill_copy_id in copy_ids:
            idx = copy_ids.index(prefill_copy_id)
            copy_var.set(copy_options[idx])

        label("Membership ID *", 1)
        mem_entry = ctk.CTkEntry(frame, width=280, height=36, placeholder_text="e.g. MEM-0001")
        mem_entry.grid(row=1, column=1, padx=20, pady=10, sticky="w")

        label("Issue Date *", 2)
        issue_entry = ctk.CTkEntry(frame, width=180, height=36)
        issue_entry.insert(0, str(date.today()))
        issue_entry.grid(row=2, column=1, padx=20, pady=10, sticky="w")

        label("Return Date *", 3)
        from datetime import timedelta
        ret_entry = ctk.CTkEntry(frame, width=180, height=36)
        ret_entry.insert(0, str(date.today() + timedelta(days=15)))
        ret_entry.grid(row=3, column=1, padx=20, pady=10, sticky="w")

        label("Remarks", 4)
        remarks_entry = ctk.CTkEntry(frame, width=380, height=36, placeholder_text="Optional…")
        remarks_entry.grid(row=4, column=1, padx=20, pady=10, sticky="w")

        status_lbl = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(size=12))
        status_lbl.grid(row=5, column=0, columnspan=2, pady=4)

        def do_issue():
            if not copies:
                status_lbl.configure(text="No available copies.", text_color="#e74c3c"); return
            sel_idx  = copy_options.index(copy_var.get())
            copy_id  = copy_ids[sel_idx]
            mem_id   = mem_entry.get().strip()
            issue_dt = issue_entry.get().strip()
            ret_dt   = ret_entry.get().strip()
            remarks  = remarks_entry.get().strip()

            if not mem_id or not issue_dt or not ret_dt:
                status_lbl.configure(text="All fields except Remarks are required.", text_color="#e74c3c"); return

            try:
                i_date = date.fromisoformat(issue_dt)
                r_date = date.fromisoformat(ret_dt)
            except ValueError:
                status_lbl.configure(text="Invalid date format. Use YYYY-MM-DD.", text_color="#e74c3c"); return

            if i_date < date.today():
                status_lbl.configure(text="Issue date cannot be in the past.", text_color="#e74c3c"); return
            if (r_date - i_date).days > 15:
                status_lbl.configure(text="Return date cannot exceed 15 days.", text_color="#e74c3c"); return

            try:
                conn = get_connection()
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM members WHERE membership_id=%s AND status='active'", (mem_id,))
                    member = cur.fetchone()
                    if not member:
                        status_lbl.configure(text="No active member found.", text_color="#e74c3c")
                        conn.close(); return

                    cur.execute("SELECT * FROM book_copies bc JOIN books b ON b.book_id=bc.book_id WHERE bc.copy_id=%s", (copy_id,))
                    copy = cur.fetchone()
                    if not copy or copy["status"] != "available":
                        status_lbl.configure(text="Copy not available.", text_color="#e74c3c")
                        conn.close(); return

                    cur.execute("""INSERT INTO transactions
                                   (book_id, member_id, copy_id, issue_date, due_date, status, remarks)
                                   VALUES (%s,%s,%s,%s,%s,'issued',%s)""",
                                (copy["book_id"], member["member_id"], copy_id,
                                 i_date, r_date, remarks or None))
                    cur.execute("UPDATE book_copies SET status='issued' WHERE copy_id=%s", (copy_id,))
                    cur.execute("UPDATE books SET available_copies=available_copies-1 WHERE book_id=%s", (copy["book_id"],))
                conn.commit()
                conn.close()
                status_lbl.configure(text="✅ Book issued successfully!", text_color="#2ecc71")
                from tkinter import messagebox
                messagebox.showinfo("Success", f"Book issued to {member['full_name']} (Due: {r_date})")
                self._show_issue()
            except Exception as e:
                status_lbl.configure(text=f"Error: {e}", text_color="#e74c3c")

        ctk.CTkButton(frame, text="Issue Book", height=42, width=180,
                      fg_color="#27ae60", hover_color="#2ecc71",
                      font=ctk.CTkFont(size=14, weight="bold"),
                      command=do_issue).grid(row=6, column=1, padx=20, pady=16, sticky="w")

    # ══════════════════════════════════════════════════════════════════════════
    # RETURN BOOK
    # ══════════════════════════════════════════════════════════════════════════

    def _show_return(self):
        self._clear_content()
        self._page_header("Return Book", "Process a book return")

        frame = ctk.CTkFrame(self.content, corner_radius=10)
        frame.pack(fill="x", padx=24, pady=(0, 16))
        frame.columnconfigure(1, weight=1)

        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute("""SELECT t.transaction_id, b.title, bc.serial_no,
                                      m.full_name, m.membership_id, t.issue_date, t.due_date
                               FROM transactions t
                               JOIN books b ON b.book_id=t.book_id
                               JOIN book_copies bc ON bc.copy_id=t.copy_id
                               JOIN members m ON m.member_id=t.member_id
                               WHERE t.status='issued' ORDER BY t.due_date""")
                txns = cur.fetchall()
            conn.close()
        except:
            txns = []

        tx_options = [f"{t['title']} — {t['serial_no']} | {t['membership_id']} (Due:{t['due_date']})" for t in txns]
        tx_ids     = [t["transaction_id"] for t in txns]

        def label(text, row):
            ctk.CTkLabel(frame, text=text, font=ctk.CTkFont(size=13),
                         anchor="w").grid(row=row, column=0, padx=20, pady=10, sticky="w")

        label("Select Transaction *", 0)
        tx_var = ctk.StringVar(value=tx_options[0] if tx_options else "No issued books")
        tx_menu = ctk.CTkOptionMenu(frame, values=tx_options or ["No issued books"],
                                    variable=tx_var, width=500,
                                    command=lambda v: _fill_dates(v))
        tx_menu.grid(row=0, column=1, padx=20, pady=10, sticky="w")

        label("Actual Return Date *", 1)
        ret_entry = ctk.CTkEntry(frame, width=180, height=36)
        ret_entry.insert(0, str(date.today()))
        ret_entry.grid(row=1, column=1, padx=20, pady=10, sticky="w")

        label("Remarks", 2)
        remarks_entry = ctk.CTkEntry(frame, width=380, height=36, placeholder_text="Optional…")
        remarks_entry.grid(row=2, column=1, padx=20, pady=10, sticky="w")

        fine_lbl = ctk.CTkLabel(frame, text="Fine: ₹0.00",
                                 font=ctk.CTkFont(size=14, weight="bold"),
                                 text_color="#e74c3c")
        fine_lbl.grid(row=3, column=1, padx=20, pady=4, sticky="w")

        status_lbl = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(size=12))
        status_lbl.grid(row=4, column=0, columnspan=2, pady=4)

        def _fill_dates(v):
            if not tx_options: return
            idx  = tx_options.index(v)
            tx   = txns[idx]
            fine = max(0, (date.today() - tx["due_date"]).days) * 5
            fine_lbl.configure(text=f"Estimated Fine: ₹{fine:.2f}",
                                text_color="#e74c3c" if fine > 0 else "#2ecc71")

        if txns:
            _fill_dates(tx_options[0])

        def do_return():
            if not txns:
                status_lbl.configure(text="No transactions to return.", text_color="#e74c3c"); return
            idx    = tx_options.index(tx_var.get())
            tx_id  = tx_ids[idx]
            tx     = txns[idx]
            ret_dt = ret_entry.get().strip()
            remarks = remarks_entry.get().strip()

            try:
                r_date = date.fromisoformat(ret_dt)
            except ValueError:
                status_lbl.configure(text="Invalid date. Use YYYY-MM-DD.", text_color="#e74c3c"); return

            overdue_days = max(0, (r_date - tx["due_date"]).days)
            fine_amount  = overdue_days * 5.0

            if fine_amount > 0:
                from tkinter import messagebox
                pay = messagebox.askyesno("Fine Due",
                    f"This book is {overdue_days} day(s) overdue.\nFine: ₹{fine_amount:.2f}\n\nMark fine as paid?")
                if not pay:
                    status_lbl.configure(text="Return cancelled. Fine must be paid first.", text_color="#e74c3c"); return

            try:
                conn = get_connection()
                with conn.cursor() as cur:
                    cur.execute("SELECT copy_id, book_id FROM transactions WHERE transaction_id=%s", (tx_id,))
                    tx_row = cur.fetchone()
                    cur.execute("UPDATE transactions SET return_date=%s, status='returned', remarks=%s WHERE transaction_id=%s",
                                (r_date, remarks or None, tx_id))
                    cur.execute("UPDATE book_copies SET status='available' WHERE copy_id=%s", (tx_row["copy_id"],))
                    cur.execute("UPDATE books SET available_copies=available_copies+1 WHERE book_id=%s", (tx_row["book_id"],))
                    if fine_amount > 0:
                        cur.execute("""INSERT INTO fines (transaction_id, fine_amount, fine_paid, remarks, paid_at)
                                       VALUES (%s,%s,TRUE,%s,NOW())""",
                                    (tx_id, fine_amount, remarks or None))
                conn.commit()
                conn.close()
                from tkinter import messagebox
                messagebox.showinfo("Success", "Book returned successfully!")
                self._show_return()
            except Exception as e:
                status_lbl.configure(text=f"Error: {e}", text_color="#e74c3c")

        ctk.CTkButton(frame, text="Confirm Return", height=42, width=180,
                      fg_color="#e67e22", hover_color="#f39c12",
                      font=ctk.CTkFont(size=14, weight="bold"),
                      command=do_return).grid(row=5, column=1, padx=20, pady=16, sticky="w")

    # ══════════════════════════════════════════════════════════════════════════
    # ALL TRANSACTIONS
    # ══════════════════════════════════════════════════════════════════════════

    def _show_transactions(self):
        self._clear_content()
        self._page_header("All Transactions", "View all issue/return records")
        self._show_table(
            query="""SELECT t.transaction_id AS ID, b.title AS Book,
                            bc.serial_no AS Serial, m.full_name AS Member,
                            t.issue_date AS Issued, t.due_date AS Due,
                            t.return_date AS Returned, t.status AS Status
                     FROM transactions t
                     JOIN books b ON b.book_id=t.book_id
                     JOIN book_copies bc ON bc.copy_id=t.copy_id
                     JOIN members m ON m.member_id=t.member_id
                     ORDER BY t.transaction_id DESC LIMIT 200""",
            col_widths=[50, 200, 110, 160, 100, 100, 100, 90]
        )

    # ══════════════════════════════════════════════════════════════════════════
    # REPORTS
    # ══════════════════════════════════════════════════════════════════════════

    def _show_books_report(self):
        self._clear_content()
        self._page_header("Master List of Books")
        self._show_table(
            query="SELECT book_id AS ID, title AS Title, author AS Author, category AS Category, isbn AS ISBN, available_copies AS Available, total_copies AS Total FROM books ORDER BY title",
            col_widths=[50, 240, 180, 120, 120, 80, 60]
        )

    def _show_memberships_report(self):
        self._clear_content()
        self._page_header("Master List of Memberships")
        self._show_table(
            query="""SELECT m.membership_id AS MemberID, m.full_name AS Name,
                            m.email AS Email, m.phone AS Phone,
                            m.membership_start AS Start, m.membership_end AS End,
                            m.status AS Status,
                            COALESCE(SUM(CASE WHEN f.fine_paid=FALSE THEN f.fine_amount ELSE 0 END),0) AS PendingFine
                     FROM members m
                     LEFT JOIN transactions t ON t.member_id=m.member_id
                     LEFT JOIN fines f ON f.transaction_id=t.transaction_id
                     GROUP BY m.member_id ORDER BY m.membership_id""",
            col_widths=[90, 160, 180, 110, 100, 100, 80, 100]
        )

    def _show_active_issues(self):
        self._clear_content()
        self._page_header("Active Issues", "Books currently issued")
        self._show_table(
            query="""SELECT bc.serial_no AS Serial, b.title AS Book,
                            m.membership_id AS MemberID, m.full_name AS Member,
                            t.issue_date AS Issued, t.due_date AS Due
                     FROM transactions t
                     JOIN books b ON b.book_id=t.book_id
                     JOIN book_copies bc ON bc.copy_id=t.copy_id
                     JOIN members m ON m.member_id=t.member_id
                     WHERE t.status='issued' ORDER BY t.due_date""",
            col_widths=[110, 220, 100, 160, 100, 100]
        )

    def _show_overdue(self):
        self._clear_content()
        self._page_header("Overdue Returns", "Books past their due date")
        today = str(date.today())
        self._show_table(
            query=f"""SELECT bc.serial_no AS Serial, b.title AS Book,
                             m.membership_id AS MemberID, m.full_name AS Member,
                             t.issue_date AS Issued, t.due_date AS Due,
                             DATEDIFF('{today}', t.due_date) AS OverdueDays,
                             DATEDIFF('{today}', t.due_date)*5 AS Fine
                      FROM transactions t
                      JOIN books b ON b.book_id=t.book_id
                      JOIN book_copies bc ON bc.copy_id=t.copy_id
                      JOIN members m ON m.member_id=t.member_id
                      WHERE t.status='issued' AND t.due_date < '{today}'
                      ORDER BY t.due_date""",
            col_widths=[110, 200, 100, 160, 100, 100, 100, 80]
        )

    # ══════════════════════════════════════════════════════════════════════════
    # MAINTENANCE — ADD BOOK
    # ══════════════════════════════════════════════════════════════════════════

    def _show_add_book(self):
        self._clear_content()
        self._page_header("Add Book", "Add a new book to the library")

        frame = ctk.CTkFrame(self.content, corner_radius=10)
        frame.pack(fill="x", padx=24, pady=(0, 16))
        frame.columnconfigure(1, weight=1)

        fields = [("Title *", ""), ("Author *", ""), ("Category", ""), ("ISBN", ""), ("Total Copies *", "1")]
        entries = {}
        for i, (lbl, default) in enumerate(fields):
            ctk.CTkLabel(frame, text=lbl, font=ctk.CTkFont(size=13),
                         anchor="w").grid(row=i, column=0, padx=20, pady=10, sticky="w")
            e = ctk.CTkEntry(frame, width=340, height=36)
            if default:
                e.insert(0, default)
            e.grid(row=i, column=1, padx=20, pady=10, sticky="w")
            entries[lbl] = e

        status_lbl = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(size=12))
        status_lbl.grid(row=len(fields), column=0, columnspan=2, pady=4)

        def do_add():
            title  = entries["Title *"].get().strip()
            author = entries["Author *"].get().strip()
            cat    = entries["Category"].get().strip()
            isbn   = entries["ISBN"].get().strip()
            try:
                copies = int(entries["Total Copies *"].get().strip())
            except ValueError:
                status_lbl.configure(text="Total copies must be a number.", text_color="#e74c3c"); return

            if not title or not author:
                status_lbl.configure(text="Title and Author are required.", text_color="#e74c3c"); return

            try:
                conn = get_connection()
                with conn.cursor() as cur:
                    cur.execute("INSERT INTO books (title, author, category, isbn, total_copies, available_copies) VALUES (%s,%s,%s,%s,%s,%s)",
                                (title, author, cat or None, isbn or None, copies, copies))
                    book_id = cur.lastrowid
                    for i in range(1, copies + 1):
                        serial = f"BK-{book_id:03d}-{i:03d}"
                        cur.execute("INSERT INTO book_copies (book_id, serial_no, status) VALUES (%s,%s,'available')",
                                    (book_id, serial))
                conn.commit()
                conn.close()
                status_lbl.configure(text=f"✅ '{title}' added with {copies} copies!", text_color="#2ecc71")
                for e in entries.values():
                    e.delete(0, "end")
                entries["Total Copies *"].insert(0, "1")
            except Exception as e:
                status_lbl.configure(text=f"Error: {e}", text_color="#e74c3c")

        ctk.CTkButton(frame, text="Add Book", height=42, width=160,
                      fg_color="#27ae60", hover_color="#2ecc71",
                      font=ctk.CTkFont(size=14, weight="bold"),
                      command=do_add).grid(row=len(fields)+1, column=1, padx=20, pady=16, sticky="w")

    # ══════════════════════════════════════════════════════════════════════════
    # MAINTENANCE — UPDATE BOOK
    # ══════════════════════════════════════════════════════════════════════════

    def _show_update_book(self):
        self._clear_content()
        self._page_header("Update Book", "Edit book details")

        search_frame = ctk.CTkFrame(self.content, corner_radius=10)
        search_frame.pack(fill="x", padx=24, pady=(0, 12))

        ctk.CTkLabel(search_frame, text="Search Book:",
                     font=ctk.CTkFont(size=13)).grid(row=0, column=0, padx=16, pady=16)
        s_entry = ctk.CTkEntry(search_frame, width=320, height=36, placeholder_text="Enter title…")
        s_entry.grid(row=0, column=1, padx=8, pady=16)

        edit_frame = ctk.CTkFrame(self.content, corner_radius=10)
        entries = {}
        book_id_var = ctk.StringVar()

        def load_book():
            for w in edit_frame.winfo_children():
                w.destroy()
            title = s_entry.get().strip()
            if not title: return
            try:
                conn = get_connection()
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM books WHERE title LIKE %s LIMIT 1", (f"%{title}%",))
                    book = cur.fetchone()
                conn.close()
            except:
                book = None

            if not book:
                ctk.CTkLabel(edit_frame, text="Book not found.", text_color="gray").pack(pady=20)
                edit_frame.pack(fill="x", padx=24)
                return

            book_id_var.set(str(book["book_id"]))
            edit_frame.columnconfigure(1, weight=1)
            fields = [("Title *", book["title"]), ("Author *", book["author"]),
                      ("Category", book["category"] or ""), ("ISBN", book["isbn"] or "")]
            for i, (lbl, val) in enumerate(fields):
                ctk.CTkLabel(edit_frame, text=lbl, font=ctk.CTkFont(size=13),
                             anchor="w").grid(row=i, column=0, padx=20, pady=10, sticky="w")
                e = ctk.CTkEntry(edit_frame, width=340, height=36)
                e.insert(0, val)
                e.grid(row=i, column=1, padx=20, pady=10, sticky="w")
                entries[lbl] = e

            status_lbl = ctk.CTkLabel(edit_frame, text="", font=ctk.CTkFont(size=12))
            status_lbl.grid(row=len(fields), column=0, columnspan=2, pady=4)

            def do_update():
                t = entries["Title *"].get().strip()
                a = entries["Author *"].get().strip()
                c = entries["Category"].get().strip()
                isn = entries["ISBN"].get().strip()
                if not t or not a:
                    status_lbl.configure(text="Title and Author required.", text_color="#e74c3c"); return
                try:
                    conn = get_connection()
                    with conn.cursor() as cur:
                        cur.execute("UPDATE books SET title=%s, author=%s, category=%s, isbn=%s WHERE book_id=%s",
                                    (t, a, c or None, isn or None, book_id_var.get()))
                    conn.commit()
                    conn.close()
                    status_lbl.configure(text="✅ Book updated!", text_color="#2ecc71")
                except Exception as e:
                    status_lbl.configure(text=f"Error: {e}", text_color="#e74c3c")

            ctk.CTkButton(edit_frame, text="Save Changes", height=42, width=160,
                          fg_color="#2980b9", font=ctk.CTkFont(size=14, weight="bold"),
                          command=do_update).grid(row=len(fields)+1, column=1, padx=20, pady=16, sticky="w")
            edit_frame.pack(fill="x", padx=24)

        ctk.CTkButton(search_frame, text="Load", height=36, width=80,
                      command=load_book).grid(row=0, column=2, padx=12)

    # ══════════════════════════════════════════════════════════════════════════
    # MAINTENANCE — ADD MEMBER
    # ══════════════════════════════════════════════════════════════════════════

    def _show_add_member(self):
        self._clear_content()
        self._page_header("Add Member", "Register a new library member")

        frame = ctk.CTkFrame(self.content, corner_radius=10)
        frame.pack(fill="x", padx=24, pady=(0, 16))
        frame.columnconfigure(1, weight=1)

        from datetime import timedelta
        fields = [("Full Name *", ""), ("Email *", ""), ("Phone *", ""),
                  ("Membership Start *", str(date.today()))]
        entries = {}
        for i, (lbl, default) in enumerate(fields):
            ctk.CTkLabel(frame, text=lbl, font=ctk.CTkFont(size=13),
                         anchor="w").grid(row=i, column=0, padx=20, pady=10, sticky="w")
            e = ctk.CTkEntry(frame, width=340, height=36)
            if default:
                e.insert(0, default)
            e.grid(row=i, column=1, padx=20, pady=10, sticky="w")
            entries[lbl] = e

        ctk.CTkLabel(frame, text="Duration *", font=ctk.CTkFont(size=13),
                     anchor="w").grid(row=len(fields), column=0, padx=20, pady=10, sticky="w")
        dur_var = ctk.StringVar(value="6months")
        dur_frame = ctk.CTkFrame(frame, fg_color="transparent")
        dur_frame.grid(row=len(fields), column=1, padx=20, sticky="w")
        for val, lbl in [("6months","6 Months"),("1year","1 Year"),("2years","2 Years")]:
            ctk.CTkRadioButton(dur_frame, text=lbl, variable=dur_var,
                               value=val).pack(side="left", padx=8)

        status_lbl = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(size=12))
        status_lbl.grid(row=len(fields)+1, column=0, columnspan=2, pady=4)

        def do_add():
            from datetime import timedelta
            name  = entries["Full Name *"].get().strip()
            email = entries["Email *"].get().strip()
            phone = entries["Phone *"].get().strip()
            start = entries["Membership Start *"].get().strip()

            if not all([name, email, phone, start]):
                status_lbl.configure(text="All fields are required.", text_color="#e74c3c"); return
            try:
                s_date = date.fromisoformat(start)
            except:
                status_lbl.configure(text="Invalid date. Use YYYY-MM-DD.", text_color="#e74c3c"); return

            days_map = {"6months": 180, "1year": 365, "2years": 730}
            e_date = s_date + timedelta(days=days_map[dur_var.get()])

            try:
                conn = get_connection()
                with conn.cursor() as cur:
                    cur.execute("SELECT membership_id FROM members ORDER BY member_id DESC LIMIT 1")
                    last = cur.fetchone()
                    num  = int(last["membership_id"].split("-")[1]) + 1 if last and last["membership_id"] else 1
                    mid  = f"MEM-{num:04d}"
                    cur.execute("""INSERT INTO members (full_name, email, phone, membership_start,
                                   membership_end, status, membership_id)
                                   VALUES (%s,%s,%s,%s,%s,'active',%s)""",
                                (name, email, phone, s_date, e_date, mid))
                conn.commit()
                conn.close()
                status_lbl.configure(text=f"✅ Member added! ID: {mid}", text_color="#2ecc71")
                for e in entries.values():
                    e.delete(0, "end")
                entries["Membership Start *"].insert(0, str(date.today()))
            except Exception as e:
                status_lbl.configure(text=f"Error: {e}", text_color="#e74c3c")

        ctk.CTkButton(frame, text="Add Member", height=42, width=160,
                      fg_color="#27ae60", hover_color="#2ecc71",
                      font=ctk.CTkFont(size=14, weight="bold"),
                      command=do_add).grid(row=len(fields)+2, column=1, padx=20, pady=16, sticky="w")

    # ══════════════════════════════════════════════════════════════════════════
    # MAINTENANCE — UPDATE MEMBER
    # ══════════════════════════════════════════════════════════════════════════

    def _show_update_member(self):
        self._clear_content()
        self._page_header("Update Member", "Extend or cancel membership")

        search_frame = ctk.CTkFrame(self.content, corner_radius=10)
        search_frame.pack(fill="x", padx=24, pady=(0, 12))
        ctk.CTkLabel(search_frame, text="Membership ID:",
                     font=ctk.CTkFont(size=13)).grid(row=0, column=0, padx=16, pady=16)
        mid_entry = ctk.CTkEntry(search_frame, width=200, height=36, placeholder_text="MEM-0001")
        mid_entry.grid(row=0, column=1, padx=8)

        detail_frame = ctk.CTkFrame(self.content, corner_radius=10)

        def load_member():
            for w in detail_frame.winfo_children():
                w.destroy()
            mid = mid_entry.get().strip()
            if not mid: return
            try:
                conn = get_connection()
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM members WHERE membership_id=%s", (mid,))
                    m = cur.fetchone()
                conn.close()
            except:
                m = None

            if not m:
                ctk.CTkLabel(detail_frame, text="Member not found.", text_color="gray").pack(pady=20)
                detail_frame.pack(fill="x", padx=24)
                return

            detail_frame.columnconfigure(1, weight=1)
            info = [("Name", m["full_name"]), ("Email", m["email"] or "–"),
                    ("Phone", m["phone"] or "–"), ("End Date", str(m["membership_end"])),
                    ("Status", m["status"])]
            for i, (k, v) in enumerate(info):
                ctk.CTkLabel(detail_frame, text=f"{k}:", font=ctk.CTkFont(size=13, weight="bold"),
                             anchor="w").grid(row=i, column=0, padx=20, pady=6, sticky="w")
                ctk.CTkLabel(detail_frame, text=v, anchor="w").grid(row=i, column=1, padx=8, sticky="w")

            from datetime import timedelta
            dur_var = ctk.StringVar(value="6months")
            ctk.CTkLabel(detail_frame, text="Extend By:", font=ctk.CTkFont(size=13),
                         anchor="w").grid(row=len(info), column=0, padx=20, pady=10, sticky="w")
            rf = ctk.CTkFrame(detail_frame, fg_color="transparent")
            rf.grid(row=len(info), column=1, sticky="w")
            for val, lbl in [("6months","6 Months"),("1year","1 Year"),("2years","2 Years")]:
                ctk.CTkRadioButton(rf, text=lbl, variable=dur_var, value=val).pack(side="left", padx=8)

            status_lbl = ctk.CTkLabel(detail_frame, text="", font=ctk.CTkFont(size=12))
            status_lbl.grid(row=len(info)+1, column=0, columnspan=2, pady=4)

            def do_extend():
                days_map = {"6months": 180, "1year": 365, "2years": 730}
                new_end = m["membership_end"] + timedelta(days=days_map[dur_var.get()])
                try:
                    conn = get_connection()
                    with conn.cursor() as cur:
                        cur.execute("UPDATE members SET membership_end=%s, status='active' WHERE member_id=%s",
                                    (new_end, m["member_id"]))
                    conn.commit()
                    conn.close()
                    status_lbl.configure(text=f"✅ Extended to {new_end}", text_color="#2ecc71")
                except Exception as e:
                    status_lbl.configure(text=f"Error: {e}", text_color="#e74c3c")

            def do_cancel():
                from tkinter import messagebox
                if messagebox.askyesno("Confirm", f"Cancel membership for {m['full_name']}?"):
                    try:
                        conn = get_connection()
                        with conn.cursor() as cur:
                            cur.execute("UPDATE members SET status='expired' WHERE member_id=%s", (m["member_id"],))
                        conn.commit()
                        conn.close()
                        status_lbl.configure(text="✅ Membership cancelled.", text_color="#e67e22")
                    except Exception as e:
                        status_lbl.configure(text=f"Error: {e}", text_color="#e74c3c")

            btn_frame = ctk.CTkFrame(detail_frame, fg_color="transparent")
            btn_frame.grid(row=len(info)+2, column=1, padx=20, pady=16, sticky="w")
            ctk.CTkButton(btn_frame, text="Extend", height=40, width=130,
                          fg_color="#2980b9", command=do_extend).pack(side="left", padx=4)
            ctk.CTkButton(btn_frame, text="Cancel Membership", height=40, width=160,
                          fg_color="#c0392b", command=do_cancel).pack(side="left", padx=4)

            detail_frame.pack(fill="x", padx=24)

        ctk.CTkButton(search_frame, text="Find", height=36, width=80,
                      command=load_member).grid(row=0, column=2, padx=12)

    # ══════════════════════════════════════════════════════════════════════════
    # USER MANAGEMENT
    # ══════════════════════════════════════════════════════════════════════════

    def _show_user_mgmt(self):
        self._clear_content()
        self._page_header("User Management", "Add and manage system users")

        top = ctk.CTkFrame(self.content, fg_color="transparent")
        top.pack(fill="both", expand=True, padx=24)
        top.columnconfigure(0, weight=1)
        top.columnconfigure(1, weight=1)

        # Add user form
        add_frame = ctk.CTkFrame(top, corner_radius=10)
        add_frame.grid(row=0, column=0, padx=(0, 8), sticky="nsew", pady=4)
        ctk.CTkLabel(add_frame, text="Add New User",
                     font=ctk.CTkFont(size=15, weight="bold")).pack(padx=16, pady=(16, 8), anchor="w")

        ctk.CTkLabel(add_frame, text="Username *", anchor="w").pack(padx=16, fill="x")
        u_entry = ctk.CTkEntry(add_frame, height=36); u_entry.pack(padx=16, pady=(2, 10), fill="x")

        ctk.CTkLabel(add_frame, text="Password *", anchor="w").pack(padx=16, fill="x")
        p_entry = ctk.CTkEntry(add_frame, show="•", height=36); p_entry.pack(padx=16, pady=(2, 10), fill="x")

        ctk.CTkLabel(add_frame, text="Role *", anchor="w").pack(padx=16, fill="x")
        role_var = ctk.StringVar(value="librarian")
        rf = ctk.CTkFrame(add_frame, fg_color="transparent")
        rf.pack(padx=16, pady=(2, 16), anchor="w")
        ctk.CTkRadioButton(rf, text="Admin",     variable=role_var, value="admin").pack(side="left", padx=8)
        ctk.CTkRadioButton(rf, text="Librarian", variable=role_var, value="librarian").pack(side="left", padx=8)

        add_status = ctk.CTkLabel(add_frame, text="", font=ctk.CTkFont(size=12))
        add_status.pack(padx=16)

        def do_add_user():
            from werkzeug.security import generate_password_hash
            u = u_entry.get().strip()
            p = p_entry.get().strip()
            if not u or not p:
                add_status.configure(text="Username and password required.", text_color="#e74c3c"); return
            try:
                conn = get_connection()
                with conn.cursor() as cur:
                    cur.execute("INSERT INTO users (username, password, role) VALUES (%s,%s,%s)",
                                (u, generate_password_hash(p), role_var.get()))
                conn.commit()
                conn.close()
                add_status.configure(text=f"✅ User '{u}' created!", text_color="#2ecc71")
                u_entry.delete(0, "end"); p_entry.delete(0, "end")
                self._show_user_mgmt()
            except Exception as e:
                add_status.configure(text=f"Error: {e}", text_color="#e74c3c")

        ctk.CTkButton(add_frame, text="Create User", height=40,
                      fg_color="#27ae60", command=do_add_user).pack(padx=16, pady=12, fill="x")

        # Users list
        list_frame = ctk.CTkFrame(top, corner_radius=10)
        list_frame.grid(row=0, column=1, padx=(8, 0), sticky="nsew", pady=4)
        ctk.CTkLabel(list_frame, text="All Users",
                     font=ctk.CTkFont(size=15, weight="bold")).pack(padx=16, pady=(16, 8), anchor="w")
        self._show_table(
            query="SELECT user_id AS ID, username AS Username, role AS Role, created_at AS Created FROM users ORDER BY user_id",
            col_widths=[50, 160, 100, 160],
            parent=list_frame
        )

    # ══════════════════════════════════════════════════════════════════════════
    # REUSABLE TABLE COMPONENT
    # ══════════════════════════════════════════════════════════════════════════

    def _show_table(self, query, col_widths, parent=None):
        container = parent or self.content
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute(query)
                rows = cur.fetchall()
            conn.close()
            if not rows:
                ctk.CTkLabel(container, text="No data found.",
                             text_color="gray",
                             font=ctk.CTkFont(size=13)).pack(pady=30)
                return
            headers = list(rows[0].keys())
        except Exception as e:
            ctk.CTkLabel(container, text=f"Error: {e}",
                         text_color="#e74c3c").pack(pady=20)
            return

        table = ctk.CTkScrollableFrame(container, corner_radius=10)
        table.pack(fill="both", expand=True, padx=24 if parent is None else 12,
                   pady=(0, 16))

        # Headers
        for c_i, (h, w) in enumerate(zip(headers, col_widths)):
            ctk.CTkLabel(table, text=h, width=w,
                         font=ctk.CTkFont(size=12, weight="bold"),
                         fg_color=("gray75", "gray25"),
                         corner_radius=4).grid(row=0, column=c_i, padx=2, pady=(0, 4), sticky="ew")

        # Rows
        for r_i, row in enumerate(rows, start=1):
            bg = ("gray92", "gray18") if r_i % 2 == 0 else ("white", "gray15")
            for c_i, (key, w) in enumerate(zip(headers, col_widths)):
                val = str(row[key]) if row[key] is not None else "–"
                ctk.CTkLabel(table, text=val, width=w,
                             fg_color=bg, corner_radius=0,
                             font=ctk.CTkFont(size=11)).grid(
                                 row=r_i, column=c_i, padx=2, pady=1, sticky="ew")
