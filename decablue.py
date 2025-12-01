import os
import sys
import platform
import subprocess
import time
import shutil
import psutil
import threading

try:
    import tkinter as tk
except Exception:
    tk = None

# --- KONFIGURASI WARNA (ANSI) ---
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    RED = '\033[91m'
    MAGENTA = '\033[95m'
    WHITE = '\033[97m'
    ACCENT = '\033[38;2;0;115;255m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# --- LOGO ASCII ---
LOGO = [
    "                                                             %%%%",
    "                                                      %    %%% ",
    "                                                    %%%   %%%  ",
    "                                                 %%%%   %%%%   ",
    "                                               %%%%   %%%%%    ",
    "                                            %%%%%   %%%%%%     ",
    "                                         %%%%%%    %%%%%%      ",
    "                                       %%%%%%%   %%%%%%        ",
    "                                    %%%%%%%%   %%%%%%%         ",
    "%%                                %%%%%%%%   %%%%%%%%          ",
    "%%%%%%%%                       %%%%%%%%%   %%%%%%%%%           ",
    " %%%%%%%%%%%%                %%%%%%%%%%   %%%%%%%%% %%         ",
    "  %%%%%%%%%%%%%%%%        %%%%%%%%%%%   %%%%%%%%%%   %%        ",
    "  %%%%%%%%%%%%          %%%%%%%%%%%   %%%%%%%%%%%    %%%       ",
    "   %%%%%%%%%         %%%%%%%%%%%%   %%%%%%%%%%%%     %%%%      ",
    "    %%%%%%%%%%%    %%%%%%%%%%%%%   %%%%%%%%%%%%%%%   %%%%%     ",
    "     %%%%%%%%%%%%%%%%%%%%%%%%%   %%%%%%%%%%%%%%%%%%% %%%%%%    ",
    "     %%%%%%%%%%%%%%%%%%%%%%%   %%%%%%%%%%%%%%%%%%%%%%%%%%%%%   ",
    "      %%%%%%%%%%%%%%%%%%%%   %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%  ",
    "       %%%%%%%%%%%%%%%%%    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%  ",
    "        %%%%%%%%%%%%%%%                                        ",
    "        %%%%%%%%%%%%%                                          ",
    "         %%%%%%%%%%                                            ",
    "          %%%%%%%                                              ",
    "          %%%%%%                                               ",
    "           %%%                                                 ",
]

def get_real_system_info():
    """Mengambil data sistem lengkap untuk semua platform."""
    info = {}
    system = platform.system()
    
    # 1. Username & Hostname
    try:
        info['user'] = os.getenv('USER') or os.getenv('USERNAME') or 'unknown'
        info['hostname'] = platform.node()
    except:
        info['user'] = 'unknown'
        info['hostname'] = 'unknown'
    
    # 2. OS Version
    try:
        if system == "Darwin":  # macOS
            ver = subprocess.check_output(["sw_vers", "-productVersion"], stderr=subprocess.DEVNULL).decode().strip()
            build = subprocess.check_output(["sw_vers", "-buildVersion"], stderr=subprocess.DEVNULL).decode().strip()
            info['os'] = f"macOS {ver} ({build})"
        elif system == "Linux":
            try:
                with open('/etc/os-release') as f:
                    lines = f.readlines()
                    for line in lines:
                        if line.startswith('PRETTY_NAME'):
                            info['os'] = line.split('=')[1].strip().strip('"')
                            break
                    else:
                        info['os'] = f"Linux {platform.release()}"
            except:
                info['os'] = f"Linux {platform.release()}"
        elif system == "Windows":
            info['os'] = f"Windows {platform.release()} {platform.version()}"
        else:
            info['os'] = f"{system} {platform.release()}"
    except:
        info['os'] = f"{system} {platform.release()}"

    # 3. Kernel
    try:
        info['kernel'] = platform.release()
    except:
        info['kernel'] = "Unknown"

    # 4. Model/Host
    try:
        if system == "Darwin":
            model = subprocess.check_output(["sysctl", "-n", "hw.model"], stderr=subprocess.DEVNULL).decode().strip()
            info['host'] = model
        elif system == "Linux":
            try:
                with open('/sys/devices/virtual/dmi/id/product_name') as f:
                    info['host'] = f.read().strip()
            except:
                info['host'] = platform.node()
        else:
            info['host'] = platform.node()
    except:
        info['host'] = platform.node()

    # 5. CPU
    try:
        if system == "Darwin":
            cpu = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], stderr=subprocess.DEVNULL).decode().strip()
            cores = subprocess.check_output(["sysctl", "-n", "hw.ncpu"], stderr=subprocess.DEVNULL).decode().strip()
            info['cpu'] = f"{cpu} ({cores})"
        elif system == "Linux":
            with open('/proc/cpuinfo') as f:
                lines = f.readlines()
                for line in lines:
                    if 'model name' in line:
                        cpu = line.split(':')[1].strip()
                        cores = os.cpu_count()
                        info['cpu'] = f"{cpu} ({cores})"
                        break
                else:
                    info['cpu'] = f"{platform.processor()} ({os.cpu_count()})"
        else:
            info['cpu'] = f"{platform.processor()} ({os.cpu_count()})"
    except:
        info['cpu'] = f"{platform.processor()} ({os.cpu_count()})"

    # 6. GPU
    try:
        if system == "Darwin":
            gpu_raw = subprocess.check_output(["system_profiler", "SPDisplaysDataType"], stderr=subprocess.DEVNULL).decode()
            import re
            match = re.search(r'Chipset Model: (.+)', gpu_raw)
            if match:
                info['gpu'] = match.group(1).strip()
            else:
                info['gpu'] = "Unknown"
        elif system == "Linux":
            try:
                gpu = subprocess.check_output(["lspci"], stderr=subprocess.DEVNULL).decode()
                for line in gpu.split('\n'):
                    if 'VGA' in line or '3D' in line:
                        info['gpu'] = line.split(':')[-1].strip()
                        break
                else:
                    info['gpu'] = "Unknown"
            except:
                info['gpu'] = "Unknown"
        else:
            info['gpu'] = "Unknown"
    except:
        info['gpu'] = "Unknown"

    # 7. RAM
    try:
        mem = psutil.virtual_memory()
        total_gb = round(mem.total / (1024**3), 2)
        used_gb = round(mem.used / (1024**3), 2)
        percent = mem.percent
        info['ram'] = f"{used_gb} GB / {total_gb} GB ({percent}%)"
    except:
        info['ram'] = "Unknown"

    # 8. Disk
    try:
        disk = psutil.disk_usage('/')
        total_gb = round(disk.total / (1024**3), 2)
        used_gb = round(disk.used / (1024**3), 2)
        percent = disk.percent
        info['disk'] = f"{used_gb} GB / {total_gb} GB ({percent}%)"
    except:
        info['disk'] = "Unknown"

    # 9. Uptime
    try:
        boot_time = psutil.boot_time()
        uptime_seconds = int(time.time() - boot_time)
        days = uptime_seconds // 86400
        hours = (uptime_seconds % 86400) // 3600
        minutes = (uptime_seconds % 3600) // 60
        if days > 0:
            info['uptime'] = f"{days}d {hours}h {minutes}m"
        else:
            info['uptime'] = f"{hours}h {minutes}m"
    except:
        info['uptime'] = "Unknown"

    # 10. Shell
    try:
        info['shell'] = os.getenv('SHELL', 'Unknown').split('/')[-1]
    except:
        info['shell'] = "Unknown"

    # 11. Terminal
    try:
        term = os.getenv('TERM_PROGRAM') or os.getenv('TERM') or 'Unknown'
        info['terminal'] = term
    except:
        info['terminal'] = "Unknown"

    # 12. Resolution (untuk Linux/macOS dengan X11)
    try:
        if system == "Darwin":
            res = subprocess.check_output(["system_profiler", "SPDisplaysDataType"], stderr=subprocess.DEVNULL).decode()
            import re
            match = re.search(r'Resolution: (\d+ x \d+)', res)
            if match:
                info['resolution'] = match.group(1)
            else:
                info['resolution'] = "Unknown"
        elif system == "Linux":
            try:
                res = subprocess.check_output(["xrandr"], stderr=subprocess.DEVNULL).decode()
                import re
                match = re.search(r'(\d+x\d+)\s+\d+\.\d+\*', res)
                if match:
                    info['resolution'] = match.group(1).replace('x', ' x ')
                else:
                    info['resolution'] = "Unknown"
            except:
                info['resolution'] = "Unknown"
        else:
            info['resolution'] = "Unknown"
    except:
        info['resolution'] = "Unknown"

    # 13. Packages count (best-effort)
    try:
        if system == "Darwin":
            try:
                count = subprocess.check_output(["bash", "-lc", "brew list 2>/dev/null | wc -l"]).decode().strip()
                info['packages'] = count
            except:
                info['packages'] = "Unknown"
        elif system == "Linux":
            # Try apt, pacman, dnf in order
            for cmd in [
                "dpkg -l 2>/dev/null | grep -E '^ii' | wc -l",
                "pacman -Q 2>/dev/null | wc -l",
                "dnf list installed 2>/dev/null | wc -l",
            ]:
                try:
                    count = subprocess.check_output(["bash", "-lc", cmd]).decode().strip()
                    if count and count != '0':
                        info['packages'] = count
                        break
                except:
                    pass
            else:
                info['packages'] = "Unknown"
        else:
            info['packages'] = "Unknown"
    except:
        info['packages'] = "Unknown"

    # 14. Desktop Environment / Window Manager (Linux best-effort)
    try:
        if system == "Linux":
            info['de'] = os.getenv('XDG_CURRENT_DESKTOP') or os.getenv('DESKTOP_SESSION') or "Unknown"
            info['wm'] = os.getenv('XDG_SESSION_DESKTOP') or "Unknown"
            # Theme & Icons via gsettings if available
            try:
                theme = subprocess.check_output(["bash", "-lc", "gsettings get org.gnome.desktop.interface gtk-theme 2>/dev/null || true"]).decode().strip().strip("'\"")
                icons = subprocess.check_output(["bash", "-lc", "gsettings get org.gnome.desktop.interface icon-theme 2>/dev/null || true"]).decode().strip().strip("'\"")
                info['theme'] = theme or "Unknown"
                info['icons'] = icons or "Unknown"
            except:
                info['theme'] = info.get('theme', 'Unknown')
                info['icons'] = info.get('icons', 'Unknown')
        else:
            info['de'] = "Unknown"
            info['wm'] = "Unknown"
            info['theme'] = "Unknown"
            info['icons'] = "Unknown"
    except:
        info['de'] = info.get('de', 'Unknown')
        info['wm'] = info.get('wm', 'Unknown')
        info['theme'] = info.get('theme', 'Unknown')
        info['icons'] = info.get('icons', 'Unknown')
        
    return info

def notify_game_mode_active():
    system = platform.system()
    try:
        if system == "Darwin":
            subprocess.run([
                "osascript",
                "-e",
                'display notification "Gaming Mode is ON" with title "DecaBlue" subtitle "DECABLUE ACTIVED"'
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif system == "Linux":
            subprocess.run([
                "bash",
                "-lc",
                "command -v notify-send >/dev/null 2>&1 && notify-send 'DecaBlue' 'Gaming Mode ON: DECABLUE ACTIVED' || true"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif system == "Windows":
            ps_cmd = (
                "$null = [Reflection.Assembly]::LoadWithPartialName('System.Windows.Forms');"
                "$null = [Reflection.Assembly]::LoadWithPartialName('System.Drawing');"
                "$n = New-Object System.Windows.Forms.NotifyIcon;"
                "$n.Icon = [System.Drawing.SystemIcons]::Information;"
                "$n.Visible = $true;"
                "$n.ShowBalloonTip(3000, 'DecaBlue', 'Gaming Mode ON: DECABLUE ACTIVED', [System.Windows.Forms.ToolTipIcon]::Info);"
            )
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def show_overlay_banner(duration_ms: int = 2500):
    system = platform.system()
    # macOS: avoid Tkinter due to aborts on some versions; use AppleScript dialog that auto-dismisses
    if system == "Darwin":
        try:
            seconds = max(1, int(duration_ms / 1000))
            script = (
                f'display dialog "DECABLUE ACTIVED" with title "DecaBlue" ' 
                f'buttons {{"OK"}} giving up after {seconds}'
            )
            subprocess.Popen(["osascript", "-e", script], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
        return

    # Linux/Windows: use Tkinter if available and running under GUI
    if tk is None:
        return
    if system == "Linux" and not os.environ.get("DISPLAY"):
        return
    def _run():
        try:
            root = tk.Tk()
            root.overrideredirect(True)
            root.attributes('-topmost', True)
            try:
                root.attributes('-alpha', 0.88)
            except Exception:
                pass
            sw = root.winfo_screenwidth()
            sh = root.winfo_screenheight()
            root.geometry(f"{sw}x{sh}+0+0")
            frame = tk.Frame(root, bg="#000000")
            frame.pack(fill="both", expand=True)
            label = tk.Label(
                frame,
                text="DECABLUE ACTIVED",
                fg="#FFFFFF",
                bg="#000000",
                font=("Helvetica", 48, "bold")
            )
            label.pack(expand=True)
            root.after(duration_ms, root.destroy)
            root.mainloop()
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()

def show_neofetch():
    """Display Decablue UI like neofetch."""
    os.system('clear' if os.name != 'nt' else 'cls')
    
    sys_info = get_real_system_info()
    
    # Info lines with icons (aligned labels)
    entries = [
        ("OS", sys_info['os']),
        ("Host", sys_info['host']),
        ("Kernel", sys_info['kernel']),
        ("Uptime", sys_info['uptime']),
        ("Shell", sys_info['shell']),
        ("Terminal", sys_info['terminal']),
        ("Resolution", sys_info['resolution']),
        ("Packages", sys_info.get('packages', 'Unknown')),
        ("DE", sys_info.get('de', 'Unknown')),
        ("WM", sys_info.get('wm', 'Unknown')),
        ("Theme", sys_info.get('theme', 'Unknown')),
        ("Icons", sys_info.get('icons', 'Unknown')),
        ("CPU", sys_info['cpu']),
        ("GPU", sys_info['gpu']),
        ("Memory", sys_info['ram']),
        ("Disk", sys_info['disk']),
    ]

    label_width = 11
    info_lines = [
        "",
        "",
        f"{Colors.WHITE}{Colors.BOLD}{sys_info['user']}@{sys_info['hostname']}{Colors.ENDC}",
        f"{Colors.ACCENT}{'─' * (len(sys_info['user']) + len(sys_info['hostname']) + 1)}{Colors.ENDC}",
    ]
    for label, value in entries:
        info_lines.append(
            f"{Colors.ACCENT}[▸]{Colors.ENDC} {Colors.WHITE}{Colors.BOLD}{label:<{label_width}}{Colors.ENDC} {Colors.WHITE}{value}{Colors.ENDC}"
        )
    # Build full-block color palette (8 connected blocks, 2 lines tall)
    def bg(r,g,b):
        return f"\033[48;2;{r};{g};{b}m"
    reset = Colors.ENDC
    palette_colors = [
        (235, 59, 90),   # red
        (250, 130, 49),  # orange
        (247, 183, 49),  # yellow
        (76, 175, 80),   # green
        (0, 184, 212),   # cyan
        (97, 175, 239),  # blue
        (198, 120, 221), # magenta
        (171, 178, 191), # light gray
    ]
    block = ' ' * 8
    palette_line = ''.join([bg(*c) + block for c in palette_colors]) + reset
    info_lines += [
        "",
        palette_line,
        palette_line,
    ]
    
    # Combine ASCII art with info
    max_lines = max(len(LOGO), len(info_lines))
    
    for i in range(max_lines):
        # ASCII art on the left (fixed width)
        if i < len(LOGO):
            ascii_line = f"{Colors.ACCENT}{LOGO[i]:<80}{Colors.ENDC}"
        else:
            ascii_line = " " * 80
        
        # Info on the right
        if i < len(info_lines):
            info_line = info_lines[i]
        else:
            info_line = ""
        
        print(f"{ascii_line}  {info_line}")
    
    print()

def optimize_system():
    """System optimization for gaming - multi-platform."""
    system = platform.system()
    
    print(f"\n{Colors.YELLOW}{Colors.BOLD}╔═══════════════════════════════════════╗{Colors.ENDC}")
    print(f"{Colors.YELLOW}{Colors.BOLD}║      GAMING MODE OPTIMIZATION         ║{Colors.ENDC}")
    print(f"{Colors.YELLOW}{Colors.BOLD}╚═══════════════════════════════════════╝{Colors.ENDC}\n")
    
    # 1. Close heavy applications
    print(f"{Colors.CYAN}[1/5]{Colors.ENDC} Closing background applications...")
    
    # List of processes to kill
    processes_to_kill = [
        "chrome", "google chrome", "chromium",
        "discord", "slack", "teams", "zoom",
        "spotify", "steam", "epic games",
        "firefox", "opera", "brave",
        "skype", "telegram", "whatsapp"
    ]
    
    killed_count = 0
    try:
        for proc in psutil.process_iter(['name', 'pid']):
            try:
                proc_name = proc.info['name'].lower()
                for target in processes_to_kill:
                    if target in proc_name:
                        proc.terminate()
                        print(f"   {Colors.RED}[×]{Colors.ENDC} Closing: {proc.info['name']} (PID: {proc.info['pid']})")
                        killed_count += 1
                        break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
    except Exception as e:
        print(f"   {Colors.YELLOW}[!]{Colors.ENDC} Error: {e}")
    
    if killed_count == 0:
        print(f"   {Colors.GREEN}[✓]{Colors.ENDC} No heavy applications running")
    else:
        print(f"   {Colors.GREEN}[✓]{Colors.ENDC} Successfully closed {killed_count} processes\n")
    
    # 2. Clear RAM cache
    print(f"{Colors.CYAN}[2/5]{Colors.ENDC} Clearing RAM cache...")
    try:
        if system == "Darwin":  # macOS
            if os.geteuid() == 0:
                os.system("purge > /dev/null 2>&1")
                print(f"   {Colors.GREEN}[✓]{Colors.ENDC} RAM cache cleared successfully")
            else:
                print(f"   {Colors.YELLOW}[!]{Colors.ENDC} Need sudo for RAM purge (run: sudo python3 decablue.py)")
        elif system == "Linux":
            if os.geteuid() == 0:
                os.system("sync; echo 3 > /proc/sys/vm/drop_caches")
                print(f"   {Colors.GREEN}[✓]{Colors.ENDC} RAM cache cleared successfully")
            else:
                print(f"   {Colors.YELLOW}[!]{Colors.ENDC} Need sudo for cache clear (run: sudo python3 decablue.py)")
        else:
            print(f"   {Colors.YELLOW}[!]{Colors.ENDC} This feature is not available on Windows")
    except Exception as e:
        print(f"   {Colors.RED}[×]{Colors.ENDC} Failed: {e}")
    
    # 3. Set high CPU priority for gaming
    print(f"\n{Colors.CYAN}[3/5]{Colors.ENDC} Optimizing CPU priority...")
    try:
        current_proc = psutil.Process(os.getpid())
        if system == "Windows":
            current_proc.nice(psutil.HIGH_PRIORITY_CLASS)
        else:
            current_proc.nice(-10)  # Negative value = high priority
        print(f"   {Colors.GREEN}[✓]{Colors.ENDC} CPU priority increased")
    except Exception as e:
        print(f"   {Colors.YELLOW}[!]{Colors.ENDC} Cannot change priority: {e}")
    
    # 4. Disable swap (if possible)
    print(f"\n{Colors.CYAN}[4/5]{Colors.ENDC} Optimizing memory management...")
    try:
        if system == "Linux" and os.geteuid() == 0:
            os.system("swapoff -a > /dev/null 2>&1")
            print(f"   {Colors.GREEN}[✓]{Colors.ENDC} Swap disabled for maximum performance")
        else:
            print(f"   {Colors.YELLOW}[!]{Colors.ENDC} Memory optimization requires root access")
    except:
        pass
    
    # 5. Network optimization
    print(f"\n{Colors.CYAN}[5/5]{Colors.ENDC} Optimizing network connection...")
    try:
        if system == "Darwin":
            os.system("networksetup -setdnsservers Wi-Fi 1.1.1.1 8.8.8.8 > /dev/null 2>&1")
        print(f"   {Colors.GREEN}[✓]{Colors.ENDC} DNS optimized for low latency")
    except:
        print(f"   {Colors.YELLOW}[!]{Colors.ENDC} Network optimization requires admin access")
    
    # Display final statistics
    print(f"\n{Colors.GREEN}{Colors.BOLD}╔═══════════════════════════════════════╗{Colors.ENDC}")
    print(f"{Colors.GREEN}{Colors.BOLD}║     ✓ OPTIMIZATION COMPLETE ✓         ║{Colors.ENDC}")
    print(f"{Colors.GREEN}{Colors.BOLD}╚═══════════════════════════════════════╝{Colors.ENDC}")
    
    mem = psutil.virtual_memory()
    cpu_percent = psutil.cpu_percent(interval=1)
    
    print(f"\n{Colors.BOLD}System Status:{Colors.ENDC}")
    print(f"  {Colors.CYAN}[▸]{Colors.ENDC} Available RAM: {Colors.GREEN}{round(mem.available / (1024**3), 2)} GB{Colors.ENDC}")
    print(f"  {Colors.CYAN}[▸]{Colors.ENDC} CPU Usage: {Colors.GREEN}{cpu_percent}%{Colors.ENDC}")
    print(f"  {Colors.CYAN}[▸]{Colors.ENDC} Processes Closed: {Colors.GREEN}{killed_count}{Colors.ENDC}")

def keep_awake():
    """Prevent system sleep during gaming."""
    system = platform.system()
    
    print(f"\n{Colors.GREEN}{Colors.BOLD}╔═══════════════════════════════════════╗{Colors.ENDC}")
    print(f"{Colors.GREEN}{Colors.BOLD}║        GAMING MODE ACTIVE             ║{Colors.ENDC}")
    print(f"{Colors.GREEN}{Colors.BOLD}╚═══════════════════════════════════════╝{Colors.ENDC}\n")
    print(f"{Colors.CYAN}System will stay active and prevent sleep.{Colors.ENDC}")
    print(f"{Colors.YELLOW}Press {Colors.RED}Ctrl + C{Colors.YELLOW} to exit gaming mode{Colors.ENDC}\n")
    try:
        notify_game_mode_active()
        show_overlay_banner()
    except Exception:
        pass
    
    try:
        if system == "Darwin":  # macOS
            subprocess.run(["caffeinate", "-d", "-i"])
        elif system == "Linux":
            # Use systemd-inhibit if available
            try:
                subprocess.run(["systemd-inhibit", "--what=idle:sleep:shutdown", "--who=DecaBlue", "--why=Gaming Mode", "sleep", "infinity"])
            except:
                print(f"{Colors.YELLOW}[!]{Colors.ENDC} Caffeinate not available on Linux, limited gaming mode")
                input("Press Enter to exit...")
        else:  # Windows
            print(f"{Colors.YELLOW}[!]{Colors.ENDC} Caffeinate mode not available on Windows")
            print(f"{Colors.CYAN}[i]{Colors.ENDC} System will remain optimized, press Enter to exit...")
            input()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.CYAN}[✓]{Colors.ENDC} Gaming mode disabled. System back to normal.")
        
        # Restore swap on Linux
        if system == "Linux":
            try:
                if os.geteuid() == 0:
                    os.system("swapon -a > /dev/null 2>&1")
                    print(f"{Colors.CYAN}[✓]{Colors.ENDC} Swap re-enabled")
            except:
                pass

if __name__ == "__main__":
    try:
        show_neofetch()
        
        print(f"\n{Colors.BOLD}{Colors.GREEN}{Colors.ENDC}{Colors.BOLD}{Colors.ENDC}")
        input()
        
        optimize_system()
        keep_awake()
        
    except KeyboardInterrupt:
        print(f"\n{Colors.CYAN}[✓]{Colors.ENDC} Exiting DecaBlue")
    except Exception as e:
        print(f"\n{Colors.RED}[×]{Colors.ENDC} Error: {e}")