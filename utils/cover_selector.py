"""Interactive Cover Selector GUI"""
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

class CoverSelectorGUI:
    """Enhanced GUI with score display"""
    
    def __init__(self, candidates, extract_dir):
        self.candidates = candidates[:10]  # Show top 10 candidates
        self.extract_dir = extract_dir
        self.selected = None
        self.root = None
    
    def show(self):
        """Display GUI and return selected cover."""
        self.root = tk.Tk()
        self.root.title("Cover Selector - Enhanced")
        self.root.geometry("800x600")
        
        # Title
        title = tk.Label(
            self.root, 
            text="Select Cover Image",
            font=("Arial", 16, "bold")
        )
        title.pack(pady=10)
        
        # Create scrollable frame
        canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Display candidates
        for i, candidate in enumerate(self.candidates):
            self._create_candidate_widget(scrollable_frame, i, candidate)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        tk.Button(
            button_frame,
            text="Use Top Candidate",
            command=lambda: self._select_candidate(0)
        ).pack(side="left", padx=5)
        
        tk.Button(
            button_frame,
            text="Cancel",
            command=self.root.quit
        ).pack(side="left", padx=5)
        
        self.root.mainloop()
        
        try:
            self.root.destroy()
        except:
            pass
        
        return self.selected
    
    def _create_candidate_widget(self, parent, index, candidate):
        """Create widget for a single candidate."""
        frame = tk.Frame(parent, relief=tk.RAISED, borderwidth=2, padx=10, pady=10)
        frame.pack(fill="x", padx=10, pady=5)
        
        # Rank and score
        info_text = f"#{index + 1} - Score: {candidate['score']}"
        if candidate['reasons']:
            info_text += f" ({', '.join(candidate['reasons'])})"
        
        label = tk.Label(
            frame, 
            text=info_text,
            font=("Arial", 10, "bold")
        )
        label.pack()
        
        # Thumbnail
        try:
            img = Image.open(candidate['path'])
            img.thumbnail((200, 300))
            photo = ImageTk.PhotoImage(img)
            
            img_label = tk.Label(frame, image=photo)
            img_label.image = photo  # Keep a reference
            img_label.pack()
        except Exception as e:
            tk.Label(frame, text=f"Could not load image: {e}").pack()
        
        # File path
        path_label = tk.Label(
            frame,
            text=str(candidate['relative_path']),
            font=("Arial", 8)
        )
        path_label.pack()
        
        # Select button
        select_btn = tk.Button(
            frame,
            text="Select This Cover",
            command=lambda: self._select_candidate(index)
        )
        select_btn.pack(pady=5)
    
    def _select_candidate(self, index):
        """Select a candidate and close GUI."""
        if 0 <= index < len(self.candidates):
            self.selected = self.candidates[index]
        self.root.quit()

def select_cover_interactive(candidates, extract_dir):
    """Show interactive GUI for cover selection."""
    if not candidates:
        return None
    
    # If top candidate has very high score, auto-select
    if candidates[0]['score'] >= 200:
        return candidates[0]
    
    # Otherwise show GUI
    gui = CoverSelectorGUI(candidates, extract_dir)
    return gui.show()