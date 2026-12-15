import os, threading, time, tkinter as tk
from tkinter import ttk, filedialog, messagebox
import refcheck

class App(tk.Tk):
	def __init__(self):
		super().__init__()
		self.title("RefCheck – Reference Checker")
		self.geometry("560x330")
		self.path = tk.StringVar(); self.email = tk.StringVar(); self.s2 = tk.StringVar()
		pad = dict(padx=10, pady=4, sticky="w")
		ttk.Label(self, text="1. Choose your paper (.docx, .txt or .csv)").grid(row=0, column=0, columnspan=2, **pad)
		ttk.Entry(self, textvariable=self.path, width=52).grid(row=1, column=0, padx=10)
		ttk.Button(self, text="Browse…", command=self.browse).grid(row=1, column=1)
		ttk.Label(self, text="2. Your email (required, sent to the free databases)").grid(row=2, column=0, columnspan=2, **pad)
		ttk.Entry(self, textvariable=self.email, width=52).grid(row=3, column=0, padx=10)
		ttk.Label(self, text="3. Semantic Scholar key (optional, makes it faster)").grid(row=4, column=0, columnspan=2, **pad)
		ttk.Entry(self, textvariable=self.s2, width=52).grid(row=5, column=0, padx=10)
		self.btn = ttk.Button(self, text="Check references", command=self.start)
		self.btn.grid(row=6, column=0, **pad)
		self.bar = ttk.Progressbar(self, length=520); self.bar.grid(row=7, column=0, columnspan=2, padx=10, pady=6)
		self.status = ttk.Label(self, text="Ready."); self.status.grid(row=8, column=0, columnspan=2, **pad)
		
	def browse(self):
		p = filedialog.askopenfilename(filetypes=[("Papers", "*.docx *.txt *.csv")])
		if p: self.path.set(p)
		
	def start(self):
		if not os.path.isfile(self.path.get()) or "@" not in self.email.get():
			messagebox.showwarning("Missing info", "Choose a file and enter a valid email."); return
		self.btn.state(["disabled"])
		threading.Thread(target=self.run, daemon=True).start()
		
	def say(self, msg, val=None):
		self.after(0, lambda: (self.status.config(text=msg),
								val is not None and self.bar.config(value=val)))
		
	def run(self):
		try:
			src = self.path.get()
			out = os.path.splitext(src)[0] + "_reference_check.xlsx"
			c = refcheck.Client(self.email.get().strip(), self.s2.get().strip() or None)
			refs = refcheck.load_refs(src)
			rows = []
			for i, ref in enumerate(refs, 1):
				self.say("Checking reference %d of %d…" % (i, len(refs)), 100 * (i - 1) / len(refs))
				rows.append(refcheck.check_reference(c, i, ref)); time.sleep(0.2)
			refcheck.write_xlsx(rows, out)
			self.say("Done. Saved " + os.path.basename(out), 100)
			self.after(0, lambda: messagebox.showinfo("Finished", "Report saved next to your paper:\n" + out))
		except SystemExit as e:
			self.after(0, lambda: messagebox.showerror("Problem", str(e)))
		except Exception as e:
			self.after(0, lambda: messagebox.showerror("Unexpected error", str(e)))
		finally:
			self.after(0, lambda: self.btn.state(["!disabled"]))
			
if __name__ == "__main__":
	App().mainloop()