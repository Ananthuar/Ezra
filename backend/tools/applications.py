
import shutil
import subprocess
import threading


class EzraApplications:

    def __init__(self):

        self.applications = {
            "browser": [
                ["zen-browser"],
                ["xdg-open", "https://www.google.com"],
            ],

            "terminal": [
                ["konsole"],
                ["kitty"],
                ["alacritty"],
                ["xterm"],
            ],

            "file manager": [
                ["dolphin"],
                ["nautilus"],
                ["thunar"],
            ],

            "calculator": [
                ["kcalc"],
                ["gnome-calculator"],
                ["qalculate-gtk"],
            ],

            "text editor": [
                ["kate"],
                ["kwrite"],
                ["gedit"],
                ["mousepad"],
            ],

            "settings": [
                ["systemsettings"],
                ["gnome-control-center"],
            ],

            "code editor": [
                ["antigravity"],
                ["code"],
                ["codium"],
            ],

            "antigravity": [
                ["antigravity"],
            ],

            "media player": [
                ["mpv", "--idle=yes", "--force-window=yes"],
                ["vlc"],
                ["haruna"],
            ],

            "system monitor": [
                ["plasma-systemmonitor"],
                ["gnome-system-monitor"],
            ],

            "screenshot": [
                ["flameshot", "gui"],
            ],

            "audio settings": [
                ["pavucontrol"],
            ],

            "notes": [
                ["xournalpp"],
            ],

            "virtual machine manager": [
                ["virt-manager"],
            ],

            "bluetooth": [
                ["blueman-manager"],
            ],

            "crashsense": [
                ["crashsense"],
            ],
        }

        self.aliases = {
            "zen": "browser",
            "zen browser": "browser",
            "web browser": "browser",
            "internet": "browser",
            "files": "file manager",
            "file explorer": "file manager",
            "dolphin": "file manager",
            "konsole": "terminal",
            "kate": "text editor",
            "notepad": "text editor",
            "system settings": "settings",
            "ide": "code editor",
            "task manager": "system monitor",
            "mpv": "media player",
            "video player": "media player",
            "flameshot": "screenshot",
            "volume settings": "audio settings",
            "sound settings": "audio settings",
            "pavucontrol": "audio settings",
            "xournal": "notes",
            "xournal++": "notes",
            "virtual machines": "virtual machine manager",
            "virt-manager": "virtual machine manager",
            "bluetooth manager": "bluetooth",
            "crash sense": "crashsense",
        }

    def normalize_name(self, name):

        name = " ".join(name.lower().split())

        return self.aliases.get(name, name)

    def find_command(self, name):

        name = self.normalize_name(name)

        for command in self.applications.get(name, []):

            executable = shutil.which(command[0])

            if executable:
                return [executable, *command[1:]]

        return None

    def list_applications(self):

        return {
            name: self.find_command(name) is not None
            for name in self.applications
        }

    def open_application(self, name):

        name = self.normalize_name(name)

        if name not in self.applications:
            return {
                "success": False,
                "message": f"{name} is not a supported application."
            }

        errors = []

        for command in self.applications[name]:

            executable = shutil.which(command[0])

            if executable is None:
                continue

            try:

                process = subprocess.Popen(
                    [executable, *command[1:]],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    start_new_session=True,
                )

                try:
                    return_code = process.wait(timeout=0.5)

                    if return_code != 0:
                        errors.append(
                            f"{command[0]} exited with code "
                            f"{return_code}"
                        )
                        continue

                except subprocess.TimeoutExpired:

                    threading.Thread(
                        target=process.wait,
                        daemon=True,
                    ).start()

                return {
                    "success": True,
                    "application": name,
                    "pid": process.pid,
                    "message": f"Launch requested for {name}."
                }

            except OSError as error:

                errors.append(str(error))

        if errors:
            return {
                "success": False,
                "application": name,
                "message": "; ".join(errors),
            }

        return {
            "success": False,
            "message": f"No supported executable found for {name}."
        }
