package com.aaris.quran;

import android.content.Context;
import android.graphics.Typeface;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.View;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import static com.aaris.quran.Glass.*;

/** One quiet, accessible microphone control; input level never changes text geometry. */
final class VoiceDock extends LinearLayout {
    private final TextView status;
    private final FrameLayout button;
    private final Glass.Icon icon;
    VoiceDock(Context context,Runnable toggle,Runnable options) {
        super(context);setOrientation(HORIZONTAL);setGravity(Gravity.CENTER_VERTICAL);
        setLayoutDirection(View.LAYOUT_DIRECTION_LTR);
        status=Glass.text(context,"",12,MUTED);status.setMaxLines(2);
        status.setEllipsize(TextUtils.TruncateAt.END);status.setPadding(dp(context,12),dp(context,8),dp(context,12),dp(context,8));
        status.setBackground(new Surface(context,Surface.Kind.PANEL,false));
        status.setTypeface(Typeface.create("sans-serif-medium",Typeface.NORMAL));
        status.setMinHeight(dp(context,48));status.setGravity(Gravity.CENTER_VERTICAL);
        status.setFocusable(true);status.setOnClickListener(v->options.run());
        status.setContentDescription("Voice options");
        LayoutParams labelSize=new LayoutParams(dp(context,184),-2);labelSize.setMarginEnd(dp(context,8));addView(status,labelSize);
        button=new FrameLayout(context);button.setBackground(Glass.touch(context,Surface.Kind.PRIMARY,false));
        icon=new Glass.Icon(context,"mic");icon.color=Glass.appearance.buttonInk();
        button.addView(icon,new FrameLayout.LayoutParams(dp(context,26),dp(context,26),Gravity.CENTER));
        button.setFocusable(true);button.setClickable(true);button.setOnClickListener(v->toggle.run());
        button.setOnLongClickListener(v->{options.run();return true;});
        addView(button,new LayoutParams(dp(context,56),dp(context,56)));
        update(false,false,PersistentVoiceController.State.OFF,"");
    }
    void update(boolean enabled,boolean follow,PersistentVoiceController.State state,String detail) {
        icon.type=enabled?"stop":"mic";icon.color=enabled?MINT:Glass.appearance.buttonInk();icon.invalidate();
        String purpose=follow?"voice follow":"voice search";
        button.setContentDescription(enabled?"Stop microphone":"Start "+purpose+". Hold for language and voice options");
        button.setTooltipText(enabled?"Stop microphone":"Start "+purpose+" · Hold for options");
        button.setSelected(enabled);
        boolean notice=enabled||state==PersistentVoiceController.State.UNAVAILABLE;
        status.setVisibility(notice?View.VISIBLE:View.GONE);
        status.setText(notice?detail:"");status.setContentDescription(detail+". Voice options");
        button.setAlpha(1f);
    }
    void level(float level) { icon.setAlpha(.72f+.28f*Math.max(0,Math.min(1,level))); }
}
