# Kai Wang
# 11/10/25
# Chord Game
# This program runs an interactive chord quiz game designed to help music theory
# students memorize the component notes of major triad chords.
# The user selects the notes of the chord being tested on a piano
# made with Tkinter canvases until a timer runs out. 

# AI Contributions: 
# This code was generated with the assistance of ChatGPT.
# Manual edits were made to the program's UI.
# Conversations and code prompts are documented separately in the AI Conversation Document.
# Link to conversations with AI: https://chatgpt.com/share/6911057b-9528-8011-8f72-7b3753c26a44

import tkinter as tk
import random

# ---------- Defining Constants ----------
# These constants define the visual appearance and layout of the piano keyboard
WHITE_KEY_WIDTH = 40      # Width of each white key in pixels
WHITE_KEY_HEIGHT = 180    # Height of each white key in pixels
BLACK_KEY_WIDTH = 26      # Width of each black key in pixels
BLACK_KEY_HEIGHT = 110    # Height of each black key in pixels
OCTAVES = 2               # Number of octaves to display on the piano
START_OCTAVE = 4          # Starting octave number (e.g., C4 is middle C)
TIMER_SECONDS = 120       # Game duration in seconds (2 minutes)

# List of all possible musical notes in order
MUSICAL_NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
# List of white key notes in left-to-right order
WHITE_ORDER = ["C", "D", "E", "F", "G", "A", "B"]

# ---------- Global state ----------
# Create the main application window
root = tk.Tk()
root.title("Chord Memorization Game (Prototype)")
root.configure(bg='light yellow')  # Set background color

# Initialize global variables that track the game state
canvas = None        # Will store the drawing area for the piano
keys = []            # List to store information about each piano key
id_to_key = {}       # Dictionary to map canvas object IDs to key information (nested dictionaries)
target_chord = None  # Will store the current chord to identify (root, third, fifth)
correct_count = 0    # Counter for correct answers
attempts = 0         # Counter for total attempts
time_left = TIMER_SECONDS  # Remaining game time in seconds
time_up = False      # Flag to indicate if time has run out

# Tkinter variables that automatically update the display when changed
prompt_var = tk.StringVar()   # Shows instructions and current chord
score_var = tk.StringVar()    # Shows current score
timer_var = tk.StringVar()    # Shows remaining time
feedback_var = tk.StringVar() # Shows feedback messages

# ---------- UI layout ----------
# Manually added type hints, learned from https://www.geeksforgeeks.org/python/type-hints-in-python/
def build_ui() -> None:
    """Builds the user interface with labels, buttons, and the piano canvas"""
    global canvas
    
    # Create top frame for instructions and information
    # Light yellow background for better aesthetics, suggested by Eddy Z.
    top = tk.Frame(root, bg='light yellow')
    top.pack(side="top", fill="x", pady=(6,0))
    
    # Set and display the initial instructions
    prompt_var.set("Click the notes that make up the chord shown below. Selected notes are highlighted grey.")
    tk.Label(top, textvariable=prompt_var, font=("Arial", 14), bg='light yellow', fg='black').pack(pady=(10,0))
    
    # Create frame for score, timer, and feedback displays
    info = tk.Frame(top, bg='light yellow')
    info.pack()
    
    # Initialize and display score label
    score_var.set("Current Score: 0/0")
    tk.Label(info, textvariable=score_var, font=("Arial", 12), bg='light yellow', fg='black').pack(side="left", padx=8)
    
    # Initialize and display timer label
    timer_var.set("Time left: 2:00")
    tk.Label(info, textvariable=timer_var, font=("Arial", 12), bg='light yellow', fg='black').pack(side="left", padx=8)
    
    # Initialize and display feedback label (starts empty)
    feedback_var.set("")
    tk.Label(info, textvariable=feedback_var, font=("Arial", 12), bg='light yellow', fg='black').pack(side="left", padx=8)
    
    # Create frame for control buttons
    controls = tk.Frame(top, bg='light yellow')
    controls.pack(pady=4)
    
    # Define click handlers for the control buttons
    def on_reset_label_click(event):
        reset_selection()  # Clear all selected keys
    
    def on_hint_label_click(event):
        show_hint()  # Show a hint about the current chord
    
    def on_quit_label_click(event):
        root.quit()  # Exit the program
    
    # Create Reset Selection button (using Label widget for better appearance)
    reset_label = tk.Label(controls, text="Reset Selection",
                        bg="#F3F38F", fg='black',
                        bd=1, relief='solid', padx=8, pady=4)
    reset_label.pack(side="left", padx=6)
    reset_label.bind("<Button-1>", on_reset_label_click)
    
    # Create Hint button
    hint_label = tk.Label(controls, text="Hint",
                        bg='#F3F38F', fg='black',
                        bd=1, relief='solid', padx=8, pady=4)
    hint_label.pack(side="left", padx=6)
    hint_label.bind("<Button-1>", on_hint_label_click)
    
    # Create Quit button
    quit_label = tk.Label(controls, text="Quit",
                        bg='#F3F38F', fg='black',
                        bd=1, relief='solid', padx=8, pady=4)
    quit_label.pack(side="left", padx=6)
    quit_label.bind("<Button-1>", on_quit_label_click)
    
    # Calculate canvas size based on number of white keys
    total_white_keys = 7 * OCTAVES  # 7 white keys per octave
    canvas_width = total_white_keys * WHITE_KEY_WIDTH
    canvas_height = WHITE_KEY_HEIGHT
    
    # Create the canvas where the piano keyboard will be drawn
    canvas = tk.Canvas(root, width=canvas_width, height=canvas_height, bg='light yellow')
    canvas.pack(pady=8)
    
    return canvas

# ---------- Drawing the keyboard ----------
def draw_keyboard() -> None:
    """
    Draws the piano keyboard with white and black keys.
    Labels white keys with their note names and sets up click detection.
    """
    global keys, id_to_key
    
    # Clear the Canvas and reset tracking variables
    # Remove any previously drawn piano keys from the screen
    canvas.delete("all")
    # Reset our lists that track keyboard information
    keys = []
    id_to_key = {}
    
    # Prepare to track white key positions for black key placement
    # This list will remember where each white key is drawn so we can position black keys above them
    white_positions = []  # Stores (note, octave, x-position) for each white key
    x = 0  # Start drawing at the very left edge of the canvas
    
    # Draw all whtie keys
    # Loop through each octave (e.g., octave 4, then octave 5)
    for octave in range(START_OCTAVE, START_OCTAVE + OCTAVES):
        # Loop through each white note in order: C, D, E, F, G, A, B
        for musical_note in WHITE_ORDER:
            # Create the full note name like "C4", "D4", etc.
            note_name = f"{musical_note}{octave}"
            
            # Draw the white key rectangle
            # Create a white rectangle for this key at position x, stretching to x+width
            # The rectangle goes from top (y=0) to bottom (y=WHITE_KEY_HEIGHT)
            # rect is just a number
            rect = canvas.create_rectangle(x, 0, x + WHITE_KEY_WIDTH, WHITE_KEY_HEIGHT,
                                           fill="white", outline="black", tags=("key",))
            
            # Add the note labels to the white keys
            # Place text at the center of the key (x + half width) 
            # Position text 16 pixels up from the bottom of the key
            canvas.create_text(x + WHITE_KEY_WIDTH/2, WHITE_KEY_HEIGHT - 16,
                             text=note_name, font=("Arial", 9), fill='black')
            
            # Store information about this white key
            # Remember this key's ID, note name, that it's white, and that it's not selected
            key = {"id": rect, "musical_note": musical_note, "is_black": False, "selected": False}
            keys.append(key)
            # Remember this key's position for black key placement later
            white_positions.append((musical_note, octave, x))
            
            # Move x position to the right for the next white key
            x += WHITE_KEY_WIDTH  # Shift right by one white key width for the next key
    
    # Define where the black keys go
    # This dictionary maps white keys to their adjacent black keys:
    # C gets C#, D gets D#, F gets F#, etc. (E and B don't have black keys after them)
    black_map = {"C": "C#", "D": "D#", "F": "F#", "G": "G#", "A": "A#"}
    
    # Draw black keys on top of white keys
    # Loop through each octave again to place black keys
    for octave_index, octave in enumerate(range(START_OCTAVE, START_OCTAVE + OCTAVES)):
        # Calculate where this octave's keys start in our white_positions list
        base = octave_index * len(WHITE_ORDER)
        # Loop through each white key in this octave
        for i, musical_note in enumerate(WHITE_ORDER):
            # Only draw black keys for notes that have them (C, D, F, G, A)
            if musical_note in black_map:
                # Get the corresponding white key's position
                # Look up where the white key was drawn (we ignore the note and octave, just need x-position)
                _, _, white_x = white_positions[base + i]
                
                # Calculate black key position
                # Place black key starting from the white key's right edge, shifted left by half black key width
                # This centers the black key over the gap between white keys
                black_x = white_x + WHITE_KEY_WIDTH - (BLACK_KEY_WIDTH // 2)
                # Create the black key's note name like "C#4", "D#4", etc.
                note_name = f"{black_map[musical_note]}{octave}"
                
                # Draw the black key rectangle
                # Black keys are shorter than white keys (BLACK_KEY_HEIGHT vs WHITE_KEY_HEIGHT)
                rect = canvas.create_rectangle(black_x, 0, black_x + BLACK_KEY_WIDTH, BLACK_KEY_HEIGHT,
                                               fill="black", outline="black", tags=("key",))
                
                # Store information about this black key
                key = {"id": rect, "musical_note": black_map[musical_note], "is_black": True, "selected": False}
                keys.append(key)
    
    # Set up click detection for all keys
    # Create a quick lookup table: given a canvas shape ID, find its key information
    for k in keys:
        id_to_key[k["id"]] = k
    
    # Make every key respond to mouse clicks by calling on_key_click function
    canvas.tag_bind("key", "<Button-1>", on_key_click)

# ---------- Game logic ----------
def on_key_click(event) -> None:
    """Handles mouse clicks on piano keys - toggles selection state"""
    global time_up
    
    # Ignore clicks if time has run out
    # Permanantly fixes feedback_var
    if time_up:
        feedback_var.set("Time's up! Score no longer updates.")
        return
    
    # Get the canvas object that was clicked
    clicked = canvas.find_withtag("current")
    # Safety check to prevent errors when handling clicks on non-keys
    if not clicked:
        return
    
    clicked_key_id = clicked[0]  # Get the canvas ID of clicked object
    key = id_to_key.get(clicked_key_id)  # Look up key information
    if not key:
        return
    
    # Toggle selection state of the key (select/deselect)
    if key["selected"]:
        # Key was selected, now deselect it
        key["selected"] = False
        # Restore original color
        canvas.itemconfigure(clicked_key_id, fill="black" if key["is_black"] else "white")
    else:
        # Key was not selected, now select it
        key["selected"] = True
        # Change color to grey to show selection
        canvas.itemconfigure(clicked_key_id, fill="grey")
    
    # Check if current selection matches the target chord
    check_answer()

def get_selected_musical_notes() -> set[str]:
    """Returns a set of all currently selected note names"""
    musical_notes = set()  # Use set to avoid duplicates, unordered collection of unique elements
    for k in keys:
        if k["selected"]:
            musical_notes.add(k["musical_note"])  # Add note name to set of selected notes
    return musical_notes

def reset_selection() -> None:
    """Deselects all keys and restores their original colors"""
    for k in keys:
        k["selected"] = False
        # Restore original color based on key type
        canvas.itemconfigure(k["id"], fill="black" if k["is_black"] else "white")

# ---------- Chord logic & scoring ----------
def new_chord(initial=False) -> None:
    """Generates a new random major chord for the user to identify"""
    global target_chord
    
    # Randomly choose a root note
    root_musical_note = random.choice(MUSICAL_NOTES)
    root_index = MUSICAL_NOTES.index(root_musical_note)
    
    # Calculate the third and fifth notes of the major chord
    # Major third is 4 half-steps up, perfect fifth is 7 half-steps up
    third = MUSICAL_NOTES[(root_index + 4) % 12]  # %12 accounts for different octaves
    fifth = MUSICAL_NOTES[(root_index + 7) % 12]
    
    # Store the target chord notes
    target_chord = (root_musical_note, third, fifth)
    
    # Update the prompt to show the new chord
    if initial:
        # Keep instructional text for first chord
        current_prompt = prompt_var.get()
        chord_prompt = f"Select the notes for: {root_musical_note} major chord"
        prompt_var.set(f"{current_prompt}\n{chord_prompt}")
    else:
        prompt_var.set(f"Select the notes for: {root_musical_note} major chord")
    
    # Clear any previous feedback
    feedback_var.set("")
    reset_selection()  # Clear any existing selections

def update_score_label() -> None:
    """Updates the score display with current correct/attempt counts"""
    score_var.set(f"Current Score: {correct_count}/{attempts}")

def check_answer() -> None:
    """
    Checks if the currently selected notes match the target chord.
    Updates score and provides feedback.
    """
    global attempts, correct_count, time_up
    
    # Get the set of currently selected notes
    selected_notes = get_selected_musical_notes()
    
    # Only check if at least 3 notes are selected (triad chords have 3 notes)
    if len(selected_notes) >= 3:
        # Only count attempts if time hasn't run out
        if not time_up:
            attempts += 1
        
        # Convert target chord to set for easy comparison (order doesn't matter)
        target_set = set(target_chord)
        
        # Check if selection matches target chord exactly
        if selected_notes == target_set:
            # Correct answer
            if not time_up:
                correct_count += 1  # Only count if time remains
            update_score_label()
            feedback_var.set("Correct! 🎉")
            
            # Flash correct keys in green
            for k in keys:
                if k["selected"]:
                    canvas.itemconfigure(k["id"], fill="green")
            
            # After short 700ms delay, generate new chord (if time remains)
            # lambda used to pass a function parameter from new_chord() to after() AFTER delay
            root.after(700, lambda: new_chord() if not time_up else None)
        else:
            # Incorrect answer
            update_score_label()
            feedback_var.set("Incorrect — try again.")
            
            # Clear selection after brief 300ms delay so user can try again
            root.after(300, reset_selection)
    else:
        # Not enough notes selected yet, clear feedback
        feedback_var.set("")

# ---------- Hint ----------
def show_hint() -> None:
    """Displays the second note (the third) of the current chord as a hint"""
    if target_chord:
        feedback_var.set(f"Second Note: {target_chord[1]}")

# ---------- Timer ----------
def update_timer_label() -> None:
    """Updates the timer display with formatted minutes and seconds"""
    mins = time_left // 60  # Calculate minutes
    secs = time_left % 60   # Calculate seconds
    timer_var.set(f"Time left: {mins}:{secs:02d}")  # Format as MM:SS with consistent second formatting (xx or 0x)

def end_time() -> None:
    """Handles end of game when timer reaches zero"""
    global time_up
    time_up = True  # Stops score from updating
    update_timer_label()
    feedback_var.set("Time's up! Final score locked.")
    

def tick() -> None:
    """Timer function that counts down each second"""
    global time_left
    if time_left > 0:
        time_left -= 1  # Decrement timer
        update_timer_label()
        # Schedule next tick in 1000ms (1 second)
        root.after(1000, tick)
        if time_left == 0:
            end_time()  # Handle end of game
    else:
        end_time()

# ---------- Start program ----------
def main():
    """Main function that starts the game"""
    global canvas
    
    # Build the user interface
    canvas = build_ui()
    
    # Draw the piano keyboard
    draw_keyboard()
    
    # Generate the first chord
    new_chord(initial=True)
    
    # Initialize display labels
    update_score_label()
    update_timer_label()
    
    # Start the countdown timer (calls tick every 1000ms)
    root.after(1000, tick)
    
    # Start the Tkinter event loop (keeps program running)
    root.mainloop()

# This runs the program when the script is executed directly
if __name__ == "__main__":
    main()