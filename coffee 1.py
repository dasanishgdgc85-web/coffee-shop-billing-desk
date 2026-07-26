from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox


class CoffeeShopApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Brew & Bean Coffee")
        self.root.geometry("1100x720")
        self.root.minsize(980, 640)
        self.root.configure(bg="#F4EFE8")

        self.items = {
            "Espresso": {"price": 160, "qty": tk.IntVar(value=0)},
            "Cappuccino": {"price": 210, "qty": tk.IntVar(value=0)},
            "Latte": {"price": 230, "qty": tk.IntVar(value=0)},
            "Mocha": {"price": 250, "qty": tk.IntVar(value=0)},
            "Cold Brew": {"price": 220, "qty": tk.IntVar(value=0)},
            "Affogato": {"price": 280, "qty": tk.IntVar(value=0)},
        }

        self.customer_name = tk.StringVar()
        self.table_number = tk.StringVar()
        self.order_note = tk.StringVar()
        self.payment_method = tk.StringVar(value="UPI")
        self.upi_provider = tk.StringVar(value="GPay")
        self.upi_id = tk.StringVar()
        self.bill_ref = tk.StringVar(value="BILL-0001")
        self.payment_status = tk.StringVar(value="Payment not started")
        self.subtotal_var = tk.StringVar(value="₹0")
        self.tax_var = tk.StringVar(value="₹0")
        self.total_var = tk.StringVar(value="₹0")
        self.status_var = tk.StringVar(value="Choose items, then build the receipt.")

        self._build_styles()
        self._build_ui()
        self._refresh_summary()

    def _build_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background="#F4EFE8")
        style.configure("Card.TFrame", background="#FFFDF9")
        style.configure("DarkCard.TFrame", background="#2D221B")
        style.configure("TLabel", background="#F4EFE8", foreground="#2E2722", font=("Segoe UI", 10))
        style.configure("Title.TLabel", background="#F4EFE8", foreground="#1F1712", font=("Segoe UI", 24, "bold"))
        style.configure("SubTitle.TLabel", background="#F4EFE8", foreground="#7C6D61", font=("Segoe UI", 10))
        style.configure("Section.TLabel", background="#FFFDF9", foreground="#1F1712", font=("Segoe UI", 13, "bold"))
        style.configure("Accent.TLabel", background="#2D221B", foreground="#FFF7EF", font=("Segoe UI", 12, "bold"))
        style.configure("Price.TLabel", background="#FFFDF9", foreground="#8B5E3C", font=("Segoe UI", 11, "bold"))
        style.configure("Metric.TLabel", background="#FFFDF9", foreground="#1F1712", font=("Segoe UI", 20, "bold"))
        style.configure("Hint.TLabel", background="#FFFDF9", foreground="#7C6D61", font=("Segoe UI", 9))
        style.configure("Coffee.TButton", font=("Segoe UI", 10, "bold"), padding=(10, 8))
        style.map("Coffee.TButton", background=[("active", "#D39B6A")], foreground=[("disabled", "#B3A79D")])
        style.configure("Ghost.TButton", font=("Segoe UI", 10, "bold"), padding=(10, 8))
        style.configure("TEntry", padding=8)
        style.configure("Card.TLabelframe", background="#FFFDF9", borderwidth=0)
        style.configure("Card.TLabelframe.Label", background="#FFFDF9", foreground="#1F1712", font=("Segoe UI", 13, "bold"))

    def _build_ui(self):
        outer = ttk.Frame(self.root)
        outer.pack(fill="both", expand=True, padx=18, pady=18)

        hero = ttk.Frame(outer)
        hero.pack(fill="x", pady=(0, 16))

        left_hero = ttk.Frame(hero)
        left_hero.pack(side="left", fill="x", expand=True)

        ttk.Label(left_hero, text="Brew & Bean", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            left_hero,
            text="A clean coffee counter interface for fast ordering, receipt preview, and checkout totals.",
            style="SubTitle.TLabel",
            wraplength=640,
        ).pack(anchor="w", pady=(6, 0))

        stats = ttk.Frame(hero, style="DarkCard.TFrame")
        stats.pack(side="right", padx=(16, 0))
        stats.configure(padding=16)
        ttk.Label(stats, text="Today", style="Accent.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(stats, text="12 drinks", style="Accent.TLabel").grid(row=1, column=0, sticky="w", pady=(4, 0))
        ttk.Label(stats, text="Avg. prep: 4 min", style="Accent.TLabel").grid(row=2, column=0, sticky="w", pady=(4, 0))

        body = ttk.Frame(outer)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        menu_card = ttk.Frame(body, style="Card.TFrame")
        menu_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        menu_card.configure(padding=16)
        menu_card.columnconfigure(0, weight=1)
        menu_card.columnconfigure(1, weight=1)
        menu_card.rowconfigure(1, weight=1)

        ttk.Label(menu_card, text="Menu", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(menu_card, text="Adjust quantities and the order summary updates instantly.", style="Hint.TLabel").grid(row=0, column=1, sticky="e")

        grid = ttk.Frame(menu_card, style="Card.TFrame")
        grid.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(14, 0))
        for index, (name, data) in enumerate(self.items.items()):
            r = index // 2
            c = index % 2
            card = ttk.Frame(grid, style="Card.TFrame")
            card.grid(row=r, column=c, sticky="nsew", padx=8, pady=8, ipadx=12, ipady=12)
            grid.columnconfigure(c, weight=1)

            ttk.Label(card, text=name, style="Section.TLabel").pack(anchor="w")
            ttk.Label(card, text=f"₹{data['price']}", style="Price.TLabel").pack(anchor="w", pady=(2, 10))

            counter = ttk.Frame(card, style="Card.TFrame")
            counter.pack(anchor="w")
            ttk.Button(counter, text="-", style="Coffee.TButton", command=lambda item=name: self._change_qty(item, -1)).pack(side="left")
            ttk.Label(counter, textvariable=data["qty"], style="Metric.TLabel", width=4, anchor="center").pack(side="left", padx=10)
            ttk.Button(counter, text="+", style="Coffee.TButton", command=lambda item=name: self._change_qty(item, 1)).pack(side="left")

        sidebar = ttk.Frame(body)
        sidebar.grid(row=0, column=1, sticky="nsew")
        sidebar.rowconfigure(5, weight=1)

        customer_card = ttk.Frame(sidebar, style="Card.TFrame")
        customer_card.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        customer_card.configure(padding=16)
        customer_card.columnconfigure(1, weight=1)
        ttk.Label(customer_card, text="Customer Details", style="Section.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(customer_card, text="Name", style="Hint.TLabel").grid(row=1, column=0, sticky="w", pady=(12, 4))
        ttk.Entry(customer_card, textvariable=self.customer_name).grid(row=1, column=1, sticky="ew", pady=(12, 4))
        ttk.Label(customer_card, text="Table", style="Hint.TLabel").grid(row=2, column=0, sticky="w", pady=(8, 4))
        ttk.Entry(customer_card, textvariable=self.table_number).grid(row=2, column=1, sticky="ew", pady=(8, 4))
        ttk.Label(customer_card, text="Note", style="Hint.TLabel").grid(row=3, column=0, sticky="w", pady=(8, 4))
        ttk.Entry(customer_card, textvariable=self.order_note).grid(row=3, column=1, sticky="ew", pady=(8, 4))

        summary_card = ttk.Frame(sidebar, style="Card.TFrame")
        summary_card.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        summary_card.configure(padding=16)
        summary_card.columnconfigure(1, weight=1)
        ttk.Label(summary_card, text="Order Summary", style="Section.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(summary_card, text="Subtotal", style="Hint.TLabel").grid(row=1, column=0, sticky="w", pady=(14, 6))
        ttk.Label(summary_card, textvariable=self.subtotal_var, style="Metric.TLabel").grid(row=1, column=1, sticky="e", pady=(14, 6))
        ttk.Label(summary_card, text="Tax (5%)", style="Hint.TLabel").grid(row=2, column=0, sticky="w", pady=6)
        ttk.Label(summary_card, textvariable=self.tax_var, style="Metric.TLabel").grid(row=2, column=1, sticky="e", pady=6)
        ttk.Label(summary_card, text="Total", style="Hint.TLabel").grid(row=3, column=0, sticky="w", pady=(6, 0))
        ttk.Label(summary_card, textvariable=self.total_var, style="Metric.TLabel").grid(row=3, column=1, sticky="e", pady=(6, 0))

        checkout_card = ttk.Frame(sidebar, style="DarkCard.TFrame")
        checkout_card.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        checkout_card.configure(padding=16)
        checkout_card.columnconfigure(1, weight=1)
        ttk.Label(checkout_card, text="Checkout", style="Accent.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(checkout_card, text="Bill Ref", style="Accent.TLabel").grid(row=1, column=0, sticky="w", pady=(10, 2))
        ttk.Label(checkout_card, textvariable=self.bill_ref, style="Accent.TLabel").grid(row=1, column=1, sticky="e", pady=(10, 2))
        ttk.Label(checkout_card, text="Status", style="Accent.TLabel").grid(row=2, column=0, sticky="w", pady=(2, 10))
        ttk.Label(checkout_card, textvariable=self.payment_status, style="Accent.TLabel").grid(row=2, column=1, sticky="e", pady=(2, 10))

        quick_actions = ttk.Frame(checkout_card, style="DarkCard.TFrame")
        quick_actions.grid(row=3, column=0, columnspan=2, sticky="ew")
        quick_actions.columnconfigure(0, weight=1)
        quick_actions.columnconfigure(1, weight=1)
        ttk.Button(quick_actions, text="Pay Now", style="Coffee.TButton", command=self._process_payment).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Button(quick_actions, text="Print Bill", style="Ghost.TButton", command=self._print_bill).grid(row=0, column=1, sticky="ew", padx=(8, 0))

        payment_card = ttk.Frame(sidebar, style="Card.TFrame")
        payment_card.grid(row=3, column=0, sticky="ew", pady=(0, 14))
        payment_card.configure(padding=16)
        payment_card.columnconfigure(1, weight=1)
        ttk.Label(payment_card, text="Payment", style="Section.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")

        ttk.Label(payment_card, text="Method", style="Hint.TLabel").grid(row=1, column=0, sticky="w", pady=(12, 6))
        method_row = ttk.Frame(payment_card, style="Card.TFrame")
        method_row.grid(row=1, column=1, sticky="ew", pady=(12, 6))
        for label in ("UPI", "Card", "Cash"):
            ttk.Radiobutton(method_row, text=label, value=label, variable=self.payment_method).pack(side="left", padx=(0, 8))

        ttk.Label(payment_card, text="UPI App", style="Hint.TLabel").grid(row=2, column=0, sticky="w", pady=6)
        provider_row = ttk.Frame(payment_card, style="Card.TFrame")
        provider_row.grid(row=2, column=1, sticky="ew", pady=6)
        for label in ("GPay", "PhonePe", "Paytm", "BHIM"):
            ttk.Radiobutton(provider_row, text=label, value=label, variable=self.upi_provider).pack(side="left", padx=(0, 8))

        ttk.Label(payment_card, text="UPI ID", style="Hint.TLabel").grid(row=3, column=0, sticky="w", pady=6)
        ttk.Entry(payment_card, textvariable=self.upi_id).grid(row=3, column=1, sticky="ew", pady=6)
        ttk.Label(payment_card, text="Use the checkout panel above to complete payment or print the bill.", style="Hint.TLabel", wraplength=280).grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))

        actions = ttk.Frame(sidebar)
        actions.grid(row=4, column=0, sticky="ew", pady=(0, 14))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        ttk.Button(actions, text="Build Receipt", style="Coffee.TButton", command=self._build_receipt).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Button(actions, text="Reset Order", style="Ghost.TButton", command=self._reset).grid(row=0, column=1, sticky="ew", padx=(8, 0))

        receipt_card = ttk.Frame(sidebar, style="Card.TFrame")
        receipt_card.grid(row=5, column=0, sticky="nsew")
        receipt_card.configure(padding=16)
        receipt_card.rowconfigure(1, weight=1)
        receipt_card.columnconfigure(0, weight=1)
        receipt_header = ttk.Frame(receipt_card, style="Card.TFrame")
        receipt_header.grid(row=0, column=0, sticky="ew")
        receipt_header.columnconfigure(0, weight=1)
        ttk.Label(receipt_header, text="Receipt Preview", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(receipt_header, textvariable=self.bill_ref, style="Hint.TLabel").grid(row=0, column=1, sticky="e")
        self.receipt = tk.Text(receipt_card, height=18, wrap="word", relief="flat", bg="#FFF9F2", fg="#2E2722", insertbackground="#2E2722", font=("Consolas", 10))
        self.receipt.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        self.receipt.configure(state="disabled")

        footer = ttk.Frame(outer)
        footer.pack(fill="x", pady=(14, 0))
        ttk.Label(footer, textvariable=self.status_var, style="SubTitle.TLabel").pack(side="left")
        ttk.Label(footer, text="Fresh coffee. Clean workflow. Faster counter service.", style="SubTitle.TLabel").pack(side="right")

    def _change_qty(self, item_name: str, delta: int):
        current_qty = self.items[item_name]["qty"].get()
        new_qty = max(0, current_qty + delta)
        self.items[item_name]["qty"].set(new_qty)
        self._refresh_summary()

    def _refresh_summary(self):
        subtotal = sum(data["price"] * data["qty"].get() for data in self.items.values())
        tax = round(subtotal * 0.05)
        total = subtotal + tax
        self.subtotal_var.set(f"₹{subtotal}")
        self.tax_var.set(f"₹{tax}")
        self.total_var.set(f"₹{total}")

    def _new_bill_ref(self):
        return datetime.now().strftime("BILL-%Y%m%d-%H%M%S")

    def _build_receipt(self):
        lines = []
        subtotal = 0
        for name, data in self.items.items():
            qty = data["qty"].get()
            if qty <= 0:
                continue
            line_total = qty * data["price"]
            subtotal += line_total
            lines.append(f"{name:<14} x{qty:<2}  ₹{line_total}")

        if not lines:
            messagebox.showinfo("No items selected", "Add at least one drink before building a receipt.")
            return

        tax = round(subtotal * 0.05)
        total = subtotal + tax
        customer = self.customer_name.get().strip() or "Walk-in Customer"
        table = self.table_number.get().strip() or "-"
        note = self.order_note.get().strip() or "-"
        bill_ref = self._new_bill_ref()
        self.bill_ref.set(bill_ref)
        bill_time = datetime.now().strftime("%d %b %Y, %I:%M %p")

        receipt_text = [
            "Brew & Bean Coffee",
            "=" * 28,
            f"Bill Ref: {bill_ref}",
            f"Printed: {bill_time}",
            f"Customer: {customer}",
            f"Table: {table}",
            f"Note: {note}",
            "",
            *lines,
            "",
            f"Subtotal : ₹{subtotal}",
            f"Tax (5%) : ₹{tax}",
            f"Total    : ₹{total}",
            "=" * 28,
            "Thank you for visiting!",
        ]

        self.receipt.configure(state="normal")
        self.receipt.delete("1.0", "end")
        self.receipt.insert("1.0", "\n".join(receipt_text))
        self.receipt.configure(state="disabled")
        self.status_var.set("Receipt generated successfully.")
        self.payment_status.set("Bill ready for payment")
        self._refresh_summary()

    def _print_bill(self):
        bill_text = self.receipt.get("1.0", "end-1c").strip()
        if not bill_text:
            self._build_receipt()
            bill_text = self.receipt.get("1.0", "end-1c").strip()

        if not bill_text:
            return

        bill_file = Path(__file__).with_name("coffee_bill.txt")
        bill_file.write_text(bill_text + "\n", encoding="utf-8")
        self.status_var.set(f"Bill saved to {bill_file.name}.")
        self.payment_status.set("Bill printed to file")
        messagebox.showinfo("Bill printed", f"Bill saved as {bill_file.name} in this folder.")

    def _process_payment(self):
        try:
            total = int(self.total_var.get().replace("₹", "").strip())
        except ValueError:
            total = 0

        if total <= 0:
            messagebox.showinfo("No total", "Build a bill before starting payment.")
            return

        method = self.payment_method.get()
        if method == "UPI":
            upi_id = self.upi_id.get().strip()
            if "@" not in upi_id or len(upi_id) < 5:
                messagebox.showerror("UPI required", "Enter a valid UPI ID like name@okhdfc.")
                return

            provider = self.upi_provider.get()
            self.status_var.set(f"UPI payment requested via {provider} for ₹{total}.")
            self.payment_status.set(f"UPI via {provider}")
            messagebox.showinfo("UPI Payment", f"Payment request sent to {upi_id} using {provider}.")
            return

        if method == "Card":
            self.status_var.set(f"Card payment selected for ₹{total}.")
            self.payment_status.set("Card selected")
            messagebox.showinfo("Card Payment", "Card payment flow selected. Collect card details at the counter.")
            return

        self.status_var.set(f"Cash payment selected for ₹{total}.")
        self.payment_status.set("Cash selected")
        messagebox.showinfo("Cash Payment", "Cash payment selected. Please collect cash at the counter.")

    def _reset(self):
        for data in self.items.values():
            data["qty"].set(0)
        self.customer_name.set("")
        self.table_number.set("")
        self.order_note.set("")
        self.payment_method.set("UPI")
        self.upi_provider.set("GPay")
        self.upi_id.set("")
        self.bill_ref.set("BILL-READY")
        self.payment_status.set("Payment not started")
        self.receipt.configure(state="normal")
        self.receipt.delete("1.0", "end")
        self.receipt.configure(state="disabled")
        self.status_var.set("Order reset. Start a new coffee ticket.")
        self._refresh_summary()


def main():
    root = tk.Tk()
    CoffeeShopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()