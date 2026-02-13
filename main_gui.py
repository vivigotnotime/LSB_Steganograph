import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import json
from datetime import datetime
from steganography_engine import SteganographyEngine
from custom_data_structures import StegoLinkedList


class EnhancedSteganographyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Secure Steganography Tool")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        # Colors for better UI
        self.bg_color = "#2C3E50"
        self.sidebar_color = "#34495E"
        self.fg_color = "#ECF0F1"
        self.accent_color = "#3498DB"
        self.success_color = "#27AE60"
        self.error_color = "#E74C3C"

        self.root.configure(bg=self.bg_color)

        # Initialize engine
        self.engine = SteganographyEngine()

        # History storage using custom StegoLinkedList
        self.history = StegoLinkedList(max_size=50)
        self.history_file = "steg_history.json"
        self.load_history()

        # Setup UI
        self.setup_ui()

    def setup_ui(self):
        # Create main container with sidebar
        main_container = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=5, sashrelief=tk.RAISED)
        main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Left Sidebar for History
        sidebar = tk.Frame(main_container, bg=self.sidebar_color, width=250)
        main_container.add(sidebar)

        # History Section in Sidebar
        history_label = tk.Label(sidebar, text="📜 History", font=("Arial", 14, "bold"),
                                 bg=self.sidebar_color, fg=self.accent_color)
        history_label.pack(pady=(15, 10))

        # History listbox with scrollbar
        history_frame = tk.Frame(sidebar, bg=self.sidebar_color)
        history_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # Scrollbar for history
        history_scrollbar = tk.Scrollbar(history_frame)
        history_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.history_listbox = tk.Listbox(history_frame, bg="#2C3E50", fg=self.fg_color,
                                          yscrollcommand=history_scrollbar.set,
                                          selectbackground=self.accent_color, height=20)
        self.history_listbox.pack(fill=tk.BOTH, expand=True)
        history_scrollbar.config(command=self.history_listbox.yview)

        # Bind double click to open file location
        self.history_listbox.bind("<Double-Button-1>", self.open_history_item)

        # Clear history button
        clear_btn = tk.Button(sidebar, text="Clear History", command=self.clear_history,
                              bg=self.error_color, fg="white", padx=10, pady=5)
        clear_btn.pack(pady=(0, 15))

        # Right Panel for Main Content
        right_panel = tk.Frame(main_container, bg=self.bg_color)
        main_container.add(right_panel)

        # Create canvas with scrollbar for main content
        canvas = tk.Canvas(right_panel, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(right_panel, orient=tk.VERTICAL, command=canvas.yview)

        # Scrollable frame inside canvas
        self.main_frame = tk.Frame(canvas, bg=self.bg_color)

        # Configure canvas scrolling
        self.main_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.main_frame, anchor="nw", width=600)
        canvas.configure(yscrollcommand=scrollbar.set)

        # Pack canvas and scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Bind mouse wheel for scrolling
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        # Setup main content
        self.setup_main_content()

        # Update history display using custom data structure
        self.update_history_display()

    def setup_main_content(self):
        """Setup the main content area"""
        # Title
        title = tk.Label(self.main_frame, text="🔐 Secure Steganography Tool",
                         font=("Arial", 18, "bold"),
                         bg=self.bg_color, fg=self.accent_color)
        title.pack(pady=(20, 20))

        # Operation mode
        mode_frame = tk.LabelFrame(self.main_frame, text=" Operation Mode ",
                                   font=("Arial", 10, "bold"),
                                   bg=self.bg_color, fg=self.fg_color)
        mode_frame.pack(fill=tk.X, pady=(0, 15), padx=20)

        self.mode = tk.StringVar(value="encode")

        tk.Radiobutton(mode_frame, text="Hide Data (Encode)",
                       variable=self.mode, value="encode",
                       bg=self.bg_color, fg=self.fg_color,
                       selectcolor=self.bg_color,
                       command=self.update_ui).pack(side=tk.LEFT, padx=20, pady=10)

        tk.Radiobutton(mode_frame, text="Extract Data (Decode)",
                       variable=self.mode, value="decode",
                       bg=self.bg_color, fg=self.fg_color,
                       selectcolor=self.bg_color,
                       command=self.update_ui).pack(side=tk.LEFT, padx=20, pady=10)

        # Image selection
        img_frame = tk.LabelFrame(self.main_frame, text=" Image File ",
                                  font=("Arial", 10, "bold"),
                                  bg=self.bg_color, fg=self.fg_color)
        img_frame.pack(fill=tk.X, pady=(0, 15), padx=20)

        self.image_path = tk.StringVar()

        entry_frame = tk.Frame(img_frame, bg=self.bg_color)
        entry_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Entry(entry_frame, textvariable=self.image_path,
                 width=50, bg="#34495E", fg=self.fg_color).pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Button(entry_frame, text="Browse", command=self.browse_image,
                  bg=self.accent_color, fg="white").pack(side=tk.RIGHT, padx=(10, 0))

        # Show image capacity
        self.capacity_label = tk.Label(img_frame, text="", bg=self.bg_color, fg="#F39C12", font=("Arial", 9))
        self.capacity_label.pack(pady=(0, 5), padx=10)

        # Password section
        pass_frame = tk.LabelFrame(self.main_frame, text=" Security ",
                                   font=("Arial", 10, "bold"),
                                   bg=self.bg_color, fg=self.fg_color)
        pass_frame.pack(fill=tk.X, pady=(0, 15), padx=20)

        # Password
        tk.Label(pass_frame, text="Password:", bg=self.bg_color,
                 fg=self.fg_color).pack(anchor="w", padx=10, pady=(10, 5))

        self.password = tk.StringVar()
        pass_entry = tk.Entry(pass_frame, textvariable=self.password,
                              show="*", width=40, bg="#34495E", fg=self.fg_color)
        pass_entry.pack(fill=tk.X, padx=10, pady=(0, 5))

        # Confirm password (for encoding)
        self.confirm_frame = tk.Frame(pass_frame, bg=self.bg_color)

        tk.Label(self.confirm_frame, text="Confirm Password:",
                 bg=self.bg_color, fg=self.fg_color).pack(side=tk.LEFT)

        self.confirm_password = tk.StringVar()
        self.confirm_entry = tk.Entry(self.confirm_frame,
                                      textvariable=self.confirm_password,
                                      show="*", width=30, bg="#34495E", fg=self.fg_color)
        self.confirm_entry.pack(side=tk.LEFT, padx=(10, 0))

        # Password strength
        self.strength_label = tk.Label(pass_frame, text="",
                                       bg=self.bg_color, fg=self.error_color)

        # Generate password button
        tk.Button(pass_frame, text="Generate Strong Password",
                  command=self.generate_password,
                  bg="#34495E", fg=self.fg_color).pack(pady=10)

        # Message section for encoding (MOVED BEFORE ACTION BUTTON)
        self.msg_frame = tk.LabelFrame(self.main_frame, text=" Secret Data ",
                                       font=("Arial", 10, "bold"),
                                       bg=self.bg_color, fg=self.fg_color)
        self.msg_frame.pack(fill=tk.X, pady=(0, 15), padx=20)  # This is before action button

        # Text/File selection
        type_frame = tk.Frame(self.msg_frame, bg=self.bg_color)
        type_frame.pack(fill=tk.X, padx=10, pady=(10, 5))

        self.data_type = tk.StringVar(value="text")

        tk.Radiobutton(type_frame, text="Text", variable=self.data_type,
                       value="text", bg=self.bg_color, fg=self.fg_color,
                       selectcolor=self.bg_color).pack(side=tk.LEFT)

        tk.Radiobutton(type_frame, text="File", variable=self.data_type,
                       value="file", bg=self.bg_color, fg=self.fg_color,
                       selectcolor=self.bg_color).pack(side=tk.LEFT, padx=20)

        # Text input with scrollbar
        self.text_frame = tk.Frame(self.msg_frame, bg=self.bg_color)
        self.text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Scrollbar for text widget
        text_scrollbar = tk.Scrollbar(self.text_frame)
        text_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.message_text = tk.Text(self.text_frame, height=8, width=50,
                                    bg="#34495E", fg=self.fg_color,
                                    insertbackground=self.fg_color,
                                    yscrollcommand=text_scrollbar.set)
        self.message_text.pack(fill=tk.BOTH, expand=True)
        text_scrollbar.config(command=self.message_text.yview)

        # File input
        self.file_frame = tk.Frame(self.msg_frame, bg=self.bg_color)

        self.file_path = tk.StringVar()
        file_entry = tk.Entry(self.file_frame, textvariable=self.file_path,
                              width=40, bg="#34495E", fg=self.fg_color)
        file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Button(self.file_frame, text="Browse File",
                  command=self.browse_file, bg="#34495E", fg=self.fg_color).pack(side=tk.RIGHT)

        # Data size indicator
        self.data_size_label = tk.Label(self.msg_frame, text="", bg=self.bg_color, fg="#F39C12", font=("Arial", 9))
        self.data_size_label.pack(pady=(0, 5), padx=10)

        # Action button (now comes after message section)
        self.action_btn = tk.Button(self.main_frame, text="Start Encoding",
                                    command=self.process,
                                    bg=self.success_color, fg="white",
                                    font=("Arial", 12, "bold"),
                                    padx=30, pady=10)
        self.action_btn.pack(pady=20)  # This is after message section

        # Result section for decoding (placed after action button for decode mode)
        self.result_frame = tk.LabelFrame(self.main_frame, text=" Extracted Data ",
                                          font=("Arial", 10, "bold"),
                                          bg=self.bg_color, fg=self.fg_color)

        # Scrollbar for result text
        result_text_frame = tk.Frame(self.result_frame, bg=self.bg_color)
        result_text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        result_scrollbar = tk.Scrollbar(result_text_frame)
        result_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.result_text = tk.Text(result_text_frame, height=8, width=50,
                                   bg="#34495E", fg=self.fg_color,
                                   state=tk.DISABLED,
                                   yscrollcommand=result_scrollbar.set)
        self.result_text.pack(fill=tk.BOTH, expand=True)
        result_scrollbar.config(command=self.result_text.yview)

        # Save extracted file button (initially hidden)
        self.save_file_btn = tk.Button(self.result_frame, text="Save Extracted File",
                                       command=self.save_extracted_file,
                                       bg=self.success_color, fg="white")
        self.save_file_btn.pack(pady=5)
        self.save_file_btn.pack_forget()

        # Status bar at the bottom
        self.status = tk.Label(self.main_frame, text="Ready",
                               bg=self.bg_color, fg=self.fg_color,
                               font=("Arial", 9))
        self.status.pack(pady=(0, 20))

        # Bind events
        self.password.trace_add("write", self.check_password_strength)
        self.data_type.trace_add("write", self.update_data_type)
        self.image_path.trace_add("write", self.update_capacity_display)
        self.message_text.bind("<<Modified>>", self.update_data_size_display)
        self.file_path.trace_add("write", self.update_data_size_display)

        # Initialize extracted data storage
        self.extracted_data = None

        # Initial UI update
        self.update_ui()

    def update_ui(self):
        """Update UI based on selected mode"""
        mode = self.mode.get()

        if mode == "encode":
            # Show encoding elements
            self.confirm_frame.pack(pady=(5, 5), padx=10)
            self.strength_label.pack(pady=(0, 5))
            self.msg_frame.pack(fill=tk.X, pady=(0, 15), padx=20)
            self.result_frame.pack_forget()
            self.action_btn.config(text="Start Encoding", bg=self.success_color)

            # Update data type
            self.update_data_type()

        else:
            # Show decoding elements
            self.confirm_frame.pack_forget()
            self.strength_label.pack_forget()
            self.msg_frame.pack_forget()
            self.result_frame.pack(fill=tk.X, pady=(20, 15), padx=20)
            self.action_btn.config(text="Start Decoding", bg=self.accent_color)

    def update_data_type(self, *args):
        """Update UI based on data type"""
        if self.data_type.get() == "text":
            self.text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
            self.file_frame.pack_forget()
            self.update_data_size_display()
        else:
            self.text_frame.pack_forget()
            self.file_frame.pack(fill=tk.X, padx=10, pady=5)
            self.update_data_size_display()

    def update_capacity_display(self, *args):
        """Update image capacity display"""
        if self.image_path.get() and os.path.exists(self.image_path.get()):
            try:
                capacity = self.engine.calculate_capacity(self.image_path.get())
                self.capacity_label.config(
                    text=f"Image capacity: {capacity:,} characters"
                )
            except:
                self.capacity_label.config(text="")
        else:
            self.capacity_label.config(text="")

    def update_data_size_display(self, *args):
        """Update data size display"""
        if self.mode.get() == "encode":
            if self.data_type.get() == "text":
                text = self.message_text.get("1.0", tk.END).strip()
                size = len(text.encode('utf-8'))
                self.data_size_label.config(text=f"Data size: {size:,} bytes")
            else:
                file_path = self.file_path.get()
                if file_path and os.path.exists(file_path):
                    size = os.path.getsize(file_path)
                    self.data_size_label.config(text=f"Data size: {size:,} bytes")
                else:
                    self.data_size_label.config(text="")

    def check_password_strength(self, *args):
        """Check password strength"""
        password = self.password.get()

        if len(password) < 4:
            self.strength_label.config(text="Too short (min 4 chars)")
        elif len(password) < 8:
            self.strength_label.config(text="Weak", fg=self.error_color)
        elif any(c.isdigit() for c in password) and any(c.isalpha() for c in password):
            self.strength_label.config(text="Strong", fg=self.success_color)
        else:
            self.strength_label.config(text="Medium", fg="#F39C12")

    def generate_password(self):
        """Generate a strong random password"""
        import secrets
        import string
        chars = string.ascii_letters + string.digits + "!@#$%&"
        password = ''.join(secrets.choice(chars) for _ in range(12))
        self.password.set(password)

        if self.mode.get() == "encode":
            self.confirm_password.set(password)

        self.check_password_strength()

    def browse_image(self):
        """Browse for image file"""
        filetypes = [
            ("Image files", "*.png *.jpg *.jpeg"),
            ("PNG files", "*.png"),
            ("All files", "*.*")
        ]

        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            self.image_path.set(filename)
            self.status.config(text=f"Selected: {os.path.basename(filename)}")
            self.update_capacity_display()

    def browse_file(self):
        """Browse for file to hide"""
        filename = filedialog.askopenfilename()
        if filename:
            self.file_path.set(filename)
            size = os.path.getsize(filename)
            self.status.config(text=f"File: {os.path.basename(filename)} ({size:,} bytes)")
            self.update_data_size_display()

    # ================ HISTORY FUNCTIONS USING CUSTOM DATA STRUCTURE ================

    def load_history(self):
        """Load history from file"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r') as f:
                    history_list = json.load(f)
                    # Load into custom linked list
                    for entry in history_list:
                        self.history.append(entry)
        except:
            # Start with empty custom linked list
            self.history = StegoLinkedList(max_size=50)

    def save_history(self):
        """Save history to file"""
        try:
            # Convert custom linked list to regular list for JSON serialization
            history_list = self.history.to_list()
            with open(self.history_file, 'w') as f:
                json.dump(history_list, f, indent=2)
        except Exception as e:
            print(f"Error saving history: {e}")

    def add_to_history(self, operation_type, input_file, output_file=None, timestamp=None):
        """Add an operation to history using custom linked list"""
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        history_entry = {
            "type": operation_type,
            "input": os.path.basename(input_file),
            "input_path": input_file,
            "output": os.path.basename(output_file) if output_file else None,
            "output_path": output_file,
            "timestamp": timestamp
        }

        # Add using custom linked list
        self.history.append(history_entry)
        self.save_history()
        self.update_history_display()

    def update_history_display(self):
        """Update the history listbox using custom linked list"""
        self.history_listbox.delete(0, tk.END)

        # Get recent entries from custom linked list
        recent_entries = self.history.get_recent(20)

        for entry in recent_entries:
            icon = "🔒" if entry["type"] == "encode" else "🔓"
            display_text = f"{icon} {entry['input']}"
            if entry["output"]:
                display_text += f" → {entry['output']}"
            display_text += f" ({entry['timestamp'][:10]})"

            self.history_listbox.insert(tk.END, display_text)

    def open_history_item(self, event):
        """Open the directory containing the selected history item"""
        selection = self.history_listbox.curselection()
        if selection:
            index = selection[0]
            # Get recent entries to map index
            recent_entries = self.history.get_recent(20)
            if index < len(recent_entries):
                entry = recent_entries[index]
                # Try to open the output file location, or input if no output
                file_path = entry.get("output_path") or entry.get("input_path")
                if file_path and os.path.exists(file_path):
                    try:
                        # Open file explorer to the directory
                        os.startfile(os.path.dirname(file_path))
                    except:
                        # Fallback for non-Windows
                        import subprocess
                        try:
                            subprocess.Popen(['xdg-open', os.path.dirname(file_path)])
                        except:
                            messagebox.showinfo("File Location", f"File: {file_path}")
                else:
                    messagebox.showinfo("Info", "File no longer exists or path not available")

    def clear_history(self):
        """Clear the history using custom linked list method"""
        if messagebox.askyesno("Clear History", "Are you sure you want to clear all history?"):
            self.history.clear()
            self.save_history()
            self.update_history_display()
            self.status.config(text="History cleared")

    def validate_inputs(self):
        """Validate all inputs before processing"""
        # Check image
        if not self.image_path.get():
            messagebox.showerror("Error", "Please select an image file")
            return False

        if not os.path.exists(self.image_path.get()):
            messagebox.showerror("Error", "Image file does not exist")
            return False

        # Check password
        password = self.password.get()
        if not password:
            messagebox.showerror("Error", "Password is required")
            return False

        if len(password) < 4:
            messagebox.showerror("Error", "Password must be at least 4 characters")
            return False

        # For encoding
        if self.mode.get() == "encode":
            confirm_password = self.confirm_password.get()
            if password != confirm_password:
                messagebox.showerror("Error", "Passwords do not match")
                return False

            # Check data
            if self.data_type.get() == "text":
                message = self.message_text.get("1.0", tk.END).strip()
                if not message:
                    messagebox.showerror("Error", "Please enter a message")
                    return False
            else:
                file_path = self.file_path.get()
                if not file_path:
                    messagebox.showerror("Error", "Please select a file")
                    return False

                if not os.path.exists(file_path):
                    messagebox.showerror("Error", "Selected file does not exist")
                    return False

        return True

    def process(self):
        """Main processing function"""
        if not self.validate_inputs():
            return

        try:
            if self.mode.get() == "encode":
                self.encode_data()
            else:
                self.decode_data()

        except Exception as e:
            messagebox.showerror("Error", f"Operation failed: {str(e)}")
            self.status.config(text="Error occurred")

    def encode_data(self):
        """Encode data into image"""
        input_image = self.image_path.get()

        # Get data based on type
        if self.data_type.get() == "text":
            message = self.message_text.get("1.0", tk.END).strip()
            data_type = "TEXT"
            data_content = message
            filename = None
        else:
            file_path = self.file_path.get()
            data_type = "FILE"
            data_content = file_path
            filename = os.path.basename(file_path)

        # Use engine to encode
        try:
            output_path = self.engine.encode(
                input_image=input_image,
                password=self.password.get(),
                data_type=data_type,
                data_content=data_content,
                filename=filename
            )

            # Add to history using custom data structure
            self.add_to_history("encode", input_image, output_path)

            # Clear sensitive data
            self.password.set("")
            self.confirm_password.set("")
            self.message_text.delete("1.0", tk.END)
            self.file_path.set("")

            messagebox.showinfo("Success",
                                f"✅ Data encoded successfully!\n\n"
                                f"Saved to: {output_path}\n"
                                f"Password protected: YES\n"
                                f"Data Integrity: SHA-256 verified\n"
                                f"Remember your password!")

            self.status.config(text=f"Encoding completed: {os.path.basename(output_path)}")

        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Encoding failed: {str(e)}")

    def decode_data(self):
        """Decode data from image"""
        input_image = self.image_path.get()

        try:
            # Use engine to decode
            result = self.engine.decode(
                input_image=input_image,
                password=self.password.get()
            )

            if result is None:
                messagebox.showerror("Error", "No hidden data found or wrong password")
                return

            # Store extracted data for saving
            self.extracted_data = result

            # Add to history using custom data structure
            self.add_to_history("decode", input_image)

            if result["type"] == "TEXT":
                # Display text
                self.result_text.config(state=tk.NORMAL)
                self.result_text.delete("1.0", tk.END)
                self.result_text.insert("1.0", result["data"])
                self.result_text.config(state=tk.DISABLED)

                # Hide save file button
                self.save_file_btn.pack_forget()

                self.status.config(text="Text extracted successfully")
                integrity_status = "✓ Verified" if result['integrity_verified'] else "✗ Corrupted"
                messagebox.showinfo("Success",
                                    f"✅ Text extracted successfully!\n"
                                    f"Data Integrity: {integrity_status}")

            elif result["type"] == "FILE":
                # Clear result text
                self.result_text.config(state=tk.NORMAL)
                self.result_text.delete("1.0", tk.END)
                self.result_text.insert("1.0",
                                        f"File extracted: {result['filename']}\nSize: {len(result['data'])} bytes")
                self.result_text.config(state=tk.DISABLED)

                # Show save file button
                self.save_file_btn.pack(pady=5)

                integrity_status = "✓ Verified" if result['integrity_verified'] else "✗ Corrupted"
                self.status.config(text=f"File extracted: {result['filename']} ({integrity_status})")

        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Decoding failed: {str(e)}")

    def save_extracted_file(self):
        """Save extracted file to disk"""
        if self.extracted_data and self.extracted_data["type"] == "FILE":
            save_path = filedialog.asksaveasfilename(
                initialfile=self.extracted_data["filename"],
                title="Save extracted file"
            )

            if save_path:
                try:
                    with open(save_path, 'wb') as f:
                        f.write(self.extracted_data["data"])

                    integrity_status = "✓ Verified" if self.extracted_data['integrity_verified'] else "✗ Corrupted"
                    messagebox.showinfo("Success",
                                        f"✅ File saved successfully!\n\n"
                                        f"Saved to: {save_path}\n"
                                        f"Data Integrity: {integrity_status}")
                    self.status.config(text=f"File saved: {os.path.basename(save_path)}")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to save file: {str(e)}")

    def show_copy_menu(self, event):
        """Show copy menu for text"""
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Copy", command=self.copy_to_clipboard)

        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def copy_to_clipboard(self):
        """Copy text to clipboard"""
        text = self.result_text.get("1.0", tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.status.config(text="Text copied to clipboard")
            messagebox.showinfo("Copied", "Text copied to clipboard!")


def main():
    root = tk.Tk()
    app = EnhancedSteganographyApp(root)

    # Center window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'900x700+{x}+{y}')

    root.mainloop()


if __name__ == "__main__":
    main()