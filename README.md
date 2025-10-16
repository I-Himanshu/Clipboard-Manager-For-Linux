# Linux Clipboard Manager

A simple yet powerful clipboard manager for the Linux desktop, built with Python and GTK. This application keeps a history of items you copy, allowing you to easily find, edit, and paste them back into any application.

<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/2d8394d7-4e00-4769-9c25-288c74b2a025" />


## Features

- **📋 Clipboard History**: Automatically stores a history of text you copy
- **🔍 Instant Search**: Quickly filter through your clipboard history with real-time search
- **⚡ Click-to-Paste**: Click any item in the list to instantly paste it into your active window
- **✏️ Item Management**: Edit, copy, or delete individual clips with dedicated buttons
- **🖥️ Desktop Integration**: Runs in the background with a convenient icon in the top bar
- **⌨️ Global Shortcut**: Can be configured to open with a keyboard shortcut like `Super+V`

## How It Works

The application is built using a few core technologies:

- **Python 3**: The main programming language
- **GTK3**: The graphical toolkit used to create the user interface. We use the `PyGObject` library to interface with GTK from Python
- **AppIndicator**: A library that allows the application to create an icon in the system's top bar (indicator area)
- **xdotool**: A command-line utility that enables the "click-to-paste" feature by simulating a `Ctrl+V` key press

## Prerequisites

- Ubuntu 18.04 or later (or any Linux-based distribution)
- Python 3.6 or higher
- GTK3 and related libraries

## Installation

### 1. Install Dependencies

First, install the necessary system libraries. Open a terminal and run:

```bash
sudo apt update
sudo apt install python3-gi gir1.2-appindicator3-0.1 xdotool
```

### 2. Get the Code

Download the `clipboard_manager.py` file and save it to a dedicated folder on your computer:

```bash
mkdir ~/clipboard-manager
cd ~/clipboard-manager
# Download or copy the clipboard_manager.py file here
```

### 3. Make the Script Executable (Optional)

```bash
chmod +x clipboard_manager.py
```

## Usage

### Running from Terminal

Navigate to the folder where you saved the file and run:

```bash
cd ~/clipboard-manager
python3 clipboard_manager.py
```

The application will start and add an icon to your system tray. Click the icon to open the clipboard history window.

### Creating a Desktop Shortcut

To launch the application from your Activities menu:

1. Create a desktop entry file:
   ```bash
   nano ~/.local/share/applications/clipboard-manager.desktop
   ```

2. Add the following content (replace `/home/himanshu/clipboard-manager/clipboard_manager.py` with the actual full path):

   ```ini
   [Desktop Entry]
   Version=1.0
   Name=Clipboard Manager
   Comment=A simple manager for your clipboard history
   Exec=bash -c "/usr/bin/python3 /home/himanshu/clipboard-manager/clipboard_manager.py"
   Icon=edit-paste
   Terminal=false
   Type=Application
   Categories=Utility;
   ```

3. Save and close the file. The application should now appear in your Activities menu.

### Setting Up a Global Keyboard Shortcut

To open the app with a key combination like `Super+V`:

1. Go to **Settings** → **Keyboard** → **View and Customize Shortcuts**
2. Disable the default `Super+V` shortcut (used for notifications) if it exists
3. Scroll down to **Custom Shortcuts** and click **Add Shortcut**
4. Fill in the details:
   - **Name**: `Open Clipboard Manager`
   - **Command**: `bash -c "/usr/bin/python3 /home/himanshu/clipboard-manager/clipboard_manager.py"` (use the actual full path)
   - **Shortcut**: Press `Super` and `V` together
5. Click **Add**

Now you can press `Super+V` to instantly open your clipboard history!

## Configuration

### Auto-start on Login

To have the clipboard manager start automatically when you log in:

1. Open **Startup Applications** from your Activities menu
2. Click **Add**
3. Fill in:
   - **Name**: `Clipboard Manager`
   - **Command**: `/usr/bin/python3 /home/himanshu/clipboard-manager/clipboard_manager.py` (use the actual full path)
   - **Comment**: `Start clipboard manager on login`
4. Click **Add**

## Troubleshooting

### The app doesn't appear in the system tray

Make sure you have the AppIndicator extension installed:

```bash
sudo apt install gir1.2-appindicator3-0.1
```

### Click-to-paste doesn't work

Ensure `xdotool` is installed:

```bash
sudo apt install xdotool
```

### The application crashes on startup

Check if all dependencies are installed:

```bash
python3 -c "import gi; gi.require_version('Gtk', '3.0'); from gi.repository import Gtk"
```

If you see errors, reinstall the Python GTK bindings:

```bash
sudo apt install --reinstall python3-gi
```

## Limitations

- Currently only supports text clipboard content (no images or files)
- Requires X11 (may not work on Wayland sessions without XWayland)
- Paste functionality requires xdotool and an active window

## Contributing

Contributions are welcome! Feel free to submit issues, fork the repository, and create pull requests.

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Built with [PyGObject](https://pygobject.readthedocs.io/)
- Uses [xdotool](https://github.com/jordansissel/xdotool) for keyboard automation
- Inspired by clipboard managers like Clipit and Diodon

---
