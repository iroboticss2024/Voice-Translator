import os
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import json
import time
from deep_translator import GoogleTranslator
from gtts import gTTS
import pygame

class ImprovedTranslatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Multilingual Translator & Voice System")
        self.root.geometry("800x650")
        
        # Define language options with their codes
        self.languages = {
            'kn': 'Kannada',
            'ml': 'Malayalam',
            'ta': 'Tamil',
            'te': 'Telugu',
            'hi': 'Hindi',
            'bn': 'Bengali',
            'gu': 'Gujarati',
            'mr': 'Marathi',
            'pa': 'Punjabi',
            'en': 'English'
        }
        
        self.saved_texts = []
        self.max_words = 250  # Maximum word limit for translation
        
        # Create audio directory if not exists
        if not os.path.exists("audio_output"):
            os.makedirs("audio_output")
        
        # Load saved texts
        self.load_saved_texts()
        
        # Create the UI
        self.create_widgets()
        
        # Initialize pygame for audio playback
        pygame.mixer.init()
    
    def create_widgets(self):
        # Create main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Top section: Text input area
        input_frame = ttk.LabelFrame(main_frame, text="Enter Text (250 words max)", padding="10")
        input_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Text input with word counter
        self.text_input = scrolledtext.ScrolledText(input_frame, wrap=tk.WORD, height=10)
        self.text_input.pack(fill=tk.BOTH, expand=True)
        self.text_input.bind("<KeyRelease>", self.update_word_count)
        
        # Word count display
        self.word_count_var = tk.StringVar()
        self.word_count_var.set(f"Word count: 0/{self.max_words}")
        word_count_label = ttk.Label(input_frame, textvariable=self.word_count_var)
        word_count_label.pack(anchor=tk.E, pady=5)
        
        # Middle section: Language selection
        lang_frame = ttk.LabelFrame(main_frame, text="Select Languages", padding="10")
        lang_frame.pack(fill=tk.X, pady=5)
        
        # Create a grid of checkbuttons instead of radio buttons
        self.selected_langs = {}
        row, col = 0, 0
        max_cols = 3
        
        for code, name in self.languages.items():
            # Create a variable for each language
            var = tk.BooleanVar(value=False)
            self.selected_langs[code] = var
            
            # Create checkbutton
            ttk.Checkbutton(
                lang_frame,
                text=name,
                variable=var
            ).grid(row=row, column=col, sticky=tk.W, padx=10, pady=5)
            
            # Update grid position
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
        
        # "Select All" option
        self.select_all_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            lang_frame,
            text="Select All Languages",
            variable=self.select_all_var,
            command=self.toggle_all_languages
        ).grid(row=row+1, column=0, columnspan=max_cols, sticky=tk.W, padx=10, pady=10)
        
        # Bottom section: Saved texts
        saved_frame = ttk.LabelFrame(main_frame, text="Saved Texts", padding="10")
        saved_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Listbox with scrollbar
        listbox_frame = ttk.Frame(saved_frame)
        listbox_frame.pack(fill=tk.BOTH, expand=True)
        
        self.saved_listbox = tk.Listbox(listbox_frame, height=6)
        self.saved_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=self.saved_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.saved_listbox.config(yscrollcommand=scrollbar.set)
        
        # Double-click to load text
        self.saved_listbox.bind("<Double-1>", self.load_selected_text)
        
        # Update the saved texts listbox
        self.update_saved_listbox()
        
        # Button section
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        # Save text button
        ttk.Button(
            button_frame,
            text="Save Current Text",
            command=self.save_current_text
        ).pack(side=tk.LEFT, padx=5)
        
        # Delete text button
        ttk.Button(
            button_frame,
            text="Delete Selected Text",
            command=self.delete_selected_text
        ).pack(side=tk.LEFT, padx=5)
        
        # "Clear All" button
        ttk.Button(
            button_frame,
            text="Clear Input",
            command=self.clear_input
        ).pack(side=tk.LEFT, padx=5)
        
        # Translate and speak button
        ttk.Button(
            button_frame,
            text="Translate & Speak",
            command=self.translate_and_speak_threaded,
            style="Accent.TButton"
        ).pack(side=tk.RIGHT, padx=5)
        
        # Create an accent button style
        style = ttk.Style()
        style.configure("Accent.TButton", font=("Arial", 10, "bold"))
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(fill=tk.X, pady=5)
    
    def update_word_count(self, event=None):
        """Update the word count display and limit text if necessary"""
        text = self.text_input.get("1.0", tk.END).strip()
        words = text.split()
        word_count = len(words)
        
        # Update counter
        self.word_count_var.set(f"Word count: {word_count}/{self.max_words}")
        
        # If over limit, truncate text
        if word_count > self.max_words:
            truncated_text = " ".join(words[:self.max_words])
            
            # Save cursor position
            cursor_pos = self.text_input.index(tk.INSERT)
            
            # Replace text with truncated version
            self.text_input.delete("1.0", tk.END)
            self.text_input.insert("1.0", truncated_text)
            
            # Try to restore cursor position
            try:
                self.text_input.mark_set(tk.INSERT, cursor_pos)
            except:
                pass
            
            # Update display
            self.word_count_var.set(f"Word count: {self.max_words}/{self.max_words}")
            
            # Notify user
            messagebox.showwarning("Word Limit", f"Text has been truncated to {self.max_words} words.")
    
    def toggle_all_languages(self):
        """Toggle all language checkboxes based on 'Select All' state"""
        state = self.select_all_var.get()
        for lang_var in self.selected_langs.values():
            lang_var.set(state)
    
    def clear_input(self):
        """Clear the input text area"""
        self.text_input.delete("1.0", tk.END)
        self.update_word_count()
    
    def save_current_text(self):
        """Save the current text for future use"""
        text = self.text_input.get("1.0", tk.END).strip()
        
        if not text:
            messagebox.showwarning("Empty Text", "Please enter some text to save.")
            return
        
        # Check if already exists
        if text in self.saved_texts:
            messagebox.showinfo("Already Saved", "This text is already in your saved texts.")
            return
        
        # Add to saved list
        self.saved_texts.append(text)
        self.update_saved_listbox()
        self.save_texts_to_file()
        
        messagebox.showinfo("Text Saved", "Text has been saved successfully.")
    
    def update_saved_listbox(self):
        """Update the saved texts listbox"""
        self.saved_listbox.delete(0, tk.END)
        
        for i, text in enumerate(self.saved_texts):
            # Show a preview of the text
            preview = text[:40] + "..." if len(text) > 40 else text
            self.saved_listbox.insert(tk.END, f"{i+1}. {preview}")
    
    def load_selected_text(self, event=None):
        """Load selected text into input area"""
        selected = self.saved_listbox.curselection()
        
        if not selected:
            return
        
        idx = selected[0]
        if 0 <= idx < len(self.saved_texts):
            # Load the text
            self.text_input.delete("1.0", tk.END)
            self.text_input.insert("1.0", self.saved_texts[idx])
            self.update_word_count()
    
    def delete_selected_text(self):
        """Delete the selected text from saved texts"""
        selected = self.saved_listbox.curselection()
        
        if not selected:
            messagebox.showwarning("No Selection", "Please select a text to delete.")
            return
        
        idx = selected[0]
        if 0 <= idx < len(self.saved_texts):
            # Delete and update
            del self.saved_texts[idx]
            self.update_saved_listbox()
            self.save_texts_to_file()
            
            messagebox.showinfo("Text Deleted", "Selected text has been deleted.")
    
    def save_texts_to_file(self):
        """Save texts to a JSON file"""
        try:
            with open("saved_translations.json", "w", encoding="utf-8") as f:
                json.dump(self.saved_texts, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save texts: {str(e)}")
    
    def load_saved_texts(self):
        """Load saved texts from file"""
        try:
            if os.path.exists("saved_translations.json"):
                with open("saved_translations.json", "r", encoding="utf-8") as f:
                    self.saved_texts = json.load(f)
        except Exception as e:
            messagebox.showerror("Load Error", f"Could not load saved texts: {str(e)}")
            self.saved_texts = []
    
    def translate_and_speak_threaded(self):
        """Start translation in a separate thread to keep UI responsive"""
        # Get the text to translate
        text = self.text_input.get("1.0", tk.END).strip()
        
        if not text:
            messagebox.showwarning("Empty Text", "Please enter some text to translate.")
            return
        
        # Get selected languages
        selected = {code: var.get() for code, var in self.selected_langs.items()}
        selected_langs = [code for code, is_selected in selected.items() if is_selected]
        
        if not selected_langs:
            messagebox.showwarning("No Language Selected", "Please select at least one language.")
            return
        
        # Start the thread
        thread = threading.Thread(target=self.translate_and_speak, args=(text, selected_langs))
        thread.daemon = True
        thread.start()
    
    def translate_and_speak(self, text, language_codes):
        """Translate and speak text in the selected languages"""
        # Create a progress window
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Translation Progress")
        progress_window.geometry("500x200")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        # Progress label
        progress_label = ttk.Label(progress_window, text="", wraplength=450)
        progress_label.pack(pady=20)
        
        # Progress bar
        progress_bar = ttk.Progressbar(progress_window, mode='determinate', maximum=len(language_codes))
        progress_bar.pack(fill=tk.X, padx=20, pady=10)
        
        # Cancel button
        cancel_var = tk.BooleanVar(value=False)
        
        def cancel_operation():
            cancel_var.set(True)
            progress_label.config(text="Canceling...")
        
        cancel_button = ttk.Button(progress_window, text="Cancel", command=cancel_operation)
        cancel_button.pack(pady=10)
        
        # Process each language
        for i, lang_code in enumerate(language_codes):
            if cancel_var.get():
                break
                
            lang_name = self.languages.get(lang_code, lang_code)
            
            # Update progress
            progress_label.config(text=f"Translating to {lang_name}...")
            progress_bar['value'] = i
            progress_window.update()
            
            try:
                # Translate using deep-translator
                translator = GoogleTranslator(source='auto', target=lang_code)
                
                # For long texts, we may need to split into chunks
                # GoogleTranslator has a limit of ~5000 characters per request
                if len(text) > 4500:
                    # Simple chunking by sentences to avoid cutting words/meaning
                    chunks = []
                    sentences = text.replace('!', '.').replace('?', '.').split('.')
                    current_chunk = ""
                    
                    for sentence in sentences:
                        if not sentence.strip():
                            continue
                            
                        # Add period back
                        formatted_sentence = sentence.strip() + ". "
                        
                        if len(current_chunk) + len(formatted_sentence) > 4000:
                            chunks.append(current_chunk)
                            current_chunk = formatted_sentence
                        else:
                            current_chunk += formatted_sentence
                    
                    # Add final chunk if not empty
                    if current_chunk:
                        chunks.append(current_chunk)
                    
                    # Translate each chunk
                    translated_chunks = []
                    for j, chunk in enumerate(chunks):
                        progress_label.config(text=f"Translating to {lang_name} (part {j+1}/{len(chunks)})...")
                        progress_window.update()
                        
                        translated_chunk = translator.translate(chunk)
                        translated_chunks.append(translated_chunk)
                        
                        # Small delay to avoid rate limiting
                        time.sleep(0.5)
                    
                    translated_text = " ".join(translated_chunks)
                else:
                    # Translate in one go
                    translated_text = translator.translate(text)
                
                # Update progress for TTS
                progress_label.config(text=f"Generating {lang_name} audio...")
                progress_window.update()
                
                # Generate speech
                output_file = f"audio_output/output_{lang_code}.mp3"
                tts = gTTS(text=translated_text, lang=lang_code, slow=False)
                
                # Fix for playback error: Make sure to stop any playing audio before saving a new file
                if pygame.mixer.music.get_busy():
                    pygame.mixer.music.stop()
                
                # Fix: Add a small delay before saving the file to ensure any file operations are complete
                time.sleep(0.1)
                
                # Make sure the file is not in use before saving
                try:
                    tts.save(output_file)
                except Exception as e:
                    # If error occurs during save, try with a unique filename
                    timestamp = int(time.time())
                    output_file = f"audio_output/output_{lang_code}_{timestamp}.mp3"
                    tts.save(output_file)
                
                # Play the audio
                progress_label.config(text=f"Playing {lang_name} audio...")
                progress_window.update()
                
                # Fix: Ensure pygame mixer is properly initialized before each playback
                if not pygame.mixer.get_init():
                    pygame.mixer.init()
                
                # Fix: Add a small delay before loading the file
                time.sleep(0.2)
                
                # Load and play with error handling
                try:
                    pygame.mixer.music.load(output_file)
                    pygame.mixer.music.play()
                except Exception as e:
                    # Try re-initializing pygame mixer and loading again
                    pygame.mixer.quit()
                    time.sleep(0.5)
                    pygame.mixer.init()
                    time.sleep(0.5)
                    pygame.mixer.music.load(output_file)
                    pygame.mixer.music.play()
                
                # Wait for audio to finish
                while pygame.mixer.music.get_busy():
                    if cancel_var.get():
                        pygame.mixer.music.stop()
                        break
                    
                    time.sleep(0.1)
                    progress_window.update()
                
                # Add delay between languages
                time.sleep(0.5)
                
            except Exception as e:
                progress_label.config(text=f"Error with {lang_name}: {str(e)}")
                progress_window.update()
                time.sleep(2)
        
        # Complete
        if not cancel_var.get():
            progress_label.config(text="All translations completed!")
            cancel_button.config(text="Close")
            progress_bar['value'] = len(language_codes)
        else:
            progress_label.config(text="Operation canceled.")
        
        # Update status bar in main window
        self.status_var.set("Translation completed.")
        self.root.update()

if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = ImprovedTranslatorApp(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Application Error", f"An unexpected error occurred: {str(e)}")
    finally:
        # Make sure to properly quit pygame
        pygame.mixer.quit()
        pygame.quit()