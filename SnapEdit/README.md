📸 SnapEdit

A sleek, lightweight screenshot editor for Ubuntu 26.04, built with Python and PySide6. Optimized for GNOME and high-refresh-rate displays.
✨ Features

    GNOME Portal Integration: Seamlessly triggers the native system screenshot tool.

    Layer-based Editing: Draw rectangles, circles, and insert text without modifying the original image permanently.

    Undo System: Quickly revert mistakes with a reliable undo history.

    High-DPI & Multi-Monitor Support: Tailored to handle mixed refresh rates (e.g., 165Hz + 60Hz) without flickering.

    Minimalist UI: Clean interface with intuitive icons and descriptive tooltips.

🚀 Getting Started
1. Prerequisites

You need the GObject Introspection development files installed on your system:
Bash

sudo apt update
sudo apt install libgirepository-2.0-dev

2. Installation

Clone the repository and set up a virtual environment:
Bash

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install requirements
pip install -r requirements.txt

3. Running the App

To ensure graphical stability and avoid transparency issues on Wayland, use the following command:
Bash

QT_QPA_PLATFORM=xcb python print.py

🖥️ System Integration (Desktop Shortcut)

To make SnapEdit appear in your Application Menu and Dock, follow these steps:

    Create the shortcut file:
    Bash

    gedit ~/.local/share/applications/snapedit.desktop

    Paste the following content (Remember to replace /home/YOUR_USER/... with your actual file paths):
    Ini, TOML

    [Desktop Entry]
    Name=SnapEdit
    Comment=Capture and Edit Screenshots
    # Includes the fix for Wayland transparency/flickering
    Exec=env QT_QPA_PLATFORM=xcb /home/YOUR_USER/SnapEdit/venv/bin/python /home/YOUR_USER/SnapEdit/print.py
    Icon=camera-photo
    Terminal=false
    Type=Application
    Categories=Utility;Graphics;
    StartupWMClass=snapedit

    Grant execution permission:
    Bash

    chmod +x ~/.local/share/applications/snapedit.desktop

Now you can launch SnapEdit directly from your Ubuntu app drawer!
💡 Why is this setup important?

    The env Command: The QT_QPA_PLATFORM=xcb flag is crucial for avoiding rendering bugs on modern Linux graphics stacks.

    StartupWMClass: By setting this to snapedit, the system correctly links the running window to the Dock icon, preventing duplicate or generic icons.

    Production Ready: Detailed installation steps increase the project's credibility and help other developers contribute more easily.

🛠️ Tech Stack

    Language: Python 3.14+

    GUI Framework: PySide6 (Qt for Python)

    Communication: DBus (via PyGObject)

    Graphics Driver Support: Optimized for XWayland compatibility

🎨 Pro Tip

Want a custom look? Download a .png icon of your choice, save it in the project folder, and update the Icon= line in your .desktop file to point to that image's path!
