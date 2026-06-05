from tkinter import ttk


class Theme:
    BG_PRIMARY = '#f0f0f0'
    BG_SECONDARY = '#e8e8e8'
    BG_FIELD = '#ffffff'
    FG_PRIMARY = '#000000'
    FG_SECONDARY = '#333333'
    ACCENT_GREEN = '#009900'
    ACCENT_RED = '#cc0000'
    BORDER = '#cccccc'


def setup_theme(style):
    style.theme_use('clam')

    style.configure('TLabel', background=Theme.BG_PRIMARY, foreground=Theme.FG_PRIMARY,
                    font=('Segoe UI', 9))
    style.configure('TFrame', background=Theme.BG_PRIMARY, relief='flat', borderwidth=0)
    style.configure('TLabelFrame', background=Theme.BG_PRIMARY, foreground=Theme.FG_PRIMARY,
                    relief='groove', borderwidth=2)
    style.configure('TLabelFrame.Label', background=Theme.BG_PRIMARY, foreground=Theme.FG_PRIMARY,
                    font=('Segoe UI', 9, 'bold'))

    style.configure('TButton', background=Theme.BG_SECONDARY, foreground=Theme.FG_PRIMARY,
                    borderwidth=1, relief='raised', font=('Segoe UI', 9))
    style.map('TButton',
              background=[('active', '#d0d0d0'), ('pressed', '#c0c0c0')])

    style.configure('TEntry', fieldbackground=Theme.BG_FIELD, foreground=Theme.FG_PRIMARY,
                    borderwidth=1, relief='sunken', font=('Segoe UI', 9))

    style.configure('TCombobox', fieldbackground=Theme.BG_FIELD, background=Theme.BG_SECONDARY,
                    foreground=Theme.FG_PRIMARY, borderwidth=1, relief='sunken',
                    font=('Segoe UI', 9))

    style.configure('TNotebook', background=Theme.BG_PRIMARY, borderwidth=1)
    style.configure('TNotebook.Tab', background=Theme.BG_SECONDARY, foreground=Theme.FG_PRIMARY,
                    padding=[8, 4], borderwidth=1, relief='raised', font=('Segoe UI', 9))
    style.map('TNotebook.Tab',
              background=[('selected', Theme.BG_PRIMARY), ('active', '#d8d8d8')])

    style.configure('Treeview', background=Theme.BG_FIELD, foreground=Theme.FG_PRIMARY,
                    borderwidth=1, relief='sunken', font=('Segoe UI', 9))
    style.configure('Treeview.Heading', background=Theme.BG_SECONDARY, foreground=Theme.FG_PRIMARY,
                    borderwidth=1, relief='raised', font=('Segoe UI', 9, 'bold'))
    style.map('Treeview',
              background=[('selected', '#0078d4'), ('active', '#e8f4fd')])

    style.configure('Vertical.TScrollbar', background=Theme.BG_SECONDARY,
                    troughcolor=Theme.BG_PRIMARY, borderwidth=1, arrowcolor=Theme.FG_PRIMARY)
    style.configure('Horizontal.TScrollbar', background=Theme.BG_SECONDARY,
                    troughcolor=Theme.BG_PRIMARY, borderwidth=1, arrowcolor=Theme.FG_PRIMARY)
