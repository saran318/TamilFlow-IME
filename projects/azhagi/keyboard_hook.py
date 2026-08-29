"""
keyboard_hook.py — System-wide keyboard hook for real-time Tamil transliteration.
v4 — Race condition fixed:
  - Single worker thread reads from a queue → updates always happen in order
  - Queue draining → if user types fast, only the LATEST state is rendered
  - No more spawning a new thread per keypress (was causing out-of-order updates)
  - keyboard.write() used for Tamil injection (avoids clipboard side-effects)
  - Clipboard fallback if write() fails
  - Toast notification with WS_EX_NOACTIVATE (never steals focus)
"""

import time
import queue
import threading
import pyperclip
import keyboard
import tkinter as tk
import win32gui
import win32con
import win32clipboard
from languages.tamil.rules import transliterate_word as tamil_transliterate, generate_candidates as tamil_candidates
from languages.hindi import rules as hindi_rules, validator as hindi_validator
import config_manager
import spell_checker
import candidate_ranker
import typing_memory
import custom_key_mapping_manager as _custom_mgr

# ──────────────────────────────────────────────
# State  (processed in background thread to prevent latency)
# ──────────────────────────────────────────────
_state = {
    'active':     config_manager.load_config().get('enabled', True),
    'injecting':  False,
    'buffer':     '',       # current English word being typed (processing thread)
    'last_tamil': '',       # Tamil/Hindi text currently on screen   (worker thread)
    'hotkey':     config_manager.load_config().get('toggle_key', 'F8').lower(),    # trigger hotkey
    'language':   config_manager.load_config().get('language', 'Tamil')
}

# Ensure Hindi module is initialized
if _state['language'] == 'Hindi':
    hindi_validator.initialize()

# Undo state — tracks the last committed word so Ctrl+Z can revert it
_undo_state = {
    'tanglish': '',   # original Tanglish buffer before the commit
    'tamil':    '',   # committed transliterated text (including trailing space) on screen
}

_hook_buffer = '' # Read/written primarily on the low-level hook thread

_update_queue: queue.Queue = queue.Queue()      # (op_type, text) items for typing worker
_processing_queue: queue.Queue = queue.Queue()  # items for event processor thread

_state_callbacks = []
_state_callbacks = []

def register_state_callback(cb):
    """Register a callback that will be notified whenever the Tamil mode active state changes."""
    if cb not in _state_callbacks:
        _state_callbacks.append(cb)

def _notify_state_changed(active: bool):
    for cb in _state_callbacks:
        try:
            cb(active)
        except Exception:
            pass


# Characters that are part of the Tanglish transliteration scheme
_TANGLISH = set(
    'abcdefghijklmnopqrstuvwxyz'
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    '-'
)

# Single-char word boundaries — reset buffer, pass key through
_BOUNDARY_CHARS = set(' \t.,;:!?/\\\'\"()[]{}')

# Multi-char key names that reset the buffer
_RESET_KEY_NAMES = {
    'left', 'up', 'down',
    'home', 'end', 'page up', 'page down',
    'insert', 'delete', 'escape',
    'f1','f2','f3','f4','f5','f6','f7','f8','f9','f10','f11',
}


# ──────────────────────────────────────────────
# Toast notification  (WS_EX_NOACTIVATE = never steals keyboard focus)
# ──────────────────────────────────────────────
def _show_toast(text: str, bg_color: str):
    try:
        root = tk.Tk()
        root.overrideredirect(True)
        root.attributes('-topmost', True)
        root.attributes('-alpha', 0.93)
        root.configure(bg=bg_color)

        sw = root.winfo_screenwidth()
        w, h = 320, 58
        root.geometry(f'{w}x{h}+{sw - w - 18}+22')

        tk.Label(
            root, text=text, fg='white', bg=bg_color,
            font=('Segoe UI', 13, 'bold'), padx=16, pady=10
        ).pack(expand=True, fill='both')

        # Prevent focus stealing
        root.update_idletasks()
        hwnd = root.winfo_id()
        style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
        win32gui.SetWindowLong(
            hwnd, win32con.GWL_EXSTYLE,
            style | win32con.WS_EX_NOACTIVATE | win32con.WS_EX_TOOLWINDOW
        )

        root.after(1800, root.destroy)
        root.mainloop()
    except Exception:
        pass


# ──────────────────────────────────────────────
# Toggle
# ──────────────────────────────────────────────
def set_state_active(active: bool):
    """Set the Transliterator mode active state explicitly and notify observers."""
    if _state['active'] == active:
        return
    _reset_buffer()
    _state['active'] = active
    lang = _state['language']
    if _state['active']:
        text, color = f'🔤   {lang} Mode  —  ON',  '#1a9e3f'
        print(f'\r  [Transliterator]  {lang} mode: ON  ✅          ', flush=True)
    else:
        text, color = '⌨️   English Mode  —  OFF', '#c0392b'
        print('\r  [Transliterator]  English mode: OFF ❌          ', flush=True)
        # Drain both queues so no stale transliteration work executes after turning off
        _drain_queue(_processing_queue)
        _drain_queue(_update_queue)
    threading.Thread(target=_show_toast, args=(text, color), daemon=True).start()
    _notify_state_changed(active)

def toggle_tamil():
    """Toggle the transliterator mode active state."""
    set_state_active(not _state['active'])

def _get_transliterate(buffer):
    """
    Transliterate buffer to the active language.
    Custom mappings are checked first (O(1) lookup).
    Falls through to the normal engine if no custom match.
    """
    custom = _custom_mgr.lookup(_state['language'], buffer)
    if custom is not None:
        return custom
    if _state['language'] == 'Hindi':
        return hindi_rules.transliterate_word(buffer)
    return tamil_transliterate(buffer)

def _get_candidates(buffer):
    """
    Generate ranked candidates for the active language.
    If a custom mapping exists for the exact buffer, it is the sole candidate.
    Falls through to the normal engine otherwise.
    """
    custom = _custom_mgr.lookup(_state['language'], buffer)
    if custom is not None:
        return [custom]
    if _state['language'] == 'Hindi':
        return hindi_validator.get_candidates(buffer)
    return tamil_candidates(buffer, limit=5)


# ──────────────────────────────────────────────
# Buffer
# ──────────────────────────────────────────────
def _drain_queue(q: queue.Queue):
    """Discard all pending items in a queue (without sending the sentinel)."""
    while not q.empty():
        try:
            q.get_nowait()
        except queue.Empty:
            break


def _reset_buffer():
    global _hook_buffer
    _hook_buffer = ''
    _state['buffer'] = ''
    # DO NOT clear _state['last_tamil'] here. It must only be cleared by the worker thread
    # to avoid a race condition where the screen isn't properly backspaced.



# ──────────────────────────────────────────────
# Worker thread  — the ONLY place that touches the screen
# ──────────────────────────────────────────────
def _worker_loop():
    """
    Single dedicated thread.  Reads the queue; if multiple items are waiting,
    drain to the latest so we always render the most recent keystroke state.
    """
    while True:
        # Block until at least one update arrives
        item = _update_queue.get()
        if item is None:
            break

        # Safely unpack standard 2-tuple or 3-tuple (undo op)
        if len(item) == 3:
            op_type, text, _ = item
        else:
            op_type, text = item

        # Drain: skip intermediate updates, keep the very latest
        while not _update_queue.empty():
            try:
                latest = _update_queue.get_nowait()
                if latest is None:
                    item = None
                    break
                
                if len(latest) == 3:
                    next_op, next_text, _ = latest
                else:
                    next_op, next_text = latest

                if next_op in ('commit', 'commit_raw_enter', 'forget'):
                    item = latest
                    op_type, text = next_op, next_text
                    break
                else:
                    item = latest
                    op_type, text = next_op, next_text
            except queue.Empty:
                break

        if item is None:
            break

        # Undo op is a 3-tuple — handle separately
        if op_type == 'undo':
            _, tanglish, tamil_committed = item
            _do_undo(tanglish, tamil_committed)
        elif len(item) == 3:
            _, text, is_error = item
            _do_screen_update(op_type, text, is_error)
        elif op_type == 'forget':
            _state['last_tamil'] = ''
        else:
            _do_screen_update(op_type, text)


def _do_screen_update(op_type: str, text: str, is_error: bool = False):
    """Erase old Tamil output, inject new Tamil text."""
    # Safety guard: if Tamil mode was turned off while this item was in the queue,
    # discard the update entirely so no phantom characters appear.
    if not _state['active']:
        _state['last_tamil'] = ''
        return

    old_tamil = _state['last_tamil']
    old_codepoint_len = len(old_tamil)
    backspace_count = len(old_tamil)

    _state['injecting'] = True
    try:
        # Optimization: if the new text is just an extension of the old text,
        # we only need to type the new characters (e.g. adding a space on commit).
        if text and old_tamil and text.startswith(old_tamil):
            suffix = text[old_codepoint_len:]
            if suffix:
                if op_type in ('commit', 'commit_raw_enter'):
                    clean_suffix = suffix.rstrip(' ')
                    if clean_suffix:
                        _inject_tamil_clipboard(clean_suffix, is_error=is_error)
                    if suffix.endswith(' '):
                        keyboard.send('space')
                else:
                    _inject_tamil_fast(suffix)
        else:
            # 1. Backspace over the old Tamil text
            if backspace_count > 0:
                for _ in range(backspace_count):
                    keyboard.send('backspace')
                    time.sleep(0.002)  # Highly optimized backspace delay (2ms instead of 10ms)

            # 2. Inject new Tamil text
            if text:
                if op_type in ('commit', 'commit_raw_enter'):
                    clean_text = text.rstrip(' ')
                    if clean_text:
                        _inject_tamil_clipboard(clean_text, is_error=is_error)
                    if text.endswith(' '):
                        keyboard.send('space')
                else:
                    _inject_tamil_fast(text)

        # 3. Simulate Enter key if raw English enter was committed
        if op_type == 'commit_raw_enter':
            keyboard.send('enter')

        # 4. Update tracking state based on operation type
        if op_type in ('commit', 'commit_raw_enter'):
            _state['last_tamil'] = ''
        else:
            _state['last_tamil'] = text

    finally:
        # Small pause so synthetic events clear the hook before we unset injecting
        time.sleep(0.03)
        _state['injecting'] = False



def _do_undo(tanglish: str, tamil_committed: str):
    """
    Undo the last committed Tamil word.
    Erases the Tamil text from the screen and re-types the original Tanglish
    so the user can continue editing the word.
    """
    _state['injecting'] = True
    try:
        # Erase the committed Tamil text (+ trailing space) grapheme by grapheme
        erase_count = len(tamil_committed)
        
        for _ in range(erase_count):
            keyboard.send('backspace')
            time.sleep(0.002)  # Optimized delay (2ms)

        # Re-type the original Tanglish word so the user can see/edit it
        if tanglish:
            _inject_tamil_fast(tanglish)
            # Treat the Tanglish on-screen as 'last_tamil' so the next
            # buffer_changed update knows how many chars to erase first.
            _state['last_tamil'] = tanglish
        else:
            _state['last_tamil'] = ''

        threading.Thread(
            target=_show_toast,
            args=('↩️  Undo — reverted to Tanglish', '#7f8c8d'),
            daemon=True
        ).start()
        print(f'\r  [Transliterator]  Undo: reverted "{tamil_committed.strip()}" → "{tanglish}"', flush=True)
    finally:
        time.sleep(0.03)
        _state['injecting'] = False



def _inject_tamil_fast(text: str):
    """
    Fast Unicode injection using direct keyboard.write (zero delay).
    Bypasses the clipboard completely to prevent buffering, lag, or clashing.
    """
    try:
        # Write characters instantly in one batch
        keyboard.write(text, delay=0.0)
    except Exception:
        # Fallback to clipboard method if direct typing fails
        _inject_tamil_clipboard(text)


def _inject_tamil_clipboard(text: str, is_error: bool = False):
    """
    Inject Tamil Unicode text using the clipboard copy/paste fallback method.
    Used for final commits and spell-check formatting (wavy underlines).
    """
    prev_cf_unicode = ''
    prev_cf_html = ''
    
    html_format = win32clipboard.RegisterClipboardFormat("HTML Format")
    
    # Save previous clipboard content
    try:
        win32clipboard.OpenClipboard()
        if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
            prev_cf_unicode = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
        if win32clipboard.IsClipboardFormatAvailable(html_format):
            prev_cf_html = win32clipboard.GetClipboardData(html_format)
        win32clipboard.CloseClipboard()
    except Exception:
        pass

    try:
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        
        # Always set standard UTF-16 text
        win32clipboard.SetClipboardData(win32clipboard.CF_UNICODETEXT, text)
        
        # If it's a spelling error, set HTML format with red squiggly
        if is_error:
            html_fragment = f'<span style="text-decoration: underline wavy red;">{text}</span>'
            html_header = (
                "Version:0.9\r\n"
                "StartHTML:{0:08d}\r\n"
                "EndHTML:{1:08d}\r\n"
                "StartFragment:{2:08d}\r\n"
                "EndFragment:{3:08d}\r\n"
            )
            prefix = "<html><body><!--StartFragment-->"
            suffix = "<!--EndFragment--></body></html>"
            
            start_html = len(html_header.format(0,0,0,0).encode('utf-8'))
            start_fragment = start_html + len(prefix.encode('utf-8'))
            end_fragment = start_fragment + len(html_fragment.encode('utf-8'))
            end_html = end_fragment + len(suffix.encode('utf-8'))
            
            full_html = html_header.format(start_html, end_html, start_fragment, end_fragment) + prefix + html_fragment + suffix
            win32clipboard.SetClipboardData(html_format, full_html.encode('utf-8'))
            
        win32clipboard.CloseClipboard()
        
        # Paste the text
        time.sleep(0.01)
        keyboard.send('ctrl+v')
        time.sleep(0.03)  # Give Word enough time to process paste before restoring clipboard
    except Exception as e:
        print(f"[Injection] Clipboard copy/paste error: {e}", flush=True)
    finally:
        # Restore previous clipboard content
        try:
            time.sleep(0.015)
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            if prev_cf_unicode:
                win32clipboard.SetClipboardData(win32clipboard.CF_UNICODETEXT, prev_cf_unicode)
            if prev_cf_html:
                win32clipboard.SetClipboardData(html_format, prev_cf_html)
            win32clipboard.CloseClipboard()
        except Exception:
            pass


# ──────────────────────────────────────────────
# Main hook  (return True = allow key, return False = suppress key)
# ──────────────────────────────────────────────
def _processing_loop():
    """
    Dedicated processing thread loop. Receives keyboard events/commands from the hook
    thread, performs transliteration, queries suggestions, updates UI elements via
    StateBridge, and queues screen typing jobs to the worker thread.
    """
    while True:
        item = _processing_queue.get()
        if item is None:
            break

        op = item[0]

        if op == 'buffer_changed':
            current_buffer = item[1]
            _state['buffer'] = current_buffer
            if current_buffer:
                new_t = _get_transliterate(current_buffer)
                _update_queue.put(('update', new_t))
            else:
                _reset_buffer()
                _update_queue.put(('update', ''))

        elif op == 'commit_active':
            buffer = _state['buffer']
            
            # Generate multiple candidates and rank them
            candidates = _get_candidates(buffer)
            
            if len(candidates) > 1 and _state['language'] != 'Hindi':
                # Use the candidate ranker for intelligent selection (Tamil only for now)
                ranked = candidate_ranker.rank_candidates(buffer, candidates)
                selected_tamil = ranked[0].tamil if ranked else candidates[0]
            else:
                selected_tamil = candidates[0] if candidates else _get_transliterate(buffer)
            
            commit_text = selected_tamil + ' '
            
            is_error = False
            # Run spell check on the committed word
            if selected_tamil:
                if _state['language'] == 'Hindi':
                    if not spell_checker.is_valid_hindi(selected_tamil):
                        is_error = True
                else:
                    if not spell_checker.is_valid_tamil(selected_tamil):
                        is_error = True
            
            _update_queue.put(('commit', commit_text, is_error))
            
            # Learn the committed word into typing memory
            if buffer and selected_tamil:
                typing_memory.learn_word(buffer, selected_tamil)
            
            # Save undo state BEFORE resetting buffer
            _undo_state['tanglish'] = buffer
            _undo_state['tamil']    = commit_text
            
            _reset_buffer()

        elif op == 'commit_raw_enter':
            eng_text = _state['buffer']
            _update_queue.put(('commit_raw_enter', eng_text))
            _reset_buffer()

        elif op == 'escape':
            _reset_buffer()
            _update_queue.put(('update', ''))

        elif op == 'undo_word':
            tanglish        = _undo_state['tanglish']
            tamil_committed = _undo_state['tamil']
            if tamil_committed:
                # Clear undo state — only one level of undo
                _undo_state['tanglish'] = ''
                _undo_state['tamil']    = ''
                # Restore hook buffer so user can continue editing
                global _hook_buffer
                _hook_buffer     = tanglish
                _state['buffer'] = tanglish
                _update_queue.put(('undo', tanglish, tamil_committed))

        elif op == 'reset':
            _reset_buffer()
            _update_queue.put(('forget', ''))




def _on_key(event: keyboard.KeyboardEvent) -> bool:
    global _hook_buffer

    # Our own synthetic keystrokes must pass through untouched
    if _state['injecting']:
        return True

    if event.event_type != keyboard.KEY_DOWN:
        return True

    key = event.name or ''   # name can be None for unknown scan codes

    # If the key contains any Tamil Unicode character, it is a synthetic event from our own injection.
    # We must allow it to pass through and NEVER reset the buffer or block it.
    if any('\u0B80' <= c <= '\u0BFF' for c in key):
        return True

    # ── Configured hotkey: toggle (always active) ──
    current_hotkey = _state.get('hotkey', 'f8').lower()
    
    is_match = False
    if '+' in current_hotkey:
        parts = current_hotkey.split('+')
        main_key = parts[-1].strip()
        modifiers = [p.strip() for p in parts[:-1]]
        if key == main_key and all(keyboard.is_pressed(mod) for mod in modifiers):
            is_match = True
    else:
        if key == current_hotkey:
            is_match = True

    if is_match:
        threading.Thread(target=toggle_tamil, daemon=True).start()
        return False   # consume hotkey event

    # ── Tamil mode OFF → pass everything through ──
    if not _state['active']:
        return True



    # ── Suggestions Interception (checks _hook_buffer instead of _state to prevent race) ──
    if _state['active'] and _hook_buffer:
        if key == 'space':
            _hook_buffer = ''
            _processing_queue.put(('commit_active',))
            return False
            
        elif key == 'enter':
            _hook_buffer = ''
            _processing_queue.put(('commit_raw_enter',))
            return False
            
        elif key == 'escape':
            _hook_buffer = ''
            _processing_queue.put(('escape',))
            return False
            


    # ── Ctrl+Z: Undo last committed Tamil word ──
    if keyboard.is_pressed('ctrl') and key == 'z':
        if _undo_state['tamil']:   # only intercept when there is something to undo
            _hook_buffer = ''
            _processing_queue.put(('undo_word',))
            return False           # consume Ctrl+Z — don't let the app undo too
        return True                # nothing to undo → pass through normally

    # ── Modifier combos (Ctrl/Alt/Win) → reset + pass through ──
    #    This preserves ALL shortcuts: Ctrl+C, Ctrl+V, Alt+Tab, etc.
    if (keyboard.is_pressed('ctrl') or
            keyboard.is_pressed('alt') or
            keyboard.is_pressed('windows')):
        _hook_buffer = ''
        _processing_queue.put(('reset',))
        return True

    # ── Backspace ──
    if key == 'backspace':
        if _hook_buffer:
            _hook_buffer = _hook_buffer[:-1]
            _processing_queue.put(('buffer_changed', _hook_buffer))
            return False   # we handle deletion
        else:
            _hook_buffer = ''
            _processing_queue.put(('reset',))
            return True    # let OS backspace work on whatever's before cursor

    # ── Enter / Tab / Space ──
    if key in ('enter', 'tab', 'space'):
        _hook_buffer = ''
        _processing_queue.put(('reset',))
        return True

    # ── Single-char punctuation / boundary ──
    if len(key) == 1 and key in _BOUNDARY_CHARS:
        _hook_buffer = ''
        _processing_queue.put(('reset',))
        return True

    # ── Navigation & other function keys ──
    if key in _RESET_KEY_NAMES:
        _hook_buffer = ''
        _processing_queue.put(('reset',))
        return True

    # ── Tanglish alphabetic char → intercept and transliterate ──
    if key in _TANGLISH:
        _hook_buffer += key
        _processing_queue.put(('buffer_changed', _hook_buffer))
        return False   # suppress raw English letter

    # ── Anything else (digits, symbols, …) → reset + pass through ──
    _hook_buffer = ''
    _processing_queue.put(('reset',))
    return True




# ──────────────────────────────────────────────
# Public API
# ──────────────────────────────────────────────
_processor_thread = None

def start_hook():
    global _processor_thread
    # Start the event processor thread
    _processor_thread = threading.Thread(target=_processing_loop, daemon=True, name='TransliteratorProcessor')
    _processor_thread.start()

    # Start the single worker thread
    worker = threading.Thread(target=_worker_loop, daemon=True, name='TransliteratorWorker')
    worker.start()

    print('  [Transliterator]  Keyboard hook installed.', flush=True)
    hotkey_str = _state.get('hotkey', 'f12').upper()
    print(f'  [Transliterator]  Press {hotkey_str} to toggle Tamil / English mode.', flush=True)
    print('  [Transliterator]  Ctrl/Alt/Win shortcuts work normally.', flush=True)
    print('  [Transliterator]  Tray app running. Use tray menu or Ctrl+C to quit.\n', flush=True)

    keyboard.hook(_on_key, suppress=True)


def stop_hook():
    keyboard.unhook_all()
    _processing_queue.put(None)  # signal processor to stop
    _update_queue.put(None)      # signal worker to stop
    print('\n  [Transliterator]  Hook removed. Bye!', flush=True)
