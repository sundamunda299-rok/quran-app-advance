package com.aaris.quran;

import android.app.UiAutomation;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.view.KeyCharacterMap;
import android.view.View;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputConnection;
import android.view.inspector.WindowInspector;
import androidx.test.platform.app.InstrumentationRegistry;
import java.awt.Toolkit;
import java.awt.datatransfer.Clipboard;
import java.awt.datatransfer.DataFlavor;
import java.awt.datatransfer.StringSelection;
import java.awt.event.InputEvent;
import java.awt.event.InputMethodEvent;
import java.awt.event.InputMethodListener;
import java.awt.event.KeyEvent;
import java.awt.event.KeyListener;
import java.text.AttributedCharacterIterator;
import java.util.List;
import java.util.function.Supplier;
import javax.swing.JPanel;
import javax.swing.SwingUtilities;
import javax.swing.Timer;
import org.robolectric.simulator.KeyboardHandler;
import org.robolectric.simulator.SimulatorPanelRegistry;

/**
 * Host input adapter for the preview, never packaged in the Android app.
 *
 * Robolectric 4.18 ignores AWT KEY_TYPED and loses modifier state across its queued callbacks.
 * This listener sends actual host text through Android's normal InputConnection and snapshots
 * navigation modifiers before queueing. It never calls an application query/parser method.
 */
public final class PreviewKeyboardBridge implements KeyListener, InputMethodListener {
    private final Handler main = new Handler(Looper.getMainLooper());
    private final UiAutomation automation = InstrumentationRegistry.getInstrumentation().getUiAutomation();
    private final Supplier<Clipboard> clipboard;
    private char pendingHighSurrogate;

    public PreviewKeyboardBridge() {
        this(() -> Toolkit.getDefaultToolkit().getSystemClipboard());
    }

    PreviewKeyboardBridge(Supplier<Clipboard> clipboard) {
        this.clipboard = clipboard;
    }

    /** Call after constructing Simulator, so AWT's headless setting is already configured. */
    public static void install() {
        Timer installer = new Timer(100, null);
        installer.addActionListener(event -> {
            JPanel panel = SimulatorPanelRegistry.getActivePanel();
            if (panel == null) return;
            if (Boolean.TRUE.equals(panel.getClientProperty("aaris.preview.keyboard"))) {
                installer.stop();
                return;
            }
            for (KeyListener listener : panel.getKeyListeners()) {
                if (listener instanceof KeyboardHandler) panel.removeKeyListener(listener);
            }
            PreviewKeyboardBridge bridge = new PreviewKeyboardBridge();
            panel.addKeyListener(bridge);
            panel.addInputMethodListener(bridge);
            panel.enableInputMethods(true);
            panel.putClientProperty("aaris.preview.keyboard", true);
            installer.stop();
            System.err.println("Preview keyboard: typed Unicode, modifier keys and host clipboard enabled.");
        });
        installer.setInitialDelay(0);
        installer.start();
    }

    @Override public void keyTyped(KeyEvent event) {
        char character = event.getKeyChar();
        if (shortcut(event) || character == KeyEvent.CHAR_UNDEFINED || Character.isISOControl(character)) return;
        if (Character.isHighSurrogate(character)) {
            pendingHighSurrogate = character;
            return;
        }
        String text;
        if (Character.isLowSurrogate(character)) {
            if (pendingHighSurrogate == 0) return;
            text = new String(new char[]{pendingHighSurrogate, character});
        } else {
            text = String.valueOf(character);
        }
        pendingHighSurrogate = 0;
        postText(text);
        event.consume();
    }

    @Override public void keyPressed(KeyEvent event) {
        if (shortcut(event)) {
            switch (event.getKeyCode()) {
                case KeyEvent.VK_A -> { contextAction(android.R.id.selectAll, false); event.consume(); return; }
                case KeyEvent.VK_C -> { contextAction(android.R.id.copy, true); event.consume(); return; }
                case KeyEvent.VK_X -> { contextAction(android.R.id.cut, true); event.consume(); return; }
                case KeyEvent.VK_V -> { pasteHostClipboard(); event.consume(); return; }
                default -> { }
            }
        }
        postControl(event, android.view.KeyEvent.ACTION_DOWN);
    }

    @Override public void keyReleased(KeyEvent event) {
        if (shortcut(event) && (event.getKeyCode() == KeyEvent.VK_A || event.getKeyCode() == KeyEvent.VK_C
                || event.getKeyCode() == KeyEvent.VK_X || event.getKeyCode() == KeyEvent.VK_V)) return;
        postControl(event, android.view.KeyEvent.ACTION_UP);
    }

    private void postControl(KeyEvent event, int action) {
        int code = controlCode(event.getKeyCode());
        if (code < 0 && shortcut(event) && event.getKeyCode() >= KeyEvent.VK_A && event.getKeyCode() <= KeyEvent.VK_Z) {
            code = android.view.KeyEvent.KEYCODE_A + event.getKeyCode() - KeyEvent.VK_A;
        }
        if (code < 0) return; // Printable input comes only from KEY_TYPED, respecting the host layout.
        int key = code, modifiers = androidModifiers(event.getModifiersEx());
        main.post(() -> {
            long now = SystemClock.uptimeMillis();
            android.view.KeyEvent androidEvent = new android.view.KeyEvent(now, now, action, key, 0, modifiers,
                    KeyCharacterMap.VIRTUAL_KEYBOARD, 0);
            InputConnection connection = focusedConnection();
            if (connection != null && key != android.view.KeyEvent.KEYCODE_BACK) {
                if (action == android.view.KeyEvent.ACTION_DOWN && movesSelection(key)) connection.finishComposingText();
                connection.sendKeyEvent(androidEvent);
            }
            else automation.injectInputEvent(androidEvent, true);
        });
        event.consume();
    }

    private void postText(String text) {
        postText(text, false);
    }

    private void postText(String text, boolean explicitPaste) {
        main.post(() -> {
            InputConnection connection = focusedConnection();
            if (connection != null) {
                if (explicitPaste) connection.finishComposingText();
                connection.commitText(text, 1);
            }
        });
    }

    private void contextAction(int action, boolean copyToHost) {
        main.post(() -> {
            InputConnection connection = focusedConnection();
            if (connection == null) return;
            // commitText targets a composing span before it targets a selection. An
            // explicit selection/edit command finishes that span without changing text
            // or cursor, so the next committed text replaces the user's actual selection.
            connection.finishComposingText();
            if (!connection.performContextMenuAction(action) || !copyToHost) return;
            ClipboardManager androidClipboard = InstrumentationRegistry.getInstrumentation().getTargetContext()
                    .getSystemService(ClipboardManager.class);
            ClipData clip = androidClipboard.getPrimaryClip();
            if (clip == null || clip.getItemCount() == 0) return;
            CharSequence content = clip.getItemAt(0).coerceToText(InstrumentationRegistry.getInstrumentation().getTargetContext());
            if (content == null) return;
            String value = content.toString();
            SwingUtilities.invokeLater(() -> {
                try { clipboard.get().setContents(new StringSelection(value), null); }
                catch (RuntimeException error) { System.err.println("Preview clipboard copy unavailable: " + error.getMessage()); }
            });
        });
    }

    private void pasteHostClipboard() {
        // Read the host clipboard only following an explicit paste keystroke.
        try {
            Object value = clipboard.get().getData(DataFlavor.stringFlavor);
            if (value instanceof String text) postText(text, true);
        } catch (Exception error) {
            System.err.println("Preview clipboard paste unavailable: " + error.getMessage());
        }
    }

    @Override public void inputMethodTextChanged(InputMethodEvent event) {
        AttributedCharacterIterator iterator = event.getText();
        StringBuilder text = new StringBuilder();
        if (iterator != null) {
            for (char next = iterator.first(); next != AttributedCharacterIterator.DONE; next = iterator.next()) text.append(next);
        }
        int committed = Math.min(event.getCommittedCharacterCount(), text.length());
        String complete = text.substring(0, committed), composing = text.substring(committed);
        pendingHighSurrogate = 0;
        main.post(() -> {
            InputConnection connection = focusedConnection();
            if (connection == null) return;
            if (!complete.isEmpty()) connection.commitText(complete, 1);
            if (!composing.isEmpty()) connection.setComposingText(composing, 1);
            else {
                if (complete.isEmpty()) connection.setComposingText("", 1);
                connection.finishComposingText();
            }
        });
        event.consume();
    }

    @Override public void caretPositionChanged(InputMethodEvent event) { }

    private static InputConnection focusedConnection() {
        List<View> windows = WindowInspector.getGlobalWindowViews();
        for (int index = windows.size() - 1; index >= 0; index--) {
            View root = windows.get(index);
            if (!root.isShown()) continue;
            if (root.getLayoutParams() instanceof WindowManager.LayoutParams params
                    && (params.flags & WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE) != 0) continue;
            View focus = root.findFocus();
            if (focus != null && focus.onCheckIsTextEditor()) {
                return focus.onCreateInputConnection(new EditorInfo());
            }
            return null; // A focused dialog without an editor must not type into the window behind it.
        }
        return null;
    }

    private static boolean shortcut(KeyEvent event) {
        return (event.isControlDown() || event.isMetaDown()) && !event.isAltGraphDown();
    }

    private static boolean movesSelection(int key) {
        return switch (key) {
            case android.view.KeyEvent.KEYCODE_DPAD_LEFT, android.view.KeyEvent.KEYCODE_DPAD_RIGHT,
                    android.view.KeyEvent.KEYCODE_DPAD_UP, android.view.KeyEvent.KEYCODE_DPAD_DOWN,
                    android.view.KeyEvent.KEYCODE_MOVE_HOME, android.view.KeyEvent.KEYCODE_MOVE_END,
                    android.view.KeyEvent.KEYCODE_PAGE_UP, android.view.KeyEvent.KEYCODE_PAGE_DOWN -> true;
            default -> false;
        };
    }

    static int androidModifiers(int modifiers) {
        int result = 0;
        if ((modifiers & InputEvent.SHIFT_DOWN_MASK) != 0) result |= android.view.KeyEvent.META_SHIFT_ON;
        if ((modifiers & InputEvent.CTRL_DOWN_MASK) != 0) result |= android.view.KeyEvent.META_CTRL_ON;
        if ((modifiers & InputEvent.ALT_DOWN_MASK) != 0) result |= android.view.KeyEvent.META_ALT_ON;
        if ((modifiers & InputEvent.META_DOWN_MASK) != 0) result |= android.view.KeyEvent.META_META_ON;
        return result;
    }

    private static int controlCode(int code) {
        if (code >= KeyEvent.VK_F1 && code <= KeyEvent.VK_F12) return android.view.KeyEvent.KEYCODE_F1 + code - KeyEvent.VK_F1;
        return switch (code) {
            case KeyEvent.VK_SHIFT -> android.view.KeyEvent.KEYCODE_SHIFT_LEFT;
            case KeyEvent.VK_CONTROL -> android.view.KeyEvent.KEYCODE_CTRL_LEFT;
            case KeyEvent.VK_ALT -> android.view.KeyEvent.KEYCODE_ALT_LEFT;
            case KeyEvent.VK_ALT_GRAPH -> android.view.KeyEvent.KEYCODE_ALT_RIGHT;
            case KeyEvent.VK_META -> android.view.KeyEvent.KEYCODE_META_LEFT;
            case KeyEvent.VK_BACK_SPACE -> android.view.KeyEvent.KEYCODE_DEL;
            case KeyEvent.VK_DELETE -> android.view.KeyEvent.KEYCODE_FORWARD_DEL;
            case KeyEvent.VK_ENTER -> android.view.KeyEvent.KEYCODE_ENTER;
            case KeyEvent.VK_TAB -> android.view.KeyEvent.KEYCODE_TAB;
            case KeyEvent.VK_ESCAPE -> android.view.KeyEvent.KEYCODE_BACK;
            case KeyEvent.VK_LEFT -> android.view.KeyEvent.KEYCODE_DPAD_LEFT;
            case KeyEvent.VK_RIGHT -> android.view.KeyEvent.KEYCODE_DPAD_RIGHT;
            case KeyEvent.VK_UP -> android.view.KeyEvent.KEYCODE_DPAD_UP;
            case KeyEvent.VK_DOWN -> android.view.KeyEvent.KEYCODE_DPAD_DOWN;
            case KeyEvent.VK_HOME -> android.view.KeyEvent.KEYCODE_MOVE_HOME;
            case KeyEvent.VK_END -> android.view.KeyEvent.KEYCODE_MOVE_END;
            case KeyEvent.VK_INSERT -> android.view.KeyEvent.KEYCODE_INSERT;
            case KeyEvent.VK_PAGE_UP -> android.view.KeyEvent.KEYCODE_PAGE_UP;
            case KeyEvent.VK_PAGE_DOWN -> android.view.KeyEvent.KEYCODE_PAGE_DOWN;
            default -> -1;
        };
    }
}
