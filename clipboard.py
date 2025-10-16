# This is a functional starter script for a GTK-based Clipboard Manager on Ubuntu.
# It implements the basic UI structure and the core clipboard listening functionality.
# NOTE: The paste-on-click feature requires 'xdotool' (sudo apt install xdotool).
# NOTE: The top-bar icon requires 'gir1.2-appindicator3-0.1' (sudo apt install gir1.2-appindicator3-0.1).

import gi  # type: ignore
gi.require_version('Gtk', '3.0')  # type: ignore
gi.require_version('AppIndicator3', '0.1')  # type: ignore
from gi.repository import Gtk, Gdk, GLib, AppIndicator3  # type: ignore
import os
import signal
# A maximum number of items to keep in history
MAX_HISTORY_ITEMS = 25

class EditDialog(Gtk.Dialog):
    """
    A dialog window for editing a clipboard text item.
    """
    def __init__(self, parent, title, initial_text):
        super().__init__(title=title, transient_for=parent, flags=0)
        self.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_OK, Gtk.ResponseType.OK
        )
        self.set_default_size(450, 250)
        self.set_border_width(10)

        # The main content area of the dialog
        box = self.get_content_area()
        
        scrolled_window = Gtk.ScrolledWindow()
        scrolled_window.set_hexpand(True)
        scrolled_window.set_vexpand(True)
        
        self.textview = Gtk.TextView()
        self.textbuffer = self.textview.get_buffer()
        self.textbuffer.set_text(initial_text)
        self.textview.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        scrolled_window.add(self.textview)

        box.add(scrolled_window)
        self.show_all()

    def get_text(self):
        """Returns the current text from the textview."""
        start_iter = self.textbuffer.get_start_iter()
        end_iter = self.textbuffer.get_end_iter()
        return self.textbuffer.get_text(start_iter, end_iter, True)


class ClipboardManagerWindow(Gtk.Window):
    def __init__(self):
        # --- Basic Window Setup ---
        super().__init__(title="Ubuntu Clipboard Manager")
        self.set_default_size(500, 600)
        self.set_position(Gtk.WindowPosition.CENTER)
        
        # --- NEW: Hide on close instead of quitting ---
        # We connect to "delete-event" which happens when 'X' is clicked.
        self.connect("delete-event", self.on_delete_event)

        # --- Data Storage ---
        self.clipboard_history = []

        # --- UI Components ---
        main_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        main_vbox.set_margin_top(10)
        main_vbox.set_margin_bottom(10)
        main_vbox.set_margin_start(10)
        main_vbox.set_margin_end(10)
        self.add(main_vbox)

        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Search clipboard history...")
        self.search_entry.connect("search-changed", self.on_search_changed)
        main_vbox.pack_start(self.search_entry, False, True, 0)

        scrolled_window = Gtk.ScrolledWindow()
        scrolled_window.set_hexpand(True)
        scrolled_window.set_vexpand(True)
        main_vbox.pack_start(scrolled_window, True, True, 0)

        self.history_listbox = Gtk.ListBox()
        self.history_listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.history_listbox.connect("row-selected", self.on_row_selected)
        scrolled_window.add(self.history_listbox)

        clear_button = Gtk.Button(label="Clear All History")
        clear_button.connect("clicked", self.on_clear_history)
        main_vbox.pack_start(clear_button, False, True, 0)

        # --- Clipboard Listening Logic ---
        self.clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        self.clipboard.connect("owner-change", self.on_clipboard_changed)
        self.fetch_initial_clipboard()

    def fetch_initial_clipboard(self):
        GLib.idle_add(self.on_clipboard_changed, self.clipboard, None)

    def on_clipboard_changed(self, clipboard, event):
        clipboard.request_text(self.on_text_received, None)

    def on_text_received(self, clipboard, text, data):
        if text and (not self.clipboard_history or text != self.clipboard_history[0]):
            self.clipboard_history.insert(0, text)
            if len(self.clipboard_history) > MAX_HISTORY_ITEMS:
                self.clipboard_history.pop()
            self.update_listbox()

    def update_listbox(self, filter_text=None):
        for child in self.history_listbox.get_children():
            self.history_listbox.remove(child)

        for item_text in self.clipboard_history:
            if filter_text and filter_text.lower() not in item_text.lower():
                continue

            row = Gtk.ListBoxRow()
            hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            row.add(hbox)

            label = Gtk.Label(label=item_text, xalign=0)
            label.set_line_wrap(True)
            label.set_selectable(True)
            hbox.pack_start(label, True, True, 0)

            button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
            hbox.pack_start(button_box, False, True, 0)

            edit_button = Gtk.Button.new_from_icon_name("document-edit-symbolic", Gtk.IconSize.BUTTON)
            edit_button.set_tooltip_text("Edit item")
            edit_button.connect("clicked", self.on_edit_button_clicked, item_text)
            button_box.pack_start(edit_button, False, True, 0)

            copy_button = Gtk.Button.new_from_icon_name("edit-copy-symbolic", Gtk.IconSize.BUTTON)
            copy_button.set_tooltip_text("Copy item")
            copy_button.connect("clicked", self.on_copy_button_clicked, item_text)
            button_box.pack_start(copy_button, False, True, 0)

            delete_button = Gtk.Button.new_from_icon_name("edit-delete-symbolic", Gtk.IconSize.BUTTON)
            delete_button.set_tooltip_text("Delete item")
            delete_button.connect("clicked", self.on_delete_button_clicked, item_text)
            button_box.pack_start(delete_button, False, True, 0)

            self.history_listbox.add(row)

        self.history_listbox.show_all()

    def on_search_changed(self, widget):
        filter_text = widget.get_text()
        self.update_listbox(filter_text)

    def on_row_selected(self, listbox, row):
        if row:
            hbox = row.get_child()
            label = hbox.get_children()[0]
            text_to_copy = label.get_text()
            
            self.clipboard.set_text(text_to_copy, -1)
            self.hide()
            
            def paste_action():
                os.system("xdotool key --clearmodifiers ctrl+v")
                return False
            
            GLib.timeout_add(150, paste_action)

    def on_clear_history(self, widget):
        self.clipboard_history.clear()
        self.update_listbox()
        print("Clipboard history cleared.")

    def on_copy_button_clicked(self, widget, text_to_copy):
        self.clipboard.set_text(text_to_copy, -1)
        print(f"Copied to clipboard: '{text_to_copy[:50]}...'")

    def on_delete_button_clicked(self, widget, text_to_delete):
        if text_to_delete in self.clipboard_history:
            self.clipboard_history.remove(text_to_delete)
            self.update_listbox()
            print(f"Deleted item: '{text_to_delete[:50]}...'")

    def on_edit_button_clicked(self, widget, old_text):
        dialog = EditDialog(self, "Edit Clipboard Item", old_text)
        response = dialog.run()

        if response == Gtk.ResponseType.OK:
            new_text = dialog.get_text()
            if old_text in self.clipboard_history:
                index = self.clipboard_history.index(old_text)
                self.clipboard_history[index] = new_text
                self.update_listbox()
                print("Item updated.")
        
        dialog.destroy()

    def on_delete_event(self, widget, event):
        """Called when the user clicks the 'X' button on the window."""
        self.hide()  # Hide the main window
        return True  # Prevent the default action (which is to destroy the window)

    def toggle_window_visibility(self, widget):
        """Shows or hides the main window."""
        if self.is_visible():
            self.hide()
        else:
            self.present() # 'present' brings the window to the front

class AppIndicator:
    def __init__(self, app_window):
        self.window = app_window
        # Unique ID, icon name, category
        self.indicator = AppIndicator3.Indicator.new(
            "clipboard-manager-indicator",
            "edit-paste", # A standard icon that should be available
            AppIndicator3.IndicatorCategory.APPLICATION_STATUS
        )
        self.indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
        
        # Create the menu
        self.menu = Gtk.Menu()
        
        # Show/Hide item
        item_toggle = Gtk.MenuItem(label="Show/Hide Manager")
        item_toggle.connect("activate", self.window.toggle_window_visibility)
        self.menu.append(item_toggle)

        # Separator
        item_sep = Gtk.SeparatorMenuItem()
        self.menu.append(item_sep)
        
        # Quit item
        item_quit = Gtk.MenuItem(label="Quit")
        item_quit.connect("activate", self.quit_app)
        self.menu.append(item_quit)
        
        self.menu.show_all()
        self.indicator.set_menu(self.menu)

    def quit_app(self, source):
        Gtk.main_quit()


# --- Main Application Execution ---
if __name__ == "__main__":
    # Allow closing with Ctrl+C in the terminal
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    
    win = ClipboardManagerWindow()
    indicator = AppIndicator(win)
    
    win.show_all()
    Gtk.main()

