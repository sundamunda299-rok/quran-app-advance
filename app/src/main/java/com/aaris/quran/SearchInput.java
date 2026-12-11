package com.aaris.quran;

import android.content.Context;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputConnection;
import android.widget.EditText;

/** Wrapping search text keeps pasted paragraphs while exposing a deliberate Search action. */
final class SearchInput extends EditText {
    SearchInput(Context context){super(context);}
    @Override public InputConnection onCreateInputConnection(EditorInfo attributes){
        InputConnection connection=super.onCreateInputConnection(attributes);
        if(connection!=null){
            attributes.imeOptions=(attributes.imeOptions&~(EditorInfo.IME_MASK_ACTION|EditorInfo.IME_FLAG_NO_ENTER_ACTION))
                |EditorInfo.IME_ACTION_SEARCH|EditorInfo.IME_FLAG_NO_EXTRACT_UI;
        }
        return connection;
    }
}
