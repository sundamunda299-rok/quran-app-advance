package com.aaris.quran;

import android.content.Context;
import android.graphics.Typeface;
import android.os.Build;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.View;
import android.view.accessibility.AccessibilityNodeInfo;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import static com.aaris.quran.Glass.*;

/** One quiet, accessible microphone control; input level never changes text geometry. */
final class VoiceDock extends LinearLayout {
    private final TextView status;
    private final FrameLayout button;
    private final Glass.Icon icon;
    private boolean highContrast, micEnabled;

    VoiceDock(Context context,Runnable toggle,Runnable options) {
        super(context);setOrientation(HORIZONTAL);setGravity(Gravity.CENTER_VERTICAL);
        setLayoutDirection(View.LAYOUT_DIRECTION_LTR);
        status=Glass.text(context,"",13,MUTED);status.setMaxLines(3);
        status.setEllipsize(TextUtils.TruncateAt.END);status.setPadding(dp(context,12),dp(context,8),dp(context,12),dp(context,8));
        status.setBackground(new Surface(context,Surface.Kind.PANEL,false));
        status.setTypeface(Typeface.create("sans-serif-medium",Typeface.NORMAL));
        status.setMinHeight(dp(context,48));status.setGravity(Gravity.CENTER_VERTICAL);
        status.setFocusable(true);status.setOnClickListener(v->options.run());
        status.setContentDescription("Voice options");
        status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        status.setAccessibilityDelegate(new View.AccessibilityDelegate(){
            @Override public void onInitializeAccessibilityNodeInfo(View host,AccessibilityNodeInfo info){
                super.onInitializeAccessibilityNodeInfo(host,info);info.setClassName(Button.class.getName());
            }
        });
        LayoutParams labelSize=new LayoutParams(-2,-2);labelSize.setMarginEnd(dp(context,8));addView(status,labelSize);
        button=new FrameLayout(context){
            @Override public CharSequence getAccessibilityClassName(){return Button.class.getName();}
            @Override public void onInitializeAccessibilityNodeInfo(AccessibilityNodeInfo info){
                super.onInitializeAccessibilityNodeInfo(info);
                info.addAction(new AccessibilityNodeInfo.AccessibilityAction(AccessibilityNodeInfo.ACTION_LONG_CLICK,"Voice options"));
            }
        };
        button.setBackground(Glass.touch(context,Surface.Kind.PRIMARY,false));
        icon=new Glass.Icon(context,"mic");icon.color=Glass.appearance.buttonInk();
        icon.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        button.addView(icon,new FrameLayout.LayoutParams(dp(context,26),dp(context,26),Gravity.CENTER));
        button.setFocusable(true);button.setClickable(true);button.setOnClickListener(v->toggle.run());
        button.setOnLongClickListener(v->{options.run();return true;});
        addView(button,new LayoutParams(dp(context,56),dp(context,56)));
        update(false,false,PersistentVoiceController.State.OFF,"");
    }

    /** The caller refreshes this when its appearance/high-contrast setting changes. */
    void setHighContrast(boolean value){
        highContrast=value;
        status.setBackground(new Surface(getContext(),Surface.Kind.PANEL,value));
        button.setBackground(Glass.touch(getContext(),Surface.Kind.PRIMARY,value));
        refreshInk();
        if(value)icon.setAlpha(1f);
    }

    @Override protected void onMeasure(int widthMeasureSpec,int heightMeasureSpec){
        int available=MeasureSpec.getMode(widthMeasureSpec)==MeasureSpec.UNSPECIFIED
            ?dp(getContext(),getResources().getConfiguration().screenWidthDp):MeasureSpec.getSize(widthMeasureSpec);
        // Leave a readable outer gutter as well as the fixed, always-reachable 56dp button.
        int maximum=Math.max(0,Math.min(dp(getContext(),260),available-getPaddingLeft()-getPaddingRight()-dp(getContext(),80)));
        if(status.getMaxWidth()!=maximum)status.setMaxWidth(maximum);
        super.onMeasure(widthMeasureSpec,heightMeasureSpec);
    }

    void update(boolean enabled,boolean follow,PersistentVoiceController.State state,String detail) {
        micEnabled=enabled;icon.type=enabled?"stop":"mic";refreshInk();icon.setAlpha(1f);icon.invalidate();
        String purpose=follow?"voice follow":"voice search";
        String summary=stateLabel(state,follow);
        String fullDetail=detail==null||detail.trim().isEmpty()?summary:detail.trim();
        String action=enabled?"Stop microphone":"Start "+purpose;
        button.setContentDescription(action+(Build.VERSION.SDK_INT<30?". "+summary:"")+". Hold for language and voice options");
        if(Build.VERSION.SDK_INT>=30)button.setStateDescription(summary);
        button.setTooltipText(enabled?"Stop microphone":"Start "+purpose+" · Hold for options");
        button.setSelected(enabled);
        boolean notice=enabled||state==PersistentVoiceController.State.UNAVAILABLE;
        status.setVisibility(notice?View.VISIBLE:View.GONE);
        boolean explain=state==PersistentVoiceController.State.UNAVAILABLE||state==PersistentVoiceController.State.RETRYING;
        CharSequence label=notice?(explain?fullDetail:summary):"";
        if(!TextUtils.equals(status.getText(),label))status.setText(label);
        String description=fullDetail+". Open voice options for details.";
        if(!TextUtils.equals(status.getContentDescription(),description))status.setContentDescription(description);
        status.setTooltipText(fullDetail);
        button.setAlpha(1f);
    }

    private void refreshInk(){
        status.setTextColor(highContrast?INK:MUTED);
        int fill=Appearance.mix(Glass.appearance.buttonSurface(),Glass.appearance.accent,.15f);
        icon.color=micEnabled?Appearance.readable(Glass.appearance.accent,fill):Glass.appearance.buttonInk();
        if(highContrast)icon.color=Appearance.readable(icon.color,fill);
        icon.invalidate();
    }

    private static String stateLabel(PersistentVoiceController.State state,boolean follow){
        switch(state){
            case STARTING:return "Starting microphone…";
            case LISTENING:return follow?"Listening to Arabic":"Listening for search";
            case HEARING:return "Hearing you…";
            case PROCESSING:return "Recognizing your phrase…";
            case RETRYING:return "Preparing to listen again…";
            case SUSPENDED:return "Microphone paused";
            case UNAVAILABLE:return "Microphone unavailable · Tap for details";
            default:return "Microphone off";
        }
    }

    void level(float level){icon.setAlpha(!micEnabled||highContrast?1f:.82f+.18f*Math.max(0,Math.min(1,level)));}
}
