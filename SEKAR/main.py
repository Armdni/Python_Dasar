"""Entry point aplikasi desktop SEKAR."""
import tkinter as tk
from tkinter import messagebox

from database import DatabaseHandler
from login_gui import HalamanLogin
from gui import AplikasiSEKAR


def main():
    root = tk.Tk()
    root.withdraw()
    try:
        database = DatabaseHandler()

        def open_application(user):
            root.deiconify()
            AplikasiSEKAR(root, database, user)

        HalamanLogin(root, database, open_application)
        root.mainloop()
    except Exception as exc:
        try:
            messagebox.showerror("SEKAR - Kesalahan aplikasi", str(exc))
        finally:
            root.destroy()
        raise


if __name__ == "__main__":
    main()
