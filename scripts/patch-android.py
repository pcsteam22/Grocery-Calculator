"""Run after `npx cap add android`: adds permissions and the speech-service query to AndroidManifest.xml."""
import re, sys
p = "android/app/src/main/AndroidManifest.xml"
s = open(p, encoding="utf-8").read()
perms = [
    "android.permission.INTERNET",
    "android.permission.RECORD_AUDIO",
    "android.permission.MODIFY_AUDIO_SETTINGS",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.VIBRATE",
]
add = ""
for perm in perms:
    if perm not in s:
        add += '    <uses-permission android:name="%s" />\n' % perm
if "android.speech.RecognitionService" not in s:
    add += ('    <queries>\n        <intent>\n            <action android:name="android.speech.RecognitionService" />\n'
            '        </intent>\n    </queries>\n')
s = s.replace("</manifest>", add + "</manifest>")
open(p, "w", encoding="utf-8").write(s)
print("Manifest patched")


# ---- Native print plugin (window.print() does nothing inside an Android WebView) ----
import os
d = "android/app/src/main/java/com/grocery/calculator"
os.makedirs(d, exist_ok=True)
open(d + "/NativePrintPlugin.java", "w", encoding="utf-8").write("""package com.grocery.calculator;

import android.content.Context;
import android.print.PrintAttributes;
import android.print.PrintDocumentAdapter;
import android.print.PrintManager;
import android.webkit.WebView;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "NativePrint")
public class NativePrintPlugin extends Plugin {
    @PluginMethod
    public void print(final PluginCall call) {
        final String name = call.getString("name", "Grocery List");
        getActivity().runOnUiThread(new Runnable() {
            @Override
            public void run() {
                try {
                    WebView wv = getBridge().getWebView();
                    PrintManager pm = (PrintManager) getActivity().getSystemService(Context.PRINT_SERVICE);
                    PrintDocumentAdapter adapter = wv.createPrintDocumentAdapter(name);
                    pm.print(name, adapter, new PrintAttributes.Builder().build());
                    call.resolve();
                } catch (Exception e) {
                    call.reject(String.valueOf(e.getMessage()));
                }
            }
        });
    }
}
""")
open(d + "/MainActivity.java", "w", encoding="utf-8").write("""package com.grocery.calculator;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(NativePrintPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
""")
print("Print plugin written")
