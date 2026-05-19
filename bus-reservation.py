import tkinter as tk
from tkinter import messagebox
import sqlite3

conn = sqlite3.connect("bus_reservation.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS reservations(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    passenger_name TEXT,
    seat_number INTEGER UNIQUE
)
""")

conn.commit()


def book_ticket():

    name = name_entry.get()

    if name == "":
        messagebox.showerror("Error", "Enter Passenger Name")
        return

    selected_seat = None


    for seat, var in seat_vars.items():
        if var.get() == 1:
            selected_seat = seat
            break

    if selected_seat is None:
        messagebox.showerror("Error", "Select a Seat")
        return

    
    cursor.execute(
        "SELECT * FROM reservations WHERE seat_number=?",
        (selected_seat,)
    )

    result = cursor.fetchone()

    if result:
        messagebox.showerror(
            "Error",
            f"Seat {selected_seat} already booked!"
        )
        return

    cursor.execute("""
    INSERT INTO reservations(passenger_name, seat_number)
    VALUES (?, ?)
    """, (name, selected_seat))

    conn.commit()

    messagebox.showinfo(
        "Success",
        f"Seat {selected_seat} booked successfully!"
    )

    name_entry.delete(0, tk.END)

    clear_selections()
    refresh_seats()
    show_reservations()


def cancel_ticket():

    selected = listbox.curselection()

    if not selected:
        messagebox.showerror(
            "Error",
            "Select a booking to cancel"
        )
        return

    booking = listbox.get(selected[0])


    seat_number = int(booking.split("Seat No: ")[1])

    confirm = messagebox.askyesno(
        "Confirm Cancellation",
        f"Cancel Seat {seat_number} booking?"
    )

    if confirm:

        cursor.execute(
            "DELETE FROM reservations WHERE seat_number=?",
            (seat_number,)
        )

        conn.commit()

        messagebox.showinfo(
            "Cancelled",
            f"Seat {seat_number} booking cancelled"
        )

        refresh_seats()
        show_reservations()
def show_reservations():

    listbox.delete(0, tk.END)

    cursor.execute("SELECT * FROM reservations")

    records = cursor.fetchall()

    for row in records:

        record = f"Passenger: {row[1]} | Seat No: {row[2]}"

        listbox.insert(tk.END, record)

def refresh_seats():
    for seat, checkbox in seat_checkbuttons.items():

        checkbox.config(
            state="normal",
            bg="lightgreen"
        )

    cursor.execute("SELECT seat_number FROM reservations")

    booked = cursor.fetchall()

    booked_seats = [seat[0] for seat in booked]

    for seat in booked_seats:

        seat_checkbuttons[seat].config(
            state="disabled",
            bg="red"
        )


def clear_selections():

    for var in seat_vars.values():
        var.set(0)

root = tk.Tk()
root.title("Bus Reservation System")
root.geometry("750x700")
root.config(bg="lightblue")
title = tk.Label(
    root,
    text="Bus Reservation System",
    font=("Arial", 20, "bold"),
    bg="lightblue"
)

title.pack(pady=10)
tk.Label(
    root,
    text="Passenger Name",
    font=("Arial", 12),
    bg="lightblue"
).pack()

name_entry = tk.Entry(root, width=30)
name_entry.pack(pady=5)
seat_frame = tk.Frame(root, bg="lightblue")
seat_frame.pack(pady=20)
seat_vars = {}
seat_checkbuttons = {}
seat_number = 1
for row in range(6):
    for col in range(6):
        var = tk.IntVar()

        cb = tk.Checkbutton(
            seat_frame,
            text=f"Seat {seat_number}",
            variable=var,
            width=10,
            bg="lightgreen"
        )

        cb.grid(
            row=row,
            column=col,
            padx=10,
            pady=10
        )

        seat_vars[seat_number] = var

        seat_checkbuttons[seat_number] = cb

        seat_number += 1
book_btn = tk.Button(
    root,
    text="Book Ticket",
    command=book_ticket,
    bg="green",
    fg="white",
    width=20,
    font=("Arial", 12, "bold")
)

book_btn.pack(pady=10)

cancel_btn = tk.Button(
    root,
    text="Cancel Ticket",
    command=cancel_ticket,
    bg="red",
    fg="white",
    width=20,
    font=("Arial", 12, "bold")
)

cancel_btn.pack(pady=5)
tk.Label(
    root,
    text="Booked Tickets",
    font=("Arial", 14, "bold"),
    bg="lightblue"
).pack()

listbox = tk.Listbox(
    root,
    width=60,
    height=12
)
listbox.pack(pady=10)
refresh_seats()
show_reservations()
root.mainloop()
conn.close()