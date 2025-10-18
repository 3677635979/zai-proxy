#!/usr/bin/env python3
"""
ZAI Proxy API Launcher
A simple GUI launcher for the ZAI Proxy API service
"""
import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import webbrowser
from pathlib import Path


class LauncherGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 ZAI Proxy API Launcher")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Set dark theme colors
        self.bg_color = "#1e1e2f"
        self.fg_color = "#f5f7ff"
        self.btn_color = "#6a5acd"
        self.entry_bg = "#2d2d44"
        
        self.root.configure(bg=self.bg_color)
        
        self.server_running = False
        self.server = None
        self.server_thread = None
        
        self.setup_ui()
        self.load_config()
        
    def setup_ui(self):
        # Header
        header = tk.Label(
            self.root,
            text="🚀 ZAI Proxy API Launcher",
            font=("Helvetica", 20, "bold"),
            bg=self.bg_color,
            fg=self.fg_color
        )
        header.pack(pady=20)
        
        # Configuration Frame
        config_frame = tk.LabelFrame(
            self.root,
            text="⚙️ Configuration",
            font=("Helvetica", 12, "bold"),
            bg=self.bg_color,
            fg=self.fg_color,
            padx=20,
            pady=15
        )
        config_frame.pack(padx=20, pady=10, fill="x")
        
        # Host
        tk.Label(
            config_frame,
            text="Host:",
            bg=self.bg_color,
            fg=self.fg_color,
            font=("Helvetica", 10)
        ).grid(row=0, column=0, sticky="w", pady=5)
        
        self.host_entry = tk.Entry(
            config_frame,
            bg=self.entry_bg,
            fg=self.fg_color,
            font=("Helvetica", 10),
            insertbackground=self.fg_color
        )
        self.host_entry.insert(0, "0.0.0.0")
        self.host_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))
        
        # Port
        tk.Label(
            config_frame,
            text="Port:",
            bg=self.bg_color,
            fg=self.fg_color,
            font=("Helvetica", 10)
        ).grid(row=1, column=0, sticky="w", pady=5)
        
        self.port_entry = tk.Entry(
            config_frame,
            bg=self.entry_bg,
            fg=self.fg_color,
            font=("Helvetica", 10),
            insertbackground=self.fg_color
        )
        self.port_entry.insert(0, "8001")
        self.port_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))
        
        # Debug Mode
        self.debug_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            config_frame,
            text="Debug Mode",
            variable=self.debug_var,
            bg=self.bg_color,
            fg=self.fg_color,
            selectcolor=self.entry_bg,
            font=("Helvetica", 10)
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=5)
        
        config_frame.columnconfigure(1, weight=1)
        
        # Control Frame
        control_frame = tk.Frame(self.root, bg=self.bg_color)
        control_frame.pack(pady=15)
        
        self.start_btn = tk.Button(
            control_frame,
            text="▶️ Start Server",
            command=self.start_server,
            bg=self.btn_color,
            fg="white",
            font=("Helvetica", 12, "bold"),
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.start_btn.grid(row=0, column=0, padx=10)
        
        self.stop_btn = tk.Button(
            control_frame,
            text="⏹️ Stop Server",
            command=self.stop_server,
            bg="#dc143c",
            fg="white",
            font=("Helvetica", 12, "bold"),
            padx=20,
            pady=10,
            state=tk.DISABLED,
            cursor="hand2"
        )
        self.stop_btn.grid(row=0, column=1, padx=10)
        
        self.open_btn = tk.Button(
            control_frame,
            text="🌐 Open Web UI",
            command=self.open_browser,
            bg="#228b22",
            fg="white",
            font=("Helvetica", 12, "bold"),
            padx=20,
            pady=10,
            state=tk.DISABLED,
            cursor="hand2"
        )
        self.open_btn.grid(row=0, column=2, padx=10)
        
        # Status
        self.status_label = tk.Label(
            self.root,
            text="Status: ⚪ Stopped",
            font=("Helvetica", 11, "bold"),
            bg=self.bg_color,
            fg="#ff8767"
        )
        self.status_label.pack(pady=10)
        
        # Log Frame
        log_frame = tk.LabelFrame(
            self.root,
            text="📋 Server Logs",
            font=("Helvetica", 12, "bold"),
            bg=self.bg_color,
            fg=self.fg_color,
            padx=10,
            pady=10
        )
        log_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            bg=self.entry_bg,
            fg=self.fg_color,
            font=("Courier", 9),
            insertbackground=self.fg_color,
            wrap=tk.WORD
        )
        self.log_text.pack(fill="both", expand=True)
        
        # Footer
        footer = tk.Label(
            self.root,
            text="ZAI Proxy API v1.0.0 | OpenAI-Compatible API Interface",
            font=("Helvetica", 9),
            bg=self.bg_color,
            fg="#cbd8ff"
        )
        footer.pack(pady=10)
        
    def load_config(self):
        """Load configuration from .env file if it exists"""
        env_file = Path(".env")
        if env_file.exists():
            with open(env_file, "r") as f:
                for line in f:
                    if line.startswith("HOST="):
                        host = line.split("=")[1].strip()
                        self.host_entry.delete(0, tk.END)
                        self.host_entry.insert(0, host)
                    elif line.startswith("PORT="):
                        port = line.split("=")[1].strip()
                        self.port_entry.delete(0, tk.END)
                        self.port_entry.insert(0, port)
                    elif line.startswith("DEBUG="):
                        debug = line.split("=")[1].strip().lower() == "true"
                        self.debug_var.set(debug)
        
    def save_config(self):
        """Save configuration to .env file"""
        config = f"""# Server Settings
HOST={self.host_entry.get()}
PORT={self.port_entry.get()}
DEBUG={'True' if self.debug_var.get() else 'False'}
WORKERS=1
LOG_LEVEL=INFO

# API Settings
PROXY_URL=https://chat.z.ai
REQUEST_TIMEOUT=300
"""
        with open(".env", "w") as f:
            f.write(config)
        
    def log(self, message):
        """Add message to log display"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
        
    def start_server(self):
        """Start the FastAPI server"""
        if self.server_running:
            return
            
        try:
            # Save configuration
            self.save_config()
            
            # Clear logs
            self.log_text.delete(1.0, tk.END)
            self.log("🚀 Starting ZAI Proxy API server...")
            
            # Start server in a separate thread
            self.server_thread = threading.Thread(target=self._run_server, daemon=True)
            self.server_thread.start()
            
            # Update UI
            self.server_running = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.open_btn.config(state=tk.NORMAL)
            self.status_label.config(text="Status: 🟢 Running", fg="#90ee90")
            
            self.log(f"✅ Server started successfully!")
            self.log(f"📍 Server URL: http://{self.host_entry.get()}:{self.port_entry.get()}")
            self.log(f"🌐 Web UI: http://localhost:{self.port_entry.get()}")
            self.log(f"📚 API Docs: http://localhost:{self.port_entry.get()}/docs")
            
        except Exception as e:
            self.log(f"❌ Error starting server: {str(e)}")
            messagebox.showerror("Error", f"Failed to start server: {str(e)}")
            
    def _run_server(self):
        """Run the server in a background thread"""
        try:
            import uvicorn
            from api.app import app

            config = uvicorn.Config(
                app,
                host=self.host_entry.get(),
                port=int(self.port_entry.get()),
                log_level="debug" if self.debug_var.get() else "info",
                reload=False,
            )
            self.server = uvicorn.Server(config)
            self.server.run()
        except Exception as e:
            self.root.after(0, lambda: self.log(f"❌ Server error: {str(e)}"))
        finally:
            self.root.after(0, self._handle_server_stop)

    def stop_server(self):
        """Stop the FastAPI server"""
        if not self.server_running:
            return

        self.log("⏹️ Stopping server...")
        if self.server is not None:
            self.server.should_exit = True
        else:
            self.log("⚠️ Server handle not available. Please close the window if the server continues running.")

    def _handle_server_stop(self):
        """Handle server stop event"""
        if not self.server_running:
            return

        self.server_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.open_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Status: ⚪ Stopped", fg="#ff8767")
        self.log("⏹️ Server stopped.")
        self.server = None
        self.server_thread = None
        
    def open_browser(self):
        """Open the web UI in default browser"""
        port = self.port_entry.get()
        url = f"http://localhost:{port}"
        webbrowser.open(url)
        self.log(f"🌐 Opening browser: {url}")


def main():
    root = tk.Tk()
    app = LauncherGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
