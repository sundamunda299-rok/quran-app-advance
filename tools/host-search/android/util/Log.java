package android.util;

/** Host logging adapter; source loading failures remain visible and fail their caller's checks. */
public final class Log {
    private Log() {}
    public static int e(String tag,String message,Throwable error){
        System.err.println(tag+": "+message);error.printStackTrace(System.err);return 0;
    }
}
